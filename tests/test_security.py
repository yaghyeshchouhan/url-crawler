"""Unit tests for URL safety validation."""

import socket
from typing import List, Tuple

import pytest

from brightedge_part1.exceptions import InvalidUrlTargetError
from brightedge_part1.security import validate_public_http_url


def test_rejects_non_http_scheme() -> None:
    with pytest.raises(InvalidUrlTargetError):
        validate_public_http_url(url="ftp://example.com/file.txt")


def test_rejects_localhost_target() -> None:
    with pytest.raises(InvalidUrlTargetError):
        validate_public_http_url(url="http://localhost:8000")


def test_accepts_public_resolved_host(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_getaddrinfo(_hostname: str, _port: object) -> List[Tuple]:
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 0)),
        ]

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)
    validate_public_http_url(url="https://example.com")


def test_rejects_private_resolved_host(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_getaddrinfo(_hostname: str, _port: object) -> List[Tuple]:
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.15", 0)),
        ]

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)
    with pytest.raises(InvalidUrlTargetError):
        validate_public_http_url(url="https://internal.example")
