"""Configuration values for the AI Data Center weekly workflow."""

from __future__ import annotations

from pathlib import Path

from core.types import APIConfig, SiteConfig

# API Site Configurations

REUTERS_TECH: APIConfig = {
    "base_url": "https://www.reuters.com/pf/api/v3/content/fetch/articles-by-section-alias-or-id-v1",
    "params_template": {
        "query": {
            "arc-site": "reuters",
            "fetch_type": "collection",
            "offset": 0,
            "section_id": "/technology/",
            "size": 9,
            "website": "reuters",
        },
        "_website": "reuters",
        "d": 328,
        "mxId": "00000000",
    },
    "pagination": {
        "type": "offset",
        "page_size": 9,
        "offset_param": "query.offset",
        "size_param": "query.size",
    },
    "items_path": ["result", "articles"],
    "fields": {
        "title": "title",
        "url": "canonical_url",
        "description": "description",
        "date": "display_time",
    },
    "url_prefix": "https://www.reuters.com",
    "headers": {
        "Accept": "*/*",
        "Accept-Language": "en-GB,en;q=0.9,en-US;q=0.8",
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0.0.0 Safari/537.36"
        ),
        "Referer": "https://www.reuters.com/technology/",
        "Origin": "https://www.reuters.com",
        "Sec-Ch-Ua": "\"Microsoft Edge\";v=\"141\", \"Not?A_Brand\";v=\"8\", \"Chromium\";v=\"141\"",
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": "\"Windows\"",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "Priority": "u=1, i",
    },
    "preload_urls": [
        "https://www.reuters.com/technology/",
    ],
}

CNBC_AI: APIConfig = {
    "base_url": "https://webql-redesign.cnbcfm.com/graphql",
    "params_template": {
        "operationName": "getAssetList",
        "variables": {
            "id": "107230561",
            "offset": 0,
            "pageSize": 30,
            "nonFilter": True,
            "includeNative": False,
            "include": [],
        },
        "extensions": {
            "persistedQuery": {
                "version": 1,
                "sha256Hash": "43ed5bcff58371b2637d1f860e593e2b56295195169a5e46209ba0abb85288b7",
            },
        },
    },
    "pagination": {
        "type": "offset",
        "page_size": 30,
        "offset_param": "variables.offset",
        "size_param": "variables.pageSize",
    },
    "items_path": ["data", "assetList", "assets"],
    "fields": {
        "title": "headline",
        "url": "url",
        "description": "description",
        "date": "datePublished",
    },
    "url_prefix": "https://www.cnbc.com",
    "headers": {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.cnbc.com/ai-artificial-intelligence/",
        "Accept-Language": "en-US,en;q=0.9",
        "Origin": "https://www.cnbc.com",
        "X-Requested-With": "XMLHttpRequest",
    },
}

CNBC_TECH: APIConfig = {
    "base_url": "https://webql-redesign.cnbcfm.com/graphql",
    "params_template": {
        "operationName": "getAssetList",
        "variables": {
            "id": "19854910",
            "offset": 0,
            "pageSize": 30,
            "nonFilter": True,
            "includeNative": False,
            "include": [],
        },
        "extensions": {
            "persistedQuery": {
                "version": 1,
                "sha256Hash": "43ed5bcff58371b2637d1f860e593e2b56295195169a5e46209ba0abb85288b7",
            },
        },
    },
    "pagination": {
        "type": "offset",
        "page_size": 30,
        "offset_param": "variables.offset",
        "size_param": "variables.pageSize",
    },
    "items_path": ["data", "assetList", "assets"],
    "fields": {
        "title": "headline",
        "url": "url",
        "description": "description",
        "date": "datePublished",
    },
    "url_prefix": "https://www.cnbc.com",
    "headers": {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.cnbc.com/technology/",
        "Accept-Language": "en-US,en;q=0.9",
        "Origin": "https://www.cnbc.com",
        "X-Requested-With": "XMLHttpRequest",
    },
}

# Listing sources to crawl. Each entry specifies the collection method:
# - "rss": use feed_url only (no Crawl4AI crawl)
# - "listing": crawl listing_url and rely on Gemini metadata extraction
# - "api": use api_config to crawl via API

SOURCE_SITES: list[SiteConfig] = [
    {
        "name": "DatacenterDynamics",
        "method": "listing",
        "listing_url": "https://www.datacenterdynamics.com/en/news/",  # first 4 pages https://www.datacenterdynamics.com/en/news/?page=4
        "max_articles": 20
    },
    {
        "name": "Data Center Frontier – Hyperscale",
        "method": "listing",
        "listing_url": "https://www.datacenterfrontier.com/hyperscale",
        "max_articles": 20
    },
    {
        "name": "Data Center Frontier – Colocation",
        "method": "listing",
        "listing_url": "https://www.datacenterfrontier.com/colocation",
        "max_articles": 20
    },
    {
        "name": "Data Center Frontier – Energy",
        "method": "listing",
        "listing_url": "https://www.datacenterfrontier.com/energy",
        "max_articles": 20
    },
    {
        "name": "Data Center Frontier – Cooling",
        "method": "listing",
        "listing_url": "https://www.datacenterfrontier.com/cooling",
        "max_articles": 20
    },
    {
        "name": "Data Center Frontier – Machine Learning",
        "method": "listing",
        "listing_url": "https://www.datacenterfrontier.com/machine-learning",
        "max_articles": 20
    },
    {
        "name": "Reuters – Technology",
        "method": "api",
        "api_config": REUTERS_TECH,
        "max_articles": 40,
        "page_limit": 5,
    },
    {
        "name": "Schneider Electric Blog – Data Center",
        "method": "listing",
        "listing_url": "https://blog.se.com/datacenter/",
        "max_articles": 20
    },
    {
        "name": "CNBC - AI",
        "method": "api",
        "api_config": CNBC_AI,
        "max_articles": 60,
        "page_limit": 2,
    },
    {
        "name": "CNBC – Tech",
        "method": "api",
        "api_config": CNBC_TECH,
        "max_articles": 60,
        "page_limit": 2,
    }
]



# Base substrings to exclude when Gemini extracts article URLs from listings.
NON_ARTICLE_SUBSTRINGS = [
    "/tag/",
    "/tags/",
    "/author/",
    "/authors/",
    "/about/",
    "/advertise/",
    "/media-kit/",
    "/contact/",
    "/events/",
    "/privacy",
    "/terms",
    "/newsletter",
    "/subscribe",
    "/products/",
    "/classifieds/",
    "/jobs/",
    "/shop/",
    "/sponsored/",
]

# Gemini evaluation threshold (inclusive) to consider an article relevant.
RELEVANCE_THRESHOLD = 4

# Maximum number of URLs to process per site when Gemini returns long lists.
DEFAULT_MAX_ARTICLES_PER_SITE = 15

# Async crawling behaviour.
CRAWLER_KWARGS = {}  # placeholder for future overrides (headers, etc.)
LISTING_THROTTLE_SECONDS = 0.4
ARTICLE_THROTTLE_SECONDS = 0.2

# Gemini request settings.
RELEVANCE_BATCH_SIZE = 24
SUMMARY_BATCH_SIZE = 5
SUMMARY_PAUSE_SECONDS = 4.0
ARTICLE_TEXT_MAX_CHARS = 6000

# Sponsor / exhibitor keywords to flag during full-text crawl.

SPONSOR_KEYWORDS = [
    "AWS", "Cadence", "Microsoft", "Arm", "Broadcom", "Edge Impulse",
    "IREN", "Kove", "Lambda Labs", "Nebius", "NVIDIA", "Qualcomm", "Tensordyne",
    "Siemens", "Synopsys", "Alphawave Semi", "Amphenol", "Axelera", "Ayar Labs",
    "Celestial AI", "Celestica", "Cerebras", "Clockwork.io", "Cornami",
    "Cornelis Networks", "Confidential Computing Consortium", "DataBank", "D-Matrix",
    "Eclypsium", "EdgeCortix", "Enfabrica", "Euclyd", "FuriosaAI", "IBM",
    "Lightmatter", "Marvell", "Moreh", "NeuReality", "NOKIA", "PromptQL",
    "Qualitas Semiconductor", "Rafay", "Rambus", "Rebellions", "Red Hat AI",
    "Samtec", "SiMa", "SK Hynix", "UALink Consortium", "vCluster", "Virtana",
    "Actnano", "Andes Technology", "Arteris", "Axiado", "Baya Systems", "ChipFoundry",
    "Crusoe", "Datadog", "DreamBig Semiconductor", "DriveNets", "Expedera",
    "GIGABYTE", "Go!Foton", "Hammerspace", "IMEC", "io.net", "iPronics", "JetCool",
    "Lablup", "Malico Inc.", "MooresLabAI", "Movellus", "Normal Computing", "NJFX",
    "Phison", "Rapt AI", "Rivos", "RunPod", "Sagence AI", "Saxony Trade & Invest",
    "Seagate Technology", "Sify Technologies", "Singtel"
]

# Output artefacts generated by the workflow.
OUTPUT_PATHS = {
    "listing_articles": "ai_dc_articles_raw.json",
    "evaluated_articles": "ai_dc_articles_scored.json",
    "summaries": "ai_dc_articles_summarized.json",
}

# Email configuration overrides.
EMAIL_SETTINGS = {
    "template_name": "email_template.html",
    "template_dir": Path(__file__).resolve().parent,
    "subject_template": "Data Center Weekly News Summary - {today}",
    "from_name": "Data Center News Bot",
}
