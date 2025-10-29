"""Reusable text and date utility helpers."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from html import unescape
from typing import Final

from email.utils import parsedate_to_datetime

ISO_DATE_REGEX: Final[re.Pattern[str]] = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
ISO_DATE_TIME_REGEX: Final[re.Pattern[str]] = re.compile(
    r"\b\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:Z|[+-]\d{2}:?\d{2})\b"
)
SLASH_DATE_REGEX: Final[re.Pattern[str]] = re.compile(r"\b\d{4}\s*/\s*\d{2}\s*/\s*\d{2}\b")
MONTH_NAME_REGEX: Final[re.Pattern[str]] = re.compile(
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+\d{1,2},\s+\d{4}\b",
    re.IGNORECASE,
)
MONTH_ABBR_REGEX: Final[re.Pattern[str]] = re.compile(
    r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?[\s]+\d{1,2},\s+\d{4}\b",
    re.IGNORECASE,
)
EU_DATE_REGEX: Final[re.Pattern[str]] = re.compile(
    r"\b\d{1,2}\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b",
    re.IGNORECASE,
)
DAY_MONTH_ABBR_REGEX: Final[re.Pattern[str]] = re.compile(
    r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{4}\b",
    re.IGNORECASE,
)
MONTH_NAME_NO_COMMA_REGEX: Final[re.Pattern[str]] = re.compile(
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)"
    r"\s+\d{1,2}\s+\d{4}\b",
    re.IGNORECASE,
)
MONTH_ABBR_NO_COMMA_REGEX: Final[re.Pattern[str]] = re.compile(
    r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2}\s+\d{4}\b",
    re.IGNORECASE,
)
MONTH_NAME_DAY_ONLY_REGEX: Final[re.Pattern[str]] = re.compile(
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}\b",
    re.IGNORECASE,
)
MONTH_ABBR_DAY_ONLY_REGEX: Final[re.Pattern[str]] = re.compile(
    r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2}\b",
    re.IGNORECASE,
)
HTML_BREAK_TAGS: Final[re.Pattern[str]] = re.compile(r"</?(?:p|br|div|li|h[1-6])[^>]*>", re.IGNORECASE)
HTML_TAGS: Final[re.Pattern[str]] = re.compile(r"<[^>]+>")


def normalise_url(url: str) -> str:
    """Return a canonical representation of a URL for duplicate detection."""
    return url.rstrip("/")


def clean_html(value: str | None, *, preserve_paragraphs: bool = False) -> str:
    """Strip basic HTML markup and optionally preserve paragraph breaks."""
    if not value:
        return ""

    text = unescape(value)
    if preserve_paragraphs:
        text = HTML_BREAK_TAGS.sub("\n", text)
    else:
        text = HTML_BREAK_TAGS.sub(" ", text)

    text = HTML_TAGS.sub(" ", text)
    text = re.sub(r"\r\n?", "\n", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)

    if preserve_paragraphs:
        text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def parse_rss_date(value: str | None) -> str | None:
    """Convert an RSS date string into ISO 8601 (UTC) if possible."""
    if not value:
        return None
    try:
        dt = parsedate_to_datetime(value)
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc).isoformat()
        return dt.astimezone(timezone.utc).isoformat()
    except Exception:
        return None


def normalise_date_string(value: str | None) -> str | None:
    """Best-effort coercion of free-form date strings to ISO 8601."""
    if not value:
        return None
    value = value.strip()
    if not value:
        return None

    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat()
    except Exception:
        pass

    parsed = parse_rss_date(value)
    if parsed:
        return parsed

    for pattern, fmt in (
        (ISO_DATE_TIME_REGEX, "%Y-%m-%dT%H:%M:%S%z"),
        (ISO_DATE_REGEX, "%Y-%m-%d"),
        (SLASH_DATE_REGEX, "%Y/%m/%d"),
        (MONTH_NAME_REGEX, "%B %d, %Y"),
        (MONTH_ABBR_REGEX, "%b %d, %Y"),
        (EU_DATE_REGEX, "%d %B %Y"),
        (DAY_MONTH_ABBR_REGEX, "%d %b %Y"),
        (MONTH_NAME_NO_COMMA_REGEX, "%B %d %Y"),
        (MONTH_ABBR_NO_COMMA_REGEX, "%b %d %Y"),
    ):
        match = pattern.search(value)
        if not match:
            continue

        raw = match.group(0)
        normalised = raw.replace("\u00a0", " ").strip()
        if fmt == "%Y/%m/%d":
            normalised = re.sub(r"\s*/\s*", "/", normalised)
        if fmt in ("%B %d, %Y", "%b %d, %Y", "%d %B %Y"):
            normalised = normalised.replace("  ", " ")

        try:
            if fmt == "%Y/%m/%d":
                dt = datetime.strptime(normalised, "%Y/%m/%d")  # type: ignore[arg-type]
            else:
                dt = datetime.strptime(normalised.replace(".", ""), fmt)
            return dt.replace(tzinfo=timezone.utc).isoformat()
        except Exception:
            continue

    current_year = datetime.utcnow().year
    now = datetime.utcnow().replace(tzinfo=timezone.utc)

    def _coerce_month_day(match_obj: re.Match[str] | None, fmt: str) -> str | None:
        if not match_obj:
            return None
        token = match_obj.group(0).replace("\u00a0", " ").strip()
        token = re.sub(r"\s+", " ", token)
        token = token.replace("Sept.", "Sep").replace("Sept", "Sep").replace("sept", "Sep")
        token = token.title()
        token = token.replace("Sep.", "Sep")
        for year in (current_year, current_year - 1):
            candidate = f"{token} {year}"
            try:
                clean_candidate = candidate.replace(".", "")
                dt = datetime.strptime(clean_candidate, fmt)
            except Exception:
                continue
            dt = dt.replace(tzinfo=timezone.utc)
            if dt > now + timedelta(days=1):
                continue
            return dt.isoformat()
        return None

    iso_guess = _coerce_month_day(MONTH_NAME_DAY_ONLY_REGEX.search(value), "%B %d %Y")
    if not iso_guess:
        iso_guess = _coerce_month_day(MONTH_ABBR_DAY_ONLY_REGEX.search(value), "%b %d %Y")
    if iso_guess:
        return iso_guess

    return value


__all__ = [
    "clean_html",
    "normalise_date_string",
    "normalise_url",
    "parse_rss_date",
]
