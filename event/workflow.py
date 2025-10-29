"""AI Data Center weekly automation pipeline."""

from __future__ import annotations

import asyncio
from typing import Any, Iterable

from core.gemini import (
    crawl_and_summarize_articles,
    evaluate_articles_with_gemini,
    save_json,
)
from core.workflow import (
    collect_article_candidates,
    dispatch_newsletter_email,
    filter_recent_articles,
)
from event.config import (
    ARTICLE_TEXT_MAX_CHARS,
    ARTICLE_THROTTLE_SECONDS,
    CRAWLER_KWARGS,
    DEFAULT_MAX_ARTICLES_PER_SITE,
    EMAIL_SETTINGS,
    LISTING_THROTTLE_SECONDS,
    OUTPUT_PATHS,
    RELEVANCE_BATCH_SIZE,
    RELEVANCE_THRESHOLD,
    SOURCE_SITES,
    SPONSOR_KEYWORDS,
    SUMMARY_BATCH_SIZE,
    SUMMARY_PAUSE_SECONDS,
)
from event.prompts import (
    LISTING_METADATA_PROMPT,
    RELEVANCE_PROMPT,
    SUMMARY_PROMPT_TEMPLATE,
)


def _collect_candidates() -> list[dict[str, Any]]:
    return asyncio.run(
        collect_article_candidates(
            SOURCE_SITES,
            default_max_articles=DEFAULT_MAX_ARTICLES_PER_SITE,
            crawler_kwargs=CRAWLER_KWARGS,
            listing_prompt=LISTING_METADATA_PROMPT,
            listing_throttle_seconds=LISTING_THROTTLE_SECONDS,
        )
    )


def _evaluate_candidates(
    candidates: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    eval_input = [
        {k: v for k, v in art.items() if k not in ("full_text", "_feed_full_text")}
        for art in candidates
    ]
    evaluated_payload = evaluate_articles_with_gemini(
        eval_input,
        RELEVANCE_PROMPT,
        batch_size=RELEVANCE_BATCH_SIZE,
    )

    if len(evaluated_payload) != len(candidates):
        print(f"Warning: Gemini returned {len(evaluated_payload)} items for {len(candidates)} inputs.")

    for original, updated in zip(candidates, evaluated_payload):
        original.update(updated)

    return candidates, evaluated_payload


def _mark_feed_content(candidates: Iterable[dict[str, Any]]) -> None:
    for art in candidates:
        if (
            art.get("relevance_score", 0) >= RELEVANCE_THRESHOLD
            and art.get("_feed_full_text")
        ):
            art["full_text"] = art["_feed_full_text"]
            art["_skip_crawl"] = True


def _summarise_articles(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return asyncio.run(
        crawl_and_summarize_articles(
            candidates,
            min_relevance=RELEVANCE_THRESHOLD,
            sponsor_names=SPONSOR_KEYWORDS,
            summary_prompt_template=SUMMARY_PROMPT_TEMPLATE,
            crawler_kwargs=CRAWLER_KWARGS,
            batch_size=SUMMARY_BATCH_SIZE,
            throttle_seconds=ARTICLE_THROTTLE_SECONDS,
            pause_between_batches=SUMMARY_PAUSE_SECONDS,
            text_max_chars=ARTICLE_TEXT_MAX_CHARS,
        )
    )


def main() -> None:
    candidates = _collect_candidates()
    candidates = filter_recent_articles(candidates, days=7)
    save_json(candidates, OUTPUT_PATHS["listing_articles"])

    if not candidates:
        print("No articles discovered from listings; skipping remaining steps.")
        return

    candidates, evaluated_payload = _evaluate_candidates(candidates)
    save_json(candidates, OUTPUT_PATHS["evaluated_articles"])

    if not evaluated_payload:
        print("Gemini evaluation returned no data; stopping.")
        return

    _mark_feed_content(candidates)

    summaries = _summarise_articles(candidates)
    save_json(summaries, OUTPUT_PATHS["summaries"])

    recent_summaries = filter_recent_articles(summaries, days=7)
    dispatch_newsletter_email(
        recent_summaries,
        email_settings=EMAIL_SETTINGS,
        min_score=RELEVANCE_THRESHOLD,
    )


if __name__ == "__main__":
    main()
