"""HTTP fetch utilities."""

from datetime import datetime, timezone
import logging

import httpx

from brightedge_part1.exceptions import FetchError, ResponseTooLargeError, UnsupportedContentTypeError
from brightedge_part1.models import FetchedPage

LOGGER = logging.getLogger(__name__)


def fetch_page_html(
    url: str,
    timeout_seconds: float,
    max_response_bytes: int,
    user_agent: str,
) -> FetchedPage:
    headers = {"User-Agent": user_agent}
    try:
        response = httpx.get(
            url=url,
            headers=headers,
            follow_redirects=True,
            timeout=timeout_seconds,
        )
    except httpx.HTTPError as error:
        LOGGER.error("fetch_failed url=%s error=%s", url, error)
        raise FetchError(f"Failed to fetch URL '{url}': {error}") from error

    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type.lower():
        LOGGER.error("unsupported_content_type url=%s content_type=%s", url, content_type)
        raise UnsupportedContentTypeError(
            f"URL '{url}' returned unsupported content type '{content_type}'."
        )

    content_bytes = response.content
    if len(content_bytes) > max_response_bytes:
        LOGGER.error(
            "response_too_large url=%s size=%s max_size=%s",
            url,
            len(content_bytes),
            max_response_bytes,
        )
        raise ResponseTooLargeError(
            f"URL '{url}' exceeded max payload size {max_response_bytes} bytes."
        )

    fetched_at_iso = datetime.now(tz=timezone.utc).isoformat()
    return FetchedPage(
        requested_url=url,
        final_url=str(response.url),
        http_status=response.status_code,
        content_type=content_type,
        html=response.text,
        fetched_at_iso=fetched_at_iso,
    )
