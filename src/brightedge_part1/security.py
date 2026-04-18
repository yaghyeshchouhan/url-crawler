"""URL safety checks for outbound crawling."""

import ipaddress
import socket
from typing import List
from urllib.parse import urlparse

from brightedge_part1.exceptions import InvalidUrlTargetError


def _is_public_ip(ip_text: str) -> bool:
    ip_value = ipaddress.ip_address(ip_text)
    if ip_value.is_private:
        return False
    if ip_value.is_loopback:
        return False
    if ip_value.is_link_local:
        return False
    if ip_value.is_multicast:
        return False
    if ip_value.is_reserved:
        return False
    if ip_value.is_unspecified:
        return False
    return True


def _extract_resolved_ips(hostname: str) -> List[str]:
    try:
        addr_info = socket.getaddrinfo(hostname, None)
    except socket.gaierror as error:
        raise InvalidUrlTargetError(f"Could not resolve hostname '{hostname}'.") from error

    ip_list: List[str] = []
    for item in addr_info:
        sockaddr = item[4]
        if len(sockaddr) < 1:
            continue
        ip_addr = str(sockaddr[0])
        ip_list.append(ip_addr)
    if len(ip_list) == 0:
        raise InvalidUrlTargetError(f"No IP addresses resolved for hostname '{hostname}'.")
    return ip_list


def validate_public_http_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise InvalidUrlTargetError("Only http and https URLs are allowed.")

    hostname = parsed.hostname
    if hostname is None or hostname.strip() == "":
        raise InvalidUrlTargetError("URL must include a valid hostname.")

    resolved_ips = _extract_resolved_ips(hostname=hostname)
    for ip_text in resolved_ips:
        if not _is_public_ip(ip_text=ip_text):
            raise InvalidUrlTargetError(
                f"URL hostname '{hostname}' resolves to a non-public IP '{ip_text}'."
            )
