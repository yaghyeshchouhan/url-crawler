"""FastAPI entrypoint for local and cloud runtime."""

import logging
from typing import Dict, Union

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from brightedge_part1.config import load_app_config
from brightedge_part1.exceptions import (
    FetchError,
    InvalidUrlTargetError,
    ResponseTooLargeError,
    UnsupportedContentTypeError,
    UrlAnalysisError,
)
from brightedge_part1.models import AnalyzeRequest, AnalyzeResponse, ErrorResponse
from brightedge_part1.service import analyze_url

app = FastAPI(title="BrightEdge Part 1 URL Analyzer", version="0.1.0")
LOGGER = logging.getLogger(__name__)


def _configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s level=%(levelname)s module=%(name)s message=%(message)s",
    )


@app.on_event("startup")
def startup_event() -> None:
    _configure_logging()
    config = load_app_config()
    LOGGER.info(
        "service_started timeout=%s max_bytes=%s max_topics=%s body_limit=%s",
        config.request_timeout_seconds,
        config.max_response_bytes,
        config.max_topics,
        config.body_text_limit,
    )


@app.exception_handler(RequestValidationError)
async def request_validation_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(status_code=422, content={"error": str(exc)})


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready() -> Dict[str, str]:
    return {"status": "ready"}


@app.post(
    "/analyze",
    response_model=AnalyzeResponse,
    responses={
        400: {"model": ErrorResponse},
        415: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def analyze(request: AnalyzeRequest) -> Union[AnalyzeResponse, JSONResponse]:
    config = load_app_config()
    try:
        LOGGER.info("analyze_started url=%s", request.url)
        return analyze_url(url=str(request.url), config=config)
    except UnsupportedContentTypeError as error:
        LOGGER.error("analyze_failed status=415 error=%s", error)
        return JSONResponse(status_code=415, content={"error": str(error)})
    except (FetchError, ResponseTooLargeError, InvalidUrlTargetError, ValueError) as error:
        LOGGER.error("analyze_failed status=400 error=%s", error)
        return JSONResponse(status_code=400, content={"error": str(error)})
    except UrlAnalysisError as error:
        LOGGER.error("analyze_failed status=422 error=%s", error)
        return JSONResponse(status_code=422, content={"error": str(error)})
    except Exception as error:
        LOGGER.exception("analyze_failed status=500 unexpected_error=%s", error)
        return JSONResponse(status_code=500, content={"error": f"Unexpected error: {error}"})
