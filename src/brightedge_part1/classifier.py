"""Page classification and topic extraction."""

import re
from collections import Counter
from typing import Dict, List, Set
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from brightedge_part1.models import ExtractedPage

STOP_WORDS: Set[str] = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "he",
    "in",
    "is",
    "it",
    "its",
    "of",
    "on",
    "that",
    "the",
    "to",
    "was",
    "were",
    "will",
    "with",
    "you",
    "your",
    "this",
    "their",
    "they",
    "about",
    "into",
    "also",
    "have",
    "had",
    "not",
}


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[A-Za-z][A-Za-z0-9\-']+", text.lower())


def _is_product_page(extracted: ExtractedPage, html: str, final_url: str) -> bool:
    body_lower = extracted.body_text.lower()
    title_lower = (extracted.metadata.title or "").lower()
    description_lower = (extracted.metadata.meta_description or "").lower()
    joined = " ".join([title_lower, description_lower, body_lower[:2500]])
    soup = BeautifulSoup(html, "lxml")

    if soup.find(attrs={"itemtype": re.compile("Product", re.IGNORECASE)}) is not None:
        return True
    if "add to cart" in joined or "buy now" in joined:
        return True
    has_price_pattern = re.search(r"\$\s?\d", joined) is not None
    product_keywords = [
        "customer reviews",
        "specifications",
        "sku",
        "model number",
        "in stock",
    ]
    has_product_keyword = any(keyword in joined for keyword in product_keywords)
    if has_price_pattern and has_product_keyword:
        return True
    return False


def _is_article_page(extracted: ExtractedPage, html: str) -> bool:
    og_type = (extracted.metadata.og_type or "").lower()
    if "article" in og_type or "blog" in og_type:
        return True

    soup = BeautifulSoup(html, "lxml")
    paragraph_count = len(soup.find_all("p"))
    has_article_tag = soup.find("article") is not None
    has_time_tag = soup.find("time") is not None
    if has_article_tag:
        return True
    if paragraph_count >= 8 and has_time_tag:
        return True
    if paragraph_count >= 12:
        return True
    return False


def _count_matching_keywords(text: str, keywords: List[str]) -> int:
    return sum(1 for keyword in keywords if keyword in text)


def _product_score(extracted: ExtractedPage, html: str, final_url: str) -> int:
    soup = BeautifulSoup(html, "lxml")
    title_raw = extracted.metadata.title or ""
    title = title_raw.lower()
    description = (extracted.metadata.meta_description or "").lower()
    body = extracted.body_text.lower()
    joined = " ".join([title, description, body[:3500]])
    parsed_url = urlparse(final_url)
    url_path = parsed_url.path.lower()

    score = 0
    og_type = (extracted.metadata.og_type or "").lower()
    if "product" in og_type:
        score += 4
    if soup.find(attrs={"itemtype": re.compile("Product", re.IGNORECASE)}) is not None:
        score += 4
    if re.search(r'"@type"\s*:\s*"Product"', html, re.IGNORECASE) is not None:
        score += 4
    if _count_matching_keywords(
        text=joined,
        keywords=["add to cart", "buy now", "quantity", "checkout", "out of stock"],
    ) >= 2:
        score += 2
    has_price_pattern = re.search(r"[$€£]\s?\d", joined) is not None
    if has_price_pattern:
        score += 1
    if _count_matching_keywords(
        text=joined,
        keywords=["customer reviews", "model number", "sku", "specifications", "warranty"],
    ) >= 1:
        score += 1
    if has_price_pattern and _count_matching_keywords(
        text=joined, keywords=["add to cart", "buy now", "in stock", "ships from"]
    ) >= 1:
        score += 2
    if re.search(r"/(product|products|item|items|sku|shop|store)/", url_path) is not None:
        score += 1

    path_segments = [segment for segment in url_path.split("/") if segment != ""]
    has_slug_segment = any(segment.count("-") >= 2 for segment in path_segments)
    has_identifier_segment = any(re.search(r"[a-z0-9]{8,}", segment) is not None for segment in path_segments)
    if has_slug_segment and has_identifier_segment:
        score += 2

    query_keys = set(re.findall(r"([a-zA-Z0-9_]+)=", parsed_url.query.lower()))
    if len(query_keys.intersection({"sku", "product", "productid", "item", "itemid"})) >= 1:
        score += 1

    if re.search(r"\b[a-z]{2,}-\d{2,}\b", title) is not None:
        score += 1
    if re.search(r"\b\d+\s?(inch|in|cm|mm|gb|tb|oz|ml|kg|g|pack|piece|pcs|slice)\b", title) is not None:
        score += 1
    if ":" in title_raw:
        brand_prefix = title_raw.split(":", maxsplit=1)[0].strip()
        if 0 < len(brand_prefix.split()) <= 3:
            score += 1

    return score


def _article_score(extracted: ExtractedPage, html: str) -> int:
    soup = BeautifulSoup(html, "lxml")
    og_type = (extracted.metadata.og_type or "").lower()
    paragraph_count = len(soup.find_all("p"))
    has_article_tag = soup.find("article") is not None
    has_time_tag = soup.find("time") is not None
    heading_count = len(extracted.headings)
    body_word_count = len(_tokenize(extracted.body_text))

    score = 0
    if "article" in og_type or "blog" in og_type:
        score += 3
    if has_article_tag:
        score += 2
    if paragraph_count >= 6:
        score += 1
    if has_time_tag:
        score += 1
    if heading_count >= 1:
        score += 1
    if body_word_count >= 250:
        score += 1
    return score


def _news_score(extracted: ExtractedPage, html: str) -> int:
    soup = BeautifulSoup(html, "lxml")
    joined = " ".join(
        [
            (extracted.metadata.title or "").lower(),
            (extracted.metadata.meta_description or "").lower(),
            extracted.body_text.lower()[:4000],
        ]
    )
    og_type = (extracted.metadata.og_type or "").lower()

    score = 0
    has_published_time = (
        "article:published_time" in html.lower() or "article:modified_time" in html.lower()
    )
    if has_published_time:
        score += 1
    if soup.find("time") is not None:
        score += 1
    if "news" in og_type:
        score += 2
    news_keyword_hits = _count_matching_keywords(
        text=joined,
        keywords=[
            "breaking",
            "reporting",
            "journalist",
            "editor",
            "newsroom",
            "correspondent",
            "exclusive",
            "reuters",
            "associated press",
            "ap news",
        ],
    )
    if news_keyword_hits >= 1:
        score += 2

    og_site_name = ""
    og_site_name_meta = soup.find("meta", attrs={"property": "og:site_name"})
    if og_site_name_meta is not None:
        og_site_name = str(og_site_name_meta.get("content", "")).lower()
    if "news" in og_site_name:
        score += 1

    return score


def _score_labels(extracted: ExtractedPage, html: str, final_url: str) -> Dict[str, int]:
    return {
        "product": _product_score(extracted=extracted, html=html, final_url=final_url),
        "article": _article_score(extracted=extracted, html=html),
        "news_article": _news_score(extracted=extracted, html=html),
    }


def classify_page_type(extracted: ExtractedPage, html: str, final_url: str) -> str:
    scores = _score_labels(extracted=extracted, html=html, final_url=final_url)

    if scores["product"] >= 4 and scores["product"] >= scores["article"]:
        return "product"
    if scores["article"] >= 4:
        if scores["news_article"] >= 3:
            return "news_article"
        return "article"
    return "generic"


def extract_topics(extracted: ExtractedPage, min_token_length: int, max_topics: int) -> List[str]:
    title_boost = extracted.metadata.title or ""
    description_boost = extracted.metadata.meta_description or ""
    heading_boost = " ".join(extracted.headings)
    combined_text = " ".join([title_boost, title_boost, description_boost, heading_boost, extracted.body_text])

    tokens = _tokenize(text=combined_text)
    filtered_tokens: List[str] = []
    for token in tokens:
        if len(token) < min_token_length:
            continue
        if token in STOP_WORDS:
            continue
        if token.isnumeric():
            continue
        filtered_tokens.append(token)

    token_counts = Counter(filtered_tokens)
    top_terms = token_counts.most_common(max_topics)
    topics: List[str] = [term for term, _count in top_terms]
    return topics
