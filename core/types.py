"""TypedDict definitions for site configuration structures."""

from __future__ import annotations

from typing import Any, Mapping, NotRequired, Sequence, TypedDict


class PaginationConfig(TypedDict, total=False):
    type: str
    page_size: int
    offset_param: str
    size_param: str
    page_param: str
    start: int
    cursor_param: str
    cursor_start: Any
    cursor_path: str


class APIFieldsConfig(TypedDict, total=False):
    title: str
    url: str
    description: str
    date: str


class APIConfig(TypedDict, total=False):
    base_url: str
    http_method: str
    timeout: int
    params_template: Mapping[str, Any]
    pagination: PaginationConfig
    fields: APIFieldsConfig
    items_path: str | Sequence[str]
    url_prefix: str
    headers: Mapping[str, str]
    cookies: Mapping[str, str]
    preload_urls: Sequence[str]


class SiteConfig(TypedDict, total=False):
    name: str
    method: str
    feed_url: str
    listing_url: str
    api_config: APIConfig
    max_articles: int
    page_limit: int
    use_feed_content: bool
    metadata_prompt: str
    rss_headers: Mapping[str, str]
    rss_timeout: int


__all__ = [
    "APIConfig",
    "APIFieldsConfig",
    "PaginationConfig",
    "SiteConfig",
]
