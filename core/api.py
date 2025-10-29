"""Reusable helpers for collecting articles from JSON/REST APIs."""

from __future__ import annotations

import copy
import json
from typing import Any, Mapping, MutableMapping, Sequence
from urllib.parse import urljoin

import requests

from .text import clean_html, normalise_date_string, normalise_url


def _extract_json_value(data: Any, path: str | Sequence[str] | None) -> Any:
    if not path:
        return None
    segments: list[Any] = []
    parts = [path] if isinstance(path, str) else list(path)
    for part in parts:
        if isinstance(part, str):
            segments.extend(tok for tok in part.split(".") if tok)
        else:
            segments.append(part)

    current = data
    for segment in segments:
        if current is None:
            return None
        if isinstance(segment, int):
            if isinstance(current, list) and 0 <= segment < len(current):
                current = current[segment]
            else:
                return None
            continue
        if isinstance(current, dict):
            current = current.get(segment)
            continue
        if isinstance(current, list):
            try:
                idx = int(segment)
            except (TypeError, ValueError):
                return None
            if 0 <= idx < len(current):
                current = current[idx]
            else:
                return None
            continue
        return None
    return current


def _set_nested_value(data: MutableMapping[str, Any], dotted_key: str, value: Any) -> None:
    target: MutableMapping[str, Any] = data
    parts = dotted_key.split(".")
    for part in parts[:-1]:
        existing = target.get(part)
        if not isinstance(existing, MutableMapping):
            existing = {}
            target[part] = existing
        target = existing
    target[parts[-1]] = value


def _encode_params(params: Mapping[str, Any]) -> dict[str, Any]:
    encoded: dict[str, Any] = {}
    for key, value in params.items():
        if isinstance(value, (dict, list)):
            encoded[key] = json.dumps(value, separators=(",", ":"))
        else:
            encoded[key] = value
    return encoded


def collect_from_api(
    site: Mapping[str, Any],
    seen_urls: set[str],
    *,
    default_max_articles: int,
    session: requests.Session | None = None,
) -> list[dict[str, Any]]:
    api_cfg: Mapping[str, Any] = site.get("api_config") or {}
    base_url = api_cfg.get("base_url")
    if not base_url:
        print(f"Skipping API site {site.get('name', 'unknown')}: missing base_url.")
        return []

    params_template: MutableMapping[str, Any] = copy.deepcopy(api_cfg.get("params_template", {}))
    pagination: Mapping[str, Any] = api_cfg.get("pagination", {})
    fields: Mapping[str, Any] = api_cfg.get("fields", {})
    headers: Mapping[str, str] | None = api_cfg.get("headers")
    cookies: Mapping[str, str] | None = api_cfg.get("cookies")
    timeout = api_cfg.get("timeout", 30)
    url_prefix = api_cfg.get("url_prefix", "")
    items_path = api_cfg.get("items_path")
    preload_urls: Sequence[str] = api_cfg.get("preload_urls", []) or []

    max_articles = site.get("max_articles", default_max_articles)
    page_limit = max(1, int(site.get("page_limit", 1)))

    page_size = pagination.get("page_size") or params_template.get("size") or max_articles
    page_size = int(page_size) if page_size else None
    pagination_type = pagination.get("type", "offset")
    offset_param = pagination.get("offset_param", "offset")
    size_param = pagination.get("size_param", "size")
    page_param = pagination.get("page_param", "page")
    start_page = pagination.get("start", 1 if pagination_type == "page" else 0)
    cursor_param = pagination.get("cursor_param", "cursor")
    cursor_value = pagination.get("cursor_start")

    articles: list[dict[str, Any]] = []

    offset_default = _extract_json_value(params_template, offset_param) if offset_param else None
    try:
        current_offset = int(offset_default) if offset_default is not None else 0
    except (TypeError, ValueError):
        current_offset = 0

    owning_session = session or requests.Session()
    if headers:
        owning_session.headers.update(headers)
    if cookies:
        for key, value in cookies.items():
            owning_session.cookies.set(key, value)

    for preload_url in preload_urls:
        try:
            owning_session.get(preload_url, timeout=timeout)
        except Exception as exc:
            print(f"Preload request failed for {site['name']} ({preload_url}): {exc}")

    for page_index in range(page_limit):
        if len(articles) >= max_articles:
            break

        params = copy.deepcopy(params_template)

        if pagination_type == "offset":
            _set_nested_value(params, offset_param, current_offset)
            if page_size is not None:
                _set_nested_value(params, size_param, page_size)
        elif pagination_type == "page":
            _set_nested_value(params, page_param, start_page + page_index)
            if page_size is not None:
                _set_nested_value(params, size_param, page_size)
        elif pagination_type == "cursor":
            if cursor_value is None and page_index > 0:
                break
            if cursor_value is not None:
                _set_nested_value(params, cursor_param, cursor_value)
            if page_size is not None:
                _set_nested_value(params, size_param, page_size)

        encoded_params = _encode_params(params)

        try:
            response = owning_session.request(
                api_cfg.get("http_method", "GET"),
                base_url,
                params=encoded_params,
                timeout=timeout,
            )
            response.raise_for_status()
        except Exception as exc:
            print(f"Failed to fetch API data for {site['name']} (page {page_index + 1}): {exc}")
            break

        try:
            payload = response.json()
        except Exception as exc:
            print(f"Failed to parse API JSON for {site['name']} (page {page_index + 1}): {exc}")
            break

        entries = _extract_json_value(payload, items_path) if items_path else payload
        if isinstance(entries, dict):
            for key in ("results", "data", "items", "articles"):
                value = entries.get(key)
                if isinstance(value, list):
                    entries = value
                    break
        if not isinstance(entries, list):
            print(f"API response for {site['name']} did not return a list of articles.")
            break

        for item in entries:
            if len(articles) >= max_articles or not isinstance(item, dict):
                continue

            raw_url = _extract_json_value(item, fields.get("url", "url"))
            if not raw_url:
                continue
            url = str(raw_url)
            if url_prefix:
                url = urljoin(url_prefix, url)

            norm_url = normalise_url(url)
            if norm_url in seen_urls:
                continue

            raw_title = _extract_json_value(item, fields.get("title"))
            title = str(raw_title).strip() if raw_title else "Untitled"

            raw_description = _extract_json_value(item, fields.get("description"))
            description = clean_html(str(raw_description)) if raw_description else ""

            raw_date = _extract_json_value(item, fields.get("date"))
            date_value = normalise_date_string(str(raw_date)) if raw_date else None

            articles.append(
                {
                    "title": title,
                    "description": description or title,
                    "url": url,
                    "date": date_value,
                    "source_section": site["name"],
                    "sponsors": [],
                }
            )
            seen_urls.add(norm_url)

        if pagination_type == "offset":
            current_offset += page_size or len(entries)
        elif pagination_type == "cursor":
            cursor_value = _extract_json_value(payload, pagination.get("cursor_path", "next"))
            if not cursor_value:
                break

    return articles


__all__ = [
    "collect_from_api",
]
