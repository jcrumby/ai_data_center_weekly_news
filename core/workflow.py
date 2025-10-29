"""Shared orchestration helpers for event workflows."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable, Mapping, Sequence

import requests

from core.crawler import webcrawler  # type: ignore F401
from core.email import send_articles_email

from .sources import get_async_collector, get_sync_collector


async def collect_article_candidates(
    source_sites: Sequence[Mapping[str, Any]],
    *,
    default_max_articles: int,
    crawler_kwargs: Mapping[str, Any] | None = None,
    listing_prompt: str,
    listing_throttle_seconds: float = 0.0,
    today: datetime | None = None,
) -> list[dict[str, Any]]:
    """Gather article candidates across RSS, API, and listing-based sources."""
    crawler_kwargs = dict(crawler_kwargs or {})
    today = today or datetime.utcnow()

    seen_urls: set[str] = set()
    candidates: list[dict[str, Any]] = []

    for site in source_sites:
        method = site.get("method", "listing")
        collector = get_sync_collector(method)
        if collector is None:
            continue
        session: requests.Session | None = None
        if method == "api":
            session = requests.Session()
        try:
            articles = collector(
                site,
                seen_urls,
                default_max_articles=default_max_articles,
                session=session,
            )
        finally:
            if session is not None:
                session.close()
        if articles:
            candidates.extend(articles)

    listing_sites = [site for site in source_sites if site.get("method", "listing") == "listing"]
    async_collector = get_async_collector("listing")
    if not listing_sites or not async_collector:
        return candidates

    async with webcrawler(**crawler_kwargs) as crawler:
        for site in listing_sites:
            prompt_template = site.get("metadata_prompt") or listing_prompt
            articles = await async_collector(
                crawler,
                site,
                seen_urls,
                prompt_template=prompt_template,
                today=today,
                default_max_articles=default_max_articles,
            )
            if articles:
                candidates.extend(articles)

            if listing_throttle_seconds:
                await asyncio.sleep(listing_throttle_seconds)

    return candidates


def filter_recent_articles(
    articles: Iterable[dict[str, Any]],
    *,
    days: int = 7,
) -> list[dict[str, Any]]:
    """Keep only articles newer than N days (inclusive)."""
    cutoff = datetime.utcnow().replace(tzinfo=timezone.utc) - timedelta(days=days)

    filtered: list[dict[str, Any]] = []
    for art in articles:
        date_str = art.get("date")
        if not date_str:
            filtered.append(art)
            continue
        try:
            dt = datetime.fromisoformat(str(date_str).replace("Z", "+00:00"))
        except Exception:
            filtered.append(art)
            continue
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        if dt >= cutoff:
            filtered.append(art)

    return filtered


def dispatch_newsletter_email(
    articles: Iterable[dict[str, Any]],
    *,
    email_settings: Mapping[str, Any],
    min_score: int,
) -> None:
    """Send the curated email if there are eligible articles."""
    articles = list(articles)
    if not articles:
        print("No recent articles to email; skipping send.")
        return

    send_articles_email(
        articles,
        min_score=min_score,
        template_name=email_settings["template_name"],
        template_dir=email_settings["template_dir"],
        subject_template=email_settings["subject_template"],
        sender_name=email_settings.get("from_name"),
    )


__all__ = [
    "collect_article_candidates",
    "dispatch_newsletter_email",
    "filter_recent_articles",
]
