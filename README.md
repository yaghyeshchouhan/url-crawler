# BrightEdge Assignment - Part 1

This project implements Part 1 of the BrightEdge scale assignment:

- Input: any URL
- Output: extracted HTML metadata + body text + page classification + relevant topics
- Runtime: Python + FastAPI

## What is implemented

- `POST /analyze` endpoint
- URL fetch with redirect handling and timeout
- HTML metadata extraction:
  - title
  - meta description
  - canonical
  - Open Graph fields
  - language and charset when available
- Main body text extraction
- Heuristic page classification (`product`, `article`, `news_article`, `generic`)
- Topic extraction from title/description/headings/body text

## Quick start (local)

1. Create and activate virtual environment:

```bash
python3 -m pip install --user virtualenv
python3 -m virtualenv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -e ".[dev]"
```

3. Run API locally:

```bash
uvicorn brightedge_part1.main:app --host 127.0.0.1 --port 8000 --reload
```

4. Example request:

```bash
curl -X POST "http://127.0.0.1:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.cnn.com/2025/09/23/tech/google-study-90-percent-tech-jobs-ai"}'
```

5. Run local smoke test for assignment URLs:

```bash
python scripts/local_smoke_test.py
```

## Run tests

```bash
pytest
```

## Config (optional)

Environment variables:

- `REQUEST_TIMEOUT_SECONDS`
- `MAX_RESPONSE_BYTES`
- `USER_AGENT`
- `MAX_TOPICS`
- `MIN_TOKEN_LENGTH`
- `BODY_TEXT_LIMIT`

## Docker (AWS-ready runtime)

Build:

```bash
docker build -t brightedge-part1:latest .
```

Run:

```bash
docker run --rm -p 8080:8080 --env-file .env.example brightedge-part1:latest
```

Health checks:

```bash
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8080/ready
```

## Notes

- This version is local-first for development and testing.
- No external URL intelligence service is used; crawling and extraction run in this codebase.
