"""Unit tests for extraction and classification behavior."""

from brightedge_part1.classifier import classify_page_type, extract_topics
from brightedge_part1.extractor import extract_page_data

PRODUCT_HTML = """
<html lang="en">
  <head>
    <title>Compact 2-Slice Toaster</title>
    <meta name="description" content="Stainless steel toaster for small kitchens." />
    <meta property="og:type" content="product" />
    <meta property="og:title" content="Compact 2-Slice Toaster" />
    <meta property="og:description" content="Buy now with free shipping." />
  </head>
  <body>
    <h1>Compact 2-Slice Toaster</h1>
    <p>Price: $29.99</p>
    <button>Add to cart</button>
  </body>
</html>
"""

ARTICLE_HTML = """
<html lang="en">
  <head>
    <title>How to Start Camping with Friends</title>
    <meta name="description" content="Practical steps to introduce friends to outdoors." />
    <meta property="og:type" content="article" />
  </head>
  <body>
    <article>
      <h1>How to Start Camping with Friends</h1>
      <h2>Pick the right trail</h2>
      <p>Start with short routes and reliable weather.</p>
      <p>Bring enough water and keep expectations realistic.</p>
      <p>Focus on fun and safety in your first trip.</p>
      <time datetime="2025-01-01">Jan 1, 2025</time>
    </article>
  </body>
</html>
"""


def test_extract_metadata_and_body() -> None:
    extracted = extract_page_data(html=PRODUCT_HTML, body_text_limit=12_000)
    assert extracted.metadata.title == "Compact 2-Slice Toaster"
    assert extracted.metadata.meta_description == "Stainless steel toaster for small kitchens."
    assert "toaster" in extracted.body_text.lower()


def test_classify_product_page() -> None:
    extracted = extract_page_data(html=PRODUCT_HTML, body_text_limit=12_000)
    page_type = classify_page_type(
        extracted=extracted,
        html=PRODUCT_HTML,
        final_url="https://www.amazon.com/dp/B009GQ034C",
    )
    assert page_type == "product"


def test_classify_article_and_topics() -> None:
    extracted = extract_page_data(html=ARTICLE_HTML, body_text_limit=12_000)
    page_type = classify_page_type(
        extracted=extracted,
        html=ARTICLE_HTML,
        final_url="https://blog.rei.com/camp/how-to-start-camping",
    )
    topics = extract_topics(extracted=extracted, min_token_length=3, max_topics=8)

    assert page_type == "article"
    assert len(topics) > 0
    assert "camping" in topics
