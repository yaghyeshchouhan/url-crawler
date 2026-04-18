"""Run local smoke tests against the /analyze endpoint."""

import json
from typing import List

import httpx

TEST_URLS: List[str] = [
    "http://www.amazon.com/Cuisinart-CPT-122-Compact-2-SliceToaster/dp/B009GQ034C/ref=sr_1_1?s=kitchen&ie=UTF8&qid=1431620315&sr=11&keywords=toaster",
    "http://blog.rei.com/camp/how-to-introduce-your-indoorsy-friend-to-the-outdoors/",
    "https://www.cnn.com/2025/09/23/tech/google-study-90-percent-tech-jobs-ai",
]


def run_smoke_tests(base_url: str) -> None:
    for url in TEST_URLS:
        response = httpx.post(url=f"{base_url}/analyze", json={"url": url}, timeout=25.0)
        print(f"\nRequest URL: {url}")
        print(f"Status: {response.status_code}")
        if response.status_code >= 400:
            print(response.text)
            continue
        payload = response.json()
        compact_payload = {
            "page_type": payload.get("page_type"),
            "title": (payload.get("metadata") or {}).get("title"),
            "topics": payload.get("topics"),
            "body_text_length": len(payload.get("body_text", "")),
        }
        print(json.dumps(compact_payload, indent=2))


if __name__ == "__main__":
    run_smoke_tests(base_url="http://127.0.0.1:8000")
