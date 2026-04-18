"""HTML metadata and body extraction."""

from typing import List, Optional

from bs4 import BeautifulSoup
from readability import Document

from brightedge_part1.models import ExtractedPage, PageMetadata


def _extract_meta_tag(soup: BeautifulSoup, attr_name: str, attr_value: str) -> Optional[str]:
    tag = soup.find("meta", attrs={attr_name: attr_value})
    if tag is None:
        return None
    content = tag.get("content")
    if content is None:
        return None
    cleaned = content.strip()
    if cleaned == "":
        return None
    return cleaned


def _extract_title(soup: BeautifulSoup) -> Optional[str]:
    if soup.title is None:
        return None
    if soup.title.string is None:
        return None
    cleaned = soup.title.string.strip()
    if cleaned == "":
        return None
    return cleaned


def _extract_canonical(soup: BeautifulSoup) -> Optional[str]:
    link = soup.find("link", attrs={"rel": "canonical"})
    if link is None:
        return None
    href = link.get("href")
    if href is None:
        return None
    cleaned = href.strip()
    if cleaned == "":
        return None
    return cleaned


def _extract_language(soup: BeautifulSoup) -> Optional[str]:
    html_tag = soup.find("html")
    if html_tag is None:
        return None
    language = html_tag.get("lang")
    if language is None:
        return None
    cleaned = language.strip()
    if cleaned == "":
        return None
    return cleaned


def _extract_charset(soup: BeautifulSoup) -> Optional[str]:
    charset_direct = soup.find("meta", attrs={"charset": True})
    if charset_direct is not None:
        value = charset_direct.get("charset")
        if isinstance(value, str):
            cleaned_direct = value.strip()
            if cleaned_direct != "":
                return cleaned_direct
    content_type = soup.find("meta", attrs={"http-equiv": "Content-Type"})
    if content_type is None:
        return None
    content = content_type.get("content")
    if not isinstance(content, str):
        return None
    content_lower = content.lower()
    marker = "charset="
    if marker not in content_lower:
        return None
    charset = content_lower.split(marker, maxsplit=1)[1].strip()
    if charset == "":
        return None
    return charset


def _extract_main_text(html: str) -> str:
    article_html = Document(html).summary()
    article_soup = BeautifulSoup(article_html, "lxml")
    article_text = article_soup.get_text(separator=" ", strip=True)
    if article_text != "":
        return article_text
    full_soup = BeautifulSoup(html, "lxml")
    return full_soup.get_text(separator=" ", strip=True)


def _extract_headings(soup: BeautifulSoup) -> List[str]:
    headings: List[str] = []
    heading_tags = soup.find_all(["h1", "h2", "h3"])
    for tag in heading_tags:
        text = tag.get_text(separator=" ", strip=True)
        if text != "":
            headings.append(text)
    return headings


def extract_page_data(html: str, body_text_limit: int) -> ExtractedPage:
    soup = BeautifulSoup(html, "lxml")

    metadata = PageMetadata(
        title=_extract_title(soup=soup),
        meta_description=_extract_meta_tag(soup=soup, attr_name="name", attr_value="description"),
        canonical_url=_extract_canonical(soup=soup),
        og_title=_extract_meta_tag(soup=soup, attr_name="property", attr_value="og:title"),
        og_description=_extract_meta_tag(soup=soup, attr_name="property", attr_value="og:description"),
        og_type=_extract_meta_tag(soup=soup, attr_name="property", attr_value="og:type"),
        og_url=_extract_meta_tag(soup=soup, attr_name="property", attr_value="og:url"),
        language=_extract_language(soup=soup),
        charset=_extract_charset(soup=soup),
    )

    main_text = _extract_main_text(html=html)
    truncated_text = main_text[:body_text_limit]
    headings = _extract_headings(soup=soup)

    return ExtractedPage(metadata=metadata, body_text=truncated_text, headings=headings)
