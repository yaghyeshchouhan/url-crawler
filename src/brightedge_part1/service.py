"""Core orchestration service for URL analysis."""

from brightedge_part1.classifier import classify_page_type, extract_topics
from brightedge_part1.fetcher import fetch_page_html
from brightedge_part1.extractor import extract_page_data
from brightedge_part1.models import AnalyzeResponse, AppConfig
from brightedge_part1.security import validate_public_http_url


def analyze_url(url: str, config: AppConfig) -> AnalyzeResponse:
    validate_public_http_url(url=url)

    fetched_page = fetch_page_html(
        url=url,
        timeout_seconds=config.request_timeout_seconds,
        max_response_bytes=config.max_response_bytes,
        user_agent=config.user_agent,
    )

    extracted_page = extract_page_data(html=fetched_page.html, body_text_limit=config.body_text_limit)
    page_type = classify_page_type(
        extracted=extracted_page,
        html=fetched_page.html,
        final_url=fetched_page.final_url,
    )
    topics = extract_topics(
        extracted=extracted_page,
        min_token_length=config.min_token_length,
        max_topics=config.max_topics,
    )

    return AnalyzeResponse(
        requested_url=fetched_page.requested_url,
        final_url=fetched_page.final_url,
        fetched_at_iso=fetched_page.fetched_at_iso,
        http_status=fetched_page.http_status,
        content_type=fetched_page.content_type,
        metadata=extracted_page.metadata,
        page_type=page_type,
        topics=topics,
        body_text=extracted_page.body_text,
    )
