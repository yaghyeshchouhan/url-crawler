"""Domain exceptions for URL analysis."""


class UrlAnalysisError(Exception):
    """Base exception for URL analysis failures."""


class FetchError(UrlAnalysisError):
    """Raised when HTTP fetch fails."""


class UnsupportedContentTypeError(UrlAnalysisError):
    """Raised when URL content type is not HTML."""


class ResponseTooLargeError(UrlAnalysisError):
    """Raised when fetched payload exceeds allowed size."""


class InvalidUrlTargetError(UrlAnalysisError):
    """Raised when URL target is unsafe or not reachable."""
