"""Pydantic models for request/response and internal DTOs."""

from typing import List, Optional

from pydantic import BaseModel, HttpUrl


class AppConfig(BaseModel):
    request_timeout_seconds: float
    max_response_bytes: int
    user_agent: str
    max_topics: int
    min_token_length: int
    body_text_limit: int


class AnalyzeRequest(BaseModel):
    url: HttpUrl


class PageMetadata(BaseModel):
    title: Optional[str]
    meta_description: Optional[str]
    canonical_url: Optional[str]
    og_title: Optional[str]
    og_description: Optional[str]
    og_type: Optional[str]
    og_url: Optional[str]
    language: Optional[str]
    charset: Optional[str]


class FetchedPage(BaseModel):
    requested_url: str
    final_url: str
    http_status: int
    content_type: str
    html: str
    fetched_at_iso: str


class ExtractedPage(BaseModel):
    metadata: PageMetadata
    body_text: str
    headings: List[str]


class AnalyzeResponse(BaseModel):
    requested_url: str
    final_url: str
    fetched_at_iso: str
    http_status: int
    content_type: str
    metadata: PageMetadata
    page_type: str
    topics: List[str]
    body_text: str


class ErrorResponse(BaseModel):
    error: str
