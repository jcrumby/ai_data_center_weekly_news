"""Registry of supported article collection methods."""

from __future__ import annotations

from typing import Any, Awaitable, Callable, Mapping

from core.api import collect_from_api
from core.listing import collect_from_listing
from core.rss import collect_from_rss

SyncCollector = Callable[[Mapping[str, Any], set[str]], list[dict[str, Any]]]
AsyncCollector = Callable[..., Awaitable[list[dict[str, Any]]]]

SYNC_COLLECTORS: dict[str, SyncCollector] = {
    "rss": collect_from_rss,
    "api": collect_from_api,
}

ASYNC_COLLECTORS: dict[str, AsyncCollector] = {
    "listing": collect_from_listing,
}


def get_sync_collector(method: str) -> SyncCollector | None:
    return SYNC_COLLECTORS.get(method)


def get_async_collector(method: str) -> AsyncCollector | None:
    return ASYNC_COLLECTORS.get(method)


__all__ = [
    "ASYNC_COLLECTORS",
    "SYNC_COLLECTORS",
    "collect_from_api",
    "collect_from_listing",
    "collect_from_rss",
    "get_async_collector",
    "get_sync_collector",
]
