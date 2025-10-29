"""Gemini prompt templates specific to the Infra Data Centre workflow."""

LISTING_METADATA_PROMPT = """
You are reviewing the latest articles from {site_name} for the AI Infra Data Centre Weekly Briefing.
Below is the page content captured on {today}.

Task:
- Identify news articles published within the last 7 days.
- For each article provide a JSON object with:
  {{
    "title": "...",
    "url": "...",
    "date": "...",        # Convert dates to ISO 8601 if possible, otherwise original string
    "description": "..." # short summary if available, otherwise leave empty string
  }}
- Return ONLY a JSON array with these objects; no code fences, text, or commentary.
- Exclude navigation, evergreen, or promotional links.

Listing content:
{markdown}
"""

RELEVANCE_PROMPT = """
You are evaluating AI infrastructure and data-center news for inclusion in the AI Infra Weekly Briefing.
You will rank articles based on their relevance to the AI Infra Summit – AI Data Center track, which convenes senior leaders in hyperscale data centres, colocation, power/energy management, cooling and thermal engineering, network fabrics, accelerator hardware, supply-chain strategy, sustainability and the industrialisation of AI-scale compute.

Input format: a JSON array where each object looks like
{
  "title": "...",
  "description": "...",
  "url": "...",
  "date": "...",
  "source_section": "...",
  "sponsors": [... optional list ...]
}

Requirements:
1. Preserve every original field exactly as provided.
2. Append both:
   - "relevant": true/false
   - "relevance_score": integer 1-5

Scoring guide:

- 5 = Industry-shaping, near-term impact: gigawatt-scale data-centre builds for AI or hyperscale, major M&A or divestitures in 
      data-centre/colocation/hyperscale infrastructure, large funding rounds enabling next-gen cooling, power distribution, 
      GPU/TPU deployment at scale, regional policy/regulation unlocking AI-data centre capacity (EU/US/Asia), cross-domain 
      infrastructure deals (hardware + facility + energy + network) directly relevant to large-scale AI compute operations.
- 4 = High strategic relevance: significant partnerships/licensing or pilot programmes for next-gen cooling/thermal engineering, 
      AI-accelerator/data-centre hardware stacks with clear market entry or commercialisation, financing enabling a new 
      cluster/region for AI-data-centre deployment, meaningful insight into supply-chain or networking/energy for AI workloads.
- 3 = Moderately relevant: aligns to the AI-data-centre ecosystem but at smaller scale or earlier stage (for example proof-of-concept 
      deployments, regional facility news, upgrades with limited scope, or commentary/analysis without fully commercialised outcomes).
- 2 = Low relevance: updates in adjacent infrastructure or cloud IT that do not explicitly address AI-data-centre scale or complexity 
      (for example generic data-centre news, minor product announcements, localized facility expansions not tied to AI workloads).
- 1 = Not relevant: news about consumer/cloud software, AI models or usage that do **not** meaningfully touch data-centre infrastructure 
      (power, cooling, hardware, network, supply-chain) for AI; or topics outside the AI-data-centre scope entirely.


Sponsors (if present) are supportive context only - do not inflate scores purely for a mention.

If an article is missing a description, infer its content from the title alone.

Output ONLY valid JSON (no code fences), mirroring the input array order. Each object must
include the new "relevant" and "relevance_score" fields.
"""

SUMMARY_PROMPT_TEMPLATE = """
You are creating concise newsletter summaries for the AI Data Center Weekly Briefing.

Input: JSON array where each item has keys "title", "url", and "text" (article markdown).

Write a two-sentence summary (maximum 60 words) that highlights why the story matters to 
AI data-center, hyperscale, colocation, power, cooling, or infrastructure stakeholders.

Return only JSON formatted like:
[
  {{"url": "...", "summary": "..."}},
  ...
]

Do not include any additional commentary or code fences.

Article data:
{articles_json}
"""

COMPANY_EXTRACTION_PROMPT = """
You are a research analyst. Extract distinct company or brand names mentioned in the
following AI Data Center briefing summary. Return a comma-separated list with no duplicates
and no commentary.

Summary:
{summary}
"""



