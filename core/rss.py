"""Utilities for gathering articles from RSS feeds."""

from __future__ import annotations

from typing import Any, Mapping

import requests
from xml.etree import ElementTree as ET

from .text import clean_html, normalise_url, parse_rss_date

DEFAULT_RSS_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
}


def collect_from_rss(
    site: Mapping[str, Any],
    seen_urls: set[str],
    *,
    default_max_articles: int,
    session: requests.Session | None = None,
) -> list[dict[str, Any]]:
    feed_url = site.get("feed_url") or site.get("listing_url")
    if not feed_url:
        return []

    headers = {**DEFAULT_RSS_HEADERS, **(site.get("rss_headers") or {})}
    timeout = site.get("rss_timeout", 30)

    owning_session = session or requests.Session()

    try:
        response = owning_session.get(feed_url, timeout=timeout, headers=headers)
        response.raise_for_status()
    except Exception as exc:
        print(f"Failed to fetch RSS feed {feed_url}: {exc}")
        return []

    try:
        root = ET.fromstring(response.content)
    except ET.ParseError as exc:
        print(f"Failed to parse RSS feed {feed_url}: {exc}")
        return []

    max_articles = site.get("max_articles", default_max_articles)
    use_feed_content = site.get("use_feed_content", False)
    articles: list[dict[str, Any]] = []

    items = root.findall(".//item")
    for item in items:
        link = (item.findtext("link") or "").strip()
        if not link:
            continue
        norm_url = normalise_url(link)
        if norm_url in seen_urls:
            continue

        title = clean_html(item.findtext("title")) or "Untitled"
        description_raw = item.findtext("description") or ""
        content_node = item.find("{http://purl.org/rss/1.0/modules/content/}encoded")
        content_raw = content_node.text if content_node is not None and content_node.text else ""
        pub_date = parse_rss_date(item.findtext("pubDate"))

        description_text = clean_html(description_raw)
        description_text_single = description_text.replace("\n", " ").strip()
        content_text = clean_html(content_raw, preserve_paragraphs=True)

        article = {
            "title": title,
            "description": description_text_single or title,
            "url": link,
            "date": pub_date,
            "source_section": site["name"],
            "sponsors": [],
        }

        if use_feed_content and content_text:
            article["_feed_full_text"] = content_text
            article["_skip_crawl"] = True

        articles.append(article)
        seen_urls.add(norm_url)

        if len(articles) >= max_articles:
            break

    return articles


__all__ = [
    "collect_from_rss",
]
