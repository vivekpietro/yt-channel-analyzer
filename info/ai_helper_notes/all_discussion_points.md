# YT-innovation — Project Context and Working Strategy

**Document version:** 1.0  
**Last updated:** 25 December 2026  
**Project objective:** Build and monetise a faceless YouTube channel focused on technology, artificial intelligence, business, and the global technology industry.

---


You want something closer to:
- You provide a documentary script.
- AI understands the story and its individual scenes.
- AI creates original video footage, not just stock footage.
- It generates narration and synchronises the visuals.
- It assembles the complete documentary.
- You review the result rather than editing it yourself.

# 1. Project Objective

I want to create a faceless YouTube channel that publishes informative, engaging, and well-researched videos.

The primary objective is to eventually generate revenue through YouTube monetisation and potentially other revenue streams.

The channel should focus on explaining complicated technology and business developments in a way that is understandable to a general but educated audience.

The channel should not simply repeat technology news. It should provide meaningful analysis, explain why developments matter, and help viewers understand the broader implications.

**Proposed channel positioning:**

Technology, AI and Business Explained.

Potential content areas:
- Artificial Intelligence and AI infrastructure.
- Technology companies and their business models.
- Semiconductor industry and chip manufacturing.
- Cloud computing and data centres.
- Technology industry competition.
- Global business and technology developments.
- Financial and strategic analysis of major technology companies.
- Enterprise AI, AI agents and emerging technologies.

---

# 2. Personal Constraints and Requirements

I currently work full-time as a Senior Data Engineer at Visa in Warsaw. My professional responsibilities are demanding, so I cannot dedicate 15–20 hours to producing every video.

The project must therefore be designed around substantial AI automation.

My requirements:

- Faceless video production.
- AI should handle most of the repetitive production work.
- I will personally choose topics and oversee research.
- I will validate important facts and figures.
- I will review the analysis and decide the editorial angle.
- I will approve the final script and video.
- The production workflow should require minimal active human effort.
- The process should be repeatable and scalable.

**Initial operating targets:**

| Parameter | Target |
|---|---|
| Video format | Faceless |
| Main video duration | 6–8 minutes |
| Initial publishing frequency | 1 video per week |
| Potential future frequency | 2 videos per week |
| Monthly software budget | Approximately $50 |
| Active human effort | Target below 90 minutes per video once workflow is established |

These are targets, not guaranteed outcomes. Actual production time and software costs must be measured.

Quality and consistency are more important than publishing large volumes of generic AI-generated videos.

---

# 3. Content Strategy

The channel should concentrate on topics where technology, business, economics and competition intersect.

Potential examples:

- Why NVIDIA dominates the AI industry.
- Is NVIDIA's competitive advantage really just its GPUs?
- How Google's custom AI chips could challenge NVIDIA.
- Why Oracle is investing heavily in AI infrastructure.
- How Microsoft, Amazon and Google make money from cloud computing.
- Why AI data centres require enormous capital investment.
- Who benefits financially from the AI boom?
- Can the AI infrastructure investment cycle be sustained?
- How AI agents could change enterprise software.
- How semiconductor companies compete globally.

The objective is to find topics that have:
1. Genuine viewer interest.
2. Strong research material.
3. Meaningful business or technology implications.
4. An interesting central question.
5. Enough substance to support an engaging 6–8-minute video.

The channel should differentiate itself through original analysis, accurate research, useful explanations and strong storytelling.

Avoid generic AI-generated content that merely summarises existing articles.

---

# 4. AI Automation and Software Strategy

The initial software budget is approximately $50 per month.

We should avoid subscribing to several expensive tools before establishing whether the production model works.

Tools previously considered:

| Tool | Intended purpose | Current assessment |
|---|---|---|
| ChatGPT | Research, analysis, fact-checking and scriptwriting assistance | Core tool |
| Pictory | Script-to-video production | Initial candidate |
| InVideo AI | Prompt-driven AI video creation | Alternative to test |
| Fliki | AI narration and script-to-video | Alternative, especially for voice quality |
| TubeGen.ai | Integrated YouTube automation workflow | Reconsider later |
| CapCut | Final editing and quality corrections | Free version initially |
| Canva | Thumbnails and graphic assets | Free version initially |
| Pexels | Supplementary stock footage | Free resource |

Earlier pricing discussions suggested that Pictory could be a reasonable starting point, while TubeGen's full Starter plan was considerably above the available budget.

All pricing, quotas, features and subscription limits must be verified before purchasing. Do not rely on previously discussed prices as current facts.

**Initial recommended approach:**
- ChatGPT for research and content development.
- Pictory as the first video-generation candidate.
- CapCut for final editing.
- Canva for thumbnails.
- Free stock footage where appropriate.

Test Pictory against InVideo before committing to a long-term subscription.

Do not purchase multiple subscriptions simultaneously.

---

# 5. Proposed End-to-End Production Workflow

The production process should have separate stages.

## Stage 1: Topic Selection

Select a topic based on:
- Viewer interest.
- Relevance and timeliness.
- Research availability.
- Business or technology significance.
- Potential for an interesting story.

The topic should have a clear central question.

## Stage 2: Research and Analysis

Use a reusable Research & Analysis Master Prompt to investigate the topic.

This stage should produce detailed research notes, evidence, statistics, comparisons, risks and analytical conclusions.

The objective is to understand the topic thoroughly before writing a script.

## Stage 3: Human Review and Editorial Approval

Review the research document.

Personally:
- Validate important statistics.
- Check primary sources.
- Challenge weak conclusions.
- Identify missing information.
- Decide which findings are most important.
- Approve the central thesis and video angle.

This is an important quality-control stage.

## Stage 4: Script Generation

Pass the approved research document into a separate Research-to-Script Generator Prompt.

The script generator should:
- Produce an engaging 6–8-minute narrative.
- Start with a compelling introduction.
- Explain technical concepts clearly.
- Develop one central argument.
- Use evidence from the approved research.
- Maintain a logical flow.
- Avoid unnecessary detail.
- End with a meaningful conclusion.

The script generator must not invent new factual claims.

If additional research is needed, it should flag the gap rather than silently filling it.

## Stage 5: AI Video Production

Pass the approved script to the selected AI video-generation tool.

The tool should handle as much as possible:
- Voiceover.
- Scene selection.
- Stock footage and visuals.
- Subtitles.
- Basic transitions.
- Video assembly.

## Stage 6: Final Quality Check

Review the generated video for:
- Incorrect or irrelevant visuals.
- Pronunciation problems.
- Incorrect subtitles.
- Pacing issues.
- Repetitive scenes.
- Factual inconsistencies.
- Poor audio quality.
- Visual quality and branding.

Use CapCut for corrections where necessary.

## Stage 7: Thumbnail and Publishing

Create a thumbnail using a reusable Canva template.

Prepare:
- Video title.
- Description.
- Thumbnail.
- Relevant references.
- Tags and other publishing metadata where useful.

Personally approve the final upload.

---

# 6. Research and Analysis Master Prompt

We agreed to create a generic, reusable prompt that can be used for different topics.

Its purpose is to produce a detailed research document that becomes the input to the Script Generator.

The prompt should work across:
- AI and technology.
- Business and finance.
- Semiconductors.
- Cloud computing.
- Technology companies.
- Emerging industries.

The first version of the Research & Analysis Master Prompt was created on 25 December 2026.

Its main responsibilities are:

1. Research the topic using credible sources.
2. Explain the background and context.
3. Identify the important findings.
4. Analyse the technology or business model.
5. Examine the competitive landscape.
6. Collect important financial and quantitative evidence.
7. Identify risks and counterarguments.
8. Develop future scenarios.
9. Identify important questions viewers should understand.
10. Recommend potential video angles and a central thesis.
11. Identify uncertainties and research gaps.
12. Critically review the research before delivering it.

### Source quality requirements

Prioritise:
1. Company annual reports and regulatory filings.
2. Earnings calls and official announcements.
3. Technical documentation and research papers.
4. Government publications.
5. Reputable financial and technology publications.
6. Established industry research organisations.

For important claims, record:
- The claim.
- The source.
- Direct URL.
- Publication date.
- Relevant reporting period.
- Confidence level.
- Important qualifications.

Clearly distinguish:
- Verified facts.
- Company-reported claims.
- Analyst estimates.
- Forecasts.
- Independent interpretations.
- Opinions and hypotheses.

Never invent sources, statistics or quotations.

### Expected research document structure

1. Executive Summary.
2. Topic Overview and Background.
3. Key Findings.
4. Detailed Technical or Business Analysis.
5. Competitive Landscape.
6. Financial and Quantitative Evidence.
7. Risks and Counterarguments.
8. Future Outlook and Scenarios.
9. Important Questions and Answers.
10. Potential YouTube Angles.
11. Recommended Central Thesis.
12. Research Gaps and Uncertainties.
13. Source Register.
14. Research Quality Assessment.

The document should be comprehensive enough to serve as a factual foundation for the scriptwriter.

It should not itself be a YouTube script.

---

# 7. Separation Between Research and Scriptwriting

One important decision we made is to keep research and script generation separate.

**Prompt A: Research & Analysis Assistant**

Input:
- Topic.
- Optional research question or angle.

Output:
- Detailed research document.
- Verified evidence and sources.
- Technical and business analysis.
- Risks and counterarguments.
- Potential thesis and video angles.

**Prompt B: Research-to-Script Generator**

Input:
- Approved research document.

Output:
- Engaging YouTube script.
- Narration.
- Logical storytelling structure.
- Appropriate explanations and transitions.

The Script Generator should use the approved research as its factual foundation. It must not introduce unsupported factual claims.

The human review between these two stages is essential.

---

# 8. Quality Principles

The channel should follow these principles:

1. Accuracy comes before speed.
2. Original analysis is more valuable than simply summarising news.
3. Important claims should be supported by reliable sources.
4. Financial figures must have clear reporting periods and units.
5. Historical facts must be separated from forecasts.
6. Counterarguments should be investigated rather than ignored.
7. Technical explanations should be understandable to non-specialists.
8. The video should have one central thesis rather than too many disconnected points.
9. AI-generated visuals and narration must be reviewed.
10. Avoid repetitive, mass-produced content.

AI assistance is acceptable as a production method, but the channel must provide genuine educational and editorial value.

---

# 9. Current Decisions and Open Items

### Decisions already made

- Build a faceless YouTube channel.
- Focus on Technology, AI and Business Explained.
- Use AI to automate most production tasks.
- Target 6–8-minute videos initially.
- Start with approximately one video per week.
- Keep the monthly software budget around $50.
- Separate research and analysis from script generation.
- Create reusable prompts rather than repeatedly starting from scratch.
- Maintain human oversight for facts, analysis and final approval.

### Items still to be completed

1. Test and improve the Research & Analysis Master Prompt.
2. Finalise the Research-to-Script Generator Prompt.
3. Select the initial video-production tool after testing.
4. Create reusable video and thumbnail templates.
5. Establish a repeatable production checklist.
6. Produce the first few videos and measure actual effort.
7. Evaluate audience response and retention.
8. Refine the workflow based on real results.

---

# 10. Immediate Next Steps

The next planned activity is to test the Research & Analysis Master Prompt using the following topic:

**"Why NVIDIA dominates the AI industry — Is it really just because of its GPUs?"**

This is a useful first test because it combines:
- AI infrastructure.
- GPU technology.
- CUDA and software ecosystems.
- Competitive advantages.
- Business models.
- Financial performance.
- Competition from other chip companies.
- Future risks and industry developments.

The objective is not to write the video script immediately.

First, we will investigate the topic, develop detailed analytical notes, validate the important evidence, and decide on the strongest central thesis.

After reviewing the research document, we will pass it to the separate Script Generator.

---

# 11. Instructions for Continuing This Project in a Future Chat

When continuing this project, use this document as the working context.

Do not restart the entire planning discussion unless necessary.

Maintain the following approach:

- Think like a technology and business research analyst.
- Be sceptical of unsupported claims.
- Prioritise primary sources and verifiable evidence.
- Explain complex ideas clearly.
- Separate research, analysis, editorial decisions and scriptwriting.
- Challenge weak arguments.
- Avoid unnecessary complexity in the production workflow.
- Keep the time and budget constraints in mind.
- Recommend improvements based on actual testing rather than assumptions.

**Immediate continuation point:** Begin by testing and refining the Research & Analysis Master Prompt on the NVIDIA topic. Do not jump directly into script generation.

**Project philosophy:** Use AI to reduce production effort, but retain human judgement where it creates the greatest value — research direction, critical analysis, fact validation and editorial decisions.