"""Helpers for extracting article metadata from listing pages via Crawl4AI + Gemini."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping
from urllib.parse import urljoin

from core.crawler import fetch_markdown
from core.gemini import generate_json_with_retry

from .text import normalise_date_string, normalise_url


async def collect_from_listing(
    crawler,
    site: Mapping[str, Any],
    seen_urls: set[str],
    *,
    prompt_template: str,
    today: datetime,
    default_max_articles: int,
) -> list[dict[str, Any]]:
    listing_url = site.get("listing_url")
    if not listing_url:
        return []

    listing_markdown = await fetch_markdown(crawler, listing_url)
    if not listing_markdown:
        return []

    prompt = prompt_template.format(
        site_name=site["name"],
        today=today.strftime("%B %d, %Y"),
        markdown=listing_markdown,
    )

    try:
        items = generate_json_with_retry(prompt)
    except Exception as exc:
        print(f"Failed to extract metadata for {site['name']}: {exc}")
        return []

    if not isinstance(items, list):
        print(f"Metadata prompt for {site['name']} did not return a list.")
        return []

    articles: list[dict[str, Any]] = []
    max_articles = site.get("max_articles", default_max_articles)

    for raw in items:
        if not isinstance(raw, dict):
            continue
        url = str(raw.get("url", "")).strip()
        if not url:
            continue
        if not url.lower().startswith("http"):
            url = urljoin(listing_url, url)

        norm_url = normalise_url(url)
        if norm_url in seen_urls:
            continue

        article = {
            "title": (raw.get("title") or "").strip() or "Untitled",
            "description": (raw.get("description") or "").strip(),
            "url": url,
            "date": normalise_date_string(raw.get("date")),
            "source_section": site["name"],
            "sponsors": [],
        }

        articles.append(article)
        seen_urls.add(norm_url)

        if len(articles) >= max_articles:
            break

    return articles


__all__ = [
    "collect_from_listing",
]
