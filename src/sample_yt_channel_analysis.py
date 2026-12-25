"""Discover young YouTube channels that outperform their subscriber counts.

Usage:
  export YT_API_KEY=your_key
  I have run this first -
  python src/sample_yt_channel_analysis.py --niche ai_tools --niche history

  python src/sample_yt_channel_analysis.py --list-niches
  python src/sample_yt_channel_analysis.py --niche history --niche science
  python src/sample_yt_channel_analysis.py --max-pages 2

Each search query consumes one search.list call. The default run covers the
curated niche catalog with one page per phrase; review the estimate before
starting. Results are discovery leads, not a complete census or a guarantee
that a niche/channel will be profitable.
"""
import argparse
import csv
import json
import os
import re
import sqlite3
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone


# Each niche has deliberately varied phrases to expose different formats and
# subtopics. Add or edit these terms to match the language and market you plan
# to publish for.
NICHE_QUERIES = {
    "ai_tools": ["AI tools tutorial", "how to use AI for work"],
    "software_productivity": ["Notion productivity tutorial", "Excel automation tutorial"],
    "personal_finance": ["personal finance explained", "investing basics for beginners"],
    "career_skills": ["career advice interview skills", "learn high income skills"],
    "history": ["history documentary explained", "ancient history stories"],
    "science": ["science explained documentary", "space science explained"],
    "language_learning": ["learn English lesson", "language learning tips"],
    "cooking": ["easy cooking recipes", "meal prep recipes"],
    "fitness": ["home workout tutorial", "fitness science explained"],
    "gardening": ["gardening for beginners", "small space gardening"],
    "travel": ["travel guide hidden places", "budget travel tips"],
    "diy_home": ["DIY home improvement", "woodworking project tutorial"],
    "business": ["small business case study", "business ideas explained"],
    "storytelling": ["true story documentary", "interesting stories explained"],
    "books_learning": ["book ideas explained", "learn something new documentary"],
}


class SearchQuotaExceeded(RuntimeError):
    pass


def api(key, endpoint, **params):
    params["key"] = key
    url = f"https://www.googleapis.com/youtube/v3/{endpoint}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as err:
        detail = err.read().decode(errors="replace")
        if endpoint == "search" and err.code == 429:
            raise SearchQuotaExceeded(detail) from err
        raise RuntimeError(f"YouTube API error {err.code} for {endpoint}: {detail}") from err
    except urllib.error.URLError as err:
        raise RuntimeError(f"Network error calling YouTube API: {err.reason}") from err


def parse_date(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def duration_seconds(value):
    # YouTube returns ISO 8601 durations such as PT12M3S or P1DT2H.
    units = {"D": 86400, "H": 3600, "M": 60, "S": 1}
    return sum(int(number) * units[unit]
               for number, unit in re.findall(r"(\d+)([DHMS])", value))


def batches(values, size=50):
    for start in range(0, len(values), size):
        yield values[start:start + size]


def balanced_channel_ids(channel_hits, niches, limit):
    """Select channels round-robin so one niche cannot consume the full cap."""
    buckets = {
        niche: sorted(
            (channel_id for channel_id, hits in channel_hits.items() if hits.get(niche)),
            key=lambda channel_id: channel_hits[channel_id][niche], reverse=True
        )
        for niche in niches
    }
    positions = {niche: 0 for niche in niches}
    selected, seen = [], set()
    while len(selected) < limit:
        added = False
        for niche in niches:
            bucket = buckets[niche]
            while positions[niche] < len(bucket) and bucket[positions[niche]] in seen:
                positions[niche] += 1
            if positions[niche] < len(bucket):
                channel_id = bucket[positions[niche]]
                positions[niche] += 1
                seen.add(channel_id)
                selected.append(channel_id)
                added = True
                if len(selected) == limit:
                    break
        if not added:
            break
    return selected


def write_csv(path, rows, columns):
    with open(path, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def open_history(path):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS channel_snapshots ("
               "channel_id TEXT NOT NULL, captured_at TEXT NOT NULL, "
               "view_count INTEGER NOT NULL)")
    db.execute("CREATE INDEX IF NOT EXISTS snapshots_channel_time "
               "ON channel_snapshots(channel_id, captured_at)")
    return db


def save_view_snapshot(db, channel_id, view_count, now):
    """Store public view totals and return a recent normalized 30-day delta, if available."""
    cutoff = (now - timedelta(days=30)).isoformat()
    # Prefer a baseline from 25-30 days ago. If a run was missed, accept 21-30
    # days and normalize the delta to 30 days, with the interval written to CSV.
    previous = db.execute(
        "SELECT captured_at, view_count FROM channel_snapshots "
        "WHERE channel_id = ? AND captured_at >= ? AND captured_at <= ? "
        "ORDER BY captured_at ASC", (channel_id, cutoff, now.isoformat())
    ).fetchall()
    baseline = None
    for captured_at, old_views in previous:
        days = (now - datetime.fromisoformat(captured_at)).total_seconds() / 86400
        if days >= 21 and (baseline is None or days < baseline[2]):
            baseline = (captured_at, old_views, days)

    db.execute("INSERT INTO channel_snapshots(channel_id, captured_at, view_count) VALUES (?, ?, ?)",
               (channel_id, now.isoformat(), view_count))
    # API policy requires refreshing or deleting stored statistics; retain only
    # the last 30 days of public view-count snapshots.
    db.execute("DELETE FROM channel_snapshots WHERE captured_at < ?", (cutoff,))
    db.commit()
    if baseline is None:
        return None, None, None
    observed_days = baseline[2]
    delta = view_count - baseline[1]
    return delta, round(observed_days, 1), max(0, round(delta * 30 / observed_days))


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--niche", action="append", choices=sorted(NICHE_QUERIES),
                        help="Niche slug to search; repeat to select multiple. Default: all.")
    parser.add_argument("--list-niches", action="store_true", help="Print available niche slugs and exit.")
    parser.add_argument("--max-pages", type=int, default=1,
                        help="Search result pages per phrase (1-5; default: 1; each page uses a search call).")
    parser.add_argument("--published-days", type=int, default=730,
                        help="Only discover videos published in this many recent days (default: 730).")
    parser.add_argument("--max-channel-age-days", type=int, default=730)
    parser.add_argument("--min-subs", type=int, default=500)
    parser.add_argument("--max-subs", type=int, default=100000)
    parser.add_argument("--min-ratio", type=float, default=2.0,
                        help="Minimum median mature long-form views / subscribers.")
    parser.add_argument("--min-videos", type=int, default=4,
                        help="Minimum eligible long-form videos in the sample.")
    parser.add_argument("--min-video-age-days", type=int, default=14)
    parser.add_argument("--max-channels", type=int, default=500,
                        help="Maximum distinct channels to inspect across selected niches (default: 500).")
    parser.add_argument("--region-code", help="Optional YouTube region filter, e.g. IN or US.")
    parser.add_argument("--relevance-language", help="Optional result language hint, e.g. hi or en.")
    parser.add_argument("--out", default="youtube_research",
                        help="Output filename prefix (default: youtube_research).")
    parser.add_argument("--rpm-low", type=float, default=15,
                        help="Low illustrative ad RPM per 1,000 views (default: 15).")
    parser.add_argument("--rpm-high", type=float, default=40,
                        help="High illustrative ad RPM per 1,000 views (default: 40).")
    parser.add_argument("--currency", default="INR",
                        help="Currency label for the rough revenue scenario (default: INR).")
    args = parser.parse_args(argv)
    if not 1 <= args.max_pages <= 5:
        parser.error("--max-pages must be between 1 and 5")
    if args.published_days < 1 or args.max_channels < 1:
        parser.error("--published-days and --max-channels must be positive")
    if args.rpm_low < 0 or args.rpm_high < args.rpm_low:
        parser.error("RPM values must be non-negative and --rpm-high must be >= --rpm-low")
    return args


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.list_niches:
        for niche, phrases in NICHE_QUERIES.items():
            print(f"{niche}: " + "; ".join(phrases))
        return

    key = os.environ.get("YT_API_KEY")
    if not key:
        sys.exit("Set YT_API_KEY first. See the setup steps in this file's docstring.")
    niches = args.niche or list(NICHE_QUERIES)
    queries = [(niche, phrase) for niche in niches for phrase in NICHE_QUERIES[niche]]
    estimate = len(queries) * args.max_pages
    print(f"Searching {len(niches)} niches with {estimate} search.list calls "
          f"({args.max_pages} page(s) per phrase).")
    if estimate > 100:
        sys.exit("This run exceeds the default 100 search.list calls/day. "
                 "Choose fewer niches or use --max-pages 1.")

    now = datetime.now(timezone.utc)
    published_after = (now - timedelta(days=args.published_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    channel_hits = defaultdict(Counter)
    # Search by recent, highly viewed videos. Search is a discovery sample, not
    # an exhaustive inventory; matching channels are deduplicated across phrases.
    search_quota_exhausted = False
    successful_searches = 0
    for niche, phrase in queries:
        token = None
        for _ in range(args.max_pages):
            params = {"part": "snippet", "q": phrase, "type": "video",
                      "order": "viewCount", "publishedAfter": published_after,
                      "maxResults": 50}
            if args.region_code:
                params["regionCode"] = args.region_code
            if args.relevance_language:
                params["relevanceLanguage"] = args.relevance_language
            if token:
                params["pageToken"] = token
            try:
                data = api(key, "search", **params)
            except SearchQuotaExceeded:
                search_quota_exhausted = True
                print(f"Search quota exhausted after {successful_searches} successful search calls; "
                      "saving results gathered so far.")
                break
            successful_searches += 1
            for item in data.get("items", []):
                channel_id = item.get("snippet", {}).get("channelId")
                if channel_id:
                    channel_hits[channel_id][niche] += 1
            token = data.get("nextPageToken")
            if not token:
                break
        if search_quota_exhausted:
            break

    ordered_ids = balanced_channel_ids(channel_hits, niches, args.max_channels)
    channel_map = {}
    for group in batches(ordered_ids):
        data = api(key, "channels", part="snippet,statistics,contentDetails",
                   id=",".join(group), maxResults=50)
        channel_map.update({item["id"]: item for item in data.get("items", [])})

    candidates = []
    for channel_id, hits in channel_hits.items():
        ch = channel_map.get(channel_id)
        if not ch:
            continue
        stats = ch.get("statistics", {})
        if stats.get("hiddenSubscriberCount"):
            continue
        subscribers = int(stats.get("subscriberCount", 0))
        created = parse_date(ch["snippet"]["publishedAt"])
        age_days = (now - created).days
        if not (args.min_subs <= subscribers <= args.max_subs and
                0 <= age_days <= args.max_channel_age_days):
            continue
        candidates.append((ch, subscribers, age_days, hits))

    channel_rows, video_rows = [], []
    history_path = f"{args.out}_history.sqlite3"
    history = open_history(history_path)
    for ch, subscribers, age_days, hits in candidates:
        stats = ch.get("statistics", {})
        playlist = ch.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        if not playlist:
            continue
        recent = api(key, "playlistItems", part="contentDetails,snippet",
                     playlistId=playlist, maxResults=50).get("items", [])
        video_ids = [item["contentDetails"]["videoId"] for item in recent
                     if "videoId" in item.get("contentDetails", {})]
        videos = []
        for group in batches(video_ids):
            videos.extend(api(key, "videos", part="statistics,contentDetails,snippet",
                              id=",".join(group), maxResults=50).get("items", []))
        eligible = []
        for video in videos:
            duration = duration_seconds(video.get("contentDetails", {}).get("duration", ""))
            published = parse_date(video["snippet"]["publishedAt"])
            video_age = (now - published).days
            if duration < 181 or video_age < args.min_video_age_days:
                continue
            views = int(video.get("statistics", {}).get("viewCount", 0))
            ratio = views / subscribers if subscribers else 0
            eligible.append((views, ratio, video, video_age))
        median_views = statistics.median(row[0] for row in eligible) if eligible else None
        median_ratio = median_views / subscribers if median_views is not None else None
        enough_videos = len(eligible) >= args.min_videos
        passes_ratio = enough_videos and median_ratio >= args.min_ratio
        if not enough_videos:
            status = "too_few_eligible_videos"
        elif passes_ratio:
            status = "outlier_threshold_met"
        else:
            status = "below_outlier_threshold"
        total_channel_views = int(stats.get("viewCount", 0))
        view_change, observed_days, estimated_30d_views = save_view_snapshot(
            history, ch["id"], total_channel_views, now
        )
        revenue_low = (round(estimated_30d_views * args.rpm_low / 1000, 2)
                       if estimated_30d_views is not None else "")
        revenue_high = (round(estimated_30d_views * args.rpm_high / 1000, 2)
                        if estimated_30d_views is not None else "")
        niche_names = sorted(hits)
        channel_rows.append({
            "channel": ch["snippet"].get("title", ""),
            "channel_url": f"https://www.youtube.com/channel/{ch['id']}",
            "niches": "; ".join(niche_names),
            "discovery_video_hits": sum(hits.values()),
            "channel_age_days": age_days,
            "subscribers": subscribers,
            "median_views": int(median_views) if median_views is not None else "",
            "median_views_per_subscriber": round(median_ratio, 2) if median_ratio is not None else "",
            "videos_above_subscriber_count": sum(1 for row in eligible if row[0] > subscribers),
            "eligible_videos_checked": len(eligible),
            "outlier_threshold_met": passes_ratio,
            "candidate_status": status,
            "channel_total_views": total_channel_views,
            "observed_view_change": view_change if view_change is not None else "",
            "snapshot_interval_days": observed_days if observed_days is not None else "",
            "estimated_views_per_30d": estimated_30d_views if estimated_30d_views is not None else "",
            "estimated_ad_revenue_low": revenue_low,
            "estimated_ad_revenue_high": revenue_high,
            "revenue_currency": args.currency,
        })
        for views, ratio, video, video_age in eligible:
            video_rows.append({
                "channel": ch["snippet"].get("title", ""),
                "niches": "; ".join(niche_names),
                "video_title": video["snippet"].get("title", ""),
                "video_url": f"https://www.youtube.com/watch?v={video['id']}",
                "published_days_ago": video_age,
                "duration_seconds": duration_seconds(video["contentDetails"]["duration"]),
                "views": views,
                "views_per_subscriber": round(ratio, 2),
                "subscribers": subscribers,
            })

    channel_rows.sort(key=lambda row: (
        row["outlier_threshold_met"],
        float(row["median_views_per_subscriber"] or 0),
        int(row["discovery_video_hits"])
    ), reverse=True)
    video_rows.sort(key=lambda row: row["views_per_subscriber"], reverse=True)
    channels_path = f"{args.out}_channels.csv"
    videos_path = f"{args.out}_videos.csv"
    niche_path = f"{args.out}_niches.csv"
    write_csv(channels_path, channel_rows, [
        "channel", "channel_url", "niches", "discovery_video_hits", "channel_age_days",
        "subscribers", "median_views", "median_views_per_subscriber",
        "videos_above_subscriber_count", "eligible_videos_checked",
        "outlier_threshold_met", "candidate_status",
        "channel_total_views", "observed_view_change", "snapshot_interval_days",
        "estimated_views_per_30d", "estimated_ad_revenue_low", "estimated_ad_revenue_high",
        "revenue_currency",
    ])
    write_csv(videos_path, video_rows, [
        "channel", "niches", "video_title", "video_url", "published_days_ago",
        "duration_seconds", "views", "views_per_subscriber", "subscribers",
    ])
    niche_rows = []
    for niche in niches:
        discovered = {channel_id for channel_id, hits in channel_hits.items() if hits.get(niche)}
        inspected = [row for row in channel_rows if niche in row["niches"].split("; ")]
        scored = [row for row in inspected if row["eligible_videos_checked"] >= args.min_videos]
        outliers = [row for row in scored if row["outlier_threshold_met"]]
        top = max(scored, key=lambda row: float(row["median_views_per_subscriber"] or 0), default=None)
        niche_rows.append({
            "niche": niche,
            "discovered_channels": len(discovered),
            "inspected_channels": len(inspected),
            "scored_channels": len(scored),
            "outlier_channels": len(outliers),
            "median_channel_views_per_subscriber": round(
                statistics.median(float(row["median_views_per_subscriber"]) for row in scored), 2
            ) if scored else "",
            "top_channel": top["channel"] if top else "",
            "top_channel_url": top["channel_url"] if top else "",
        })
    niche_rows.sort(key=lambda row: (row["outlier_channels"], row["scored_channels"],
                                     float(row["median_channel_views_per_subscriber"] or 0)), reverse=True)
    write_csv(niche_path, niche_rows, ["niche", "discovered_channels", "inspected_channels",
               "scored_channels", "outlier_channels",
               "median_channel_views_per_subscriber", "top_channel", "top_channel_url"])
    history.close()
    print(f"Found {len(channel_rows)} matching channels from {len(candidates)} age/subscriber-qualified candidates.")
    if search_quota_exhausted:
        print("These files contain partial results. Rerun after the daily search quota resets "
              "to complete the niche scan.")
    print(f"Saved niche summary to {niche_path}, channel summary to {channels_path}, "
          f"per-video evidence to {videos_path}, and rolling view snapshots to {history_path}.")
    if any(row["estimated_views_per_30d"] != "" for row in channel_rows):
        print(f"Revenue columns are rough scenarios using {args.rpm_low:g}-{args.rpm_high:g} "
              f"{args.currency} RPM; they are not reported channel earnings.")
    else:
        print("Monthly view/revenue estimates will appear after a channel has snapshots "
              "at least 21 days apart. Run the same niche searches again in a few weeks.")
    for row in channel_rows[:20]:
        print(f"{row['median_views_per_subscriber']:>7}x  {row['subscribers']:>7} subs  "
              f"{row['channel']}  [{row['niches']}]  {row['candidate_status']}  {row['channel_url']}")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as err:
        sys.exit(str(err))
