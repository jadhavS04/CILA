"""Safe, bounded reachability checks for cited HTTP(S) URLs.

A successful check proves only that a public URL responded at check time. It
does not prove that the page is authoritative or that it supports a claim.
DNS answers are pinned to the validated address for the actual TCP connection,
preventing a second resolver lookup from rebinding the request to a private IP.
"""
from __future__ import annotations

import asyncio
import ipaddress
import socket
from dataclasses import dataclass
from urllib.parse import urlsplit

import httpcore
import httpx


@dataclass(frozen=True)
class SourceVerification:
    status: str
    http_status: int | None = None
    content_type: str | None = None
    detail: str = ""
    checked_url: str = ""


class UnsafeSourceURL(ValueError):
    """Raised when a URL is not safe to request from the CILA service."""


class _PinnedNetworkBackend:
    """Route a validated hostname to one already-checked public IP address.

    httpcore still receives the original URL hostname, so HTTP Host and TLS
    certificate/SNI validation use the hostname supplied by the source URL.
    Only the TCP destination is pinned to the validated address.
    """

    def __init__(self, hostname: str, address: str) -> None:
        self._hostname = hostname.rstrip(".").lower()
        self._address = address
        self._backend = httpcore.AnyIOBackend()

    async def connect_tcp(
        self,
        host: str,
        port: int,
        timeout: float | None = None,
        local_address: str | None = None,
        socket_options: object = None,
    ) -> httpcore.AsyncNetworkStream:
        if host.rstrip(".").lower() != self._hostname:
            raise OSError("Unexpected host requested by the pinned source transport.")
        return await self._backend.connect_tcp(
            host=self._address,
            port=port,
            timeout=timeout,
            local_address=local_address,
            socket_options=socket_options,
        )

    async def connect_unix_socket(
        self,
        path: str,
        timeout: float | None = None,
        socket_options: object = None,
    ) -> httpcore.AsyncNetworkStream:
        raise OSError("Unix sockets are not permitted for source verification.")

    async def sleep(self, seconds: float) -> None:
        await self._backend.sleep(seconds)


def _resolve_public_host(host: str, port: int) -> str:
    lowered = host.rstrip(".").lower()
    if lowered in {"localhost", "localhost.localdomain"} or lowered.endswith(
        (".localhost", ".local", ".internal", ".test")
    ):
        raise UnsafeSourceURL("Local and internal hostnames are not allowed.")

    try:
        literal = ipaddress.ip_address(lowered)
    except ValueError:
        literal = None
    if literal is not None:
        if not literal.is_global:
            raise UnsafeSourceURL("Private, loopback, and reserved IP addresses are blocked.")
        return str(literal)

    try:
        addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise OSError("The source hostname could not be resolved.") from exc
    if not addresses:
        raise OSError("The source hostname did not resolve to an address.")

    resolved_addresses = [
        ipaddress.ip_address(address[4][0].split("%", 1)[0]) for address in addresses
    ]
    if any(not address.is_global for address in resolved_addresses):
        raise UnsafeSourceURL("The hostname resolves to a non-public IP address.")
    return str(resolved_addresses[0])


def validate_source_url(url: str) -> tuple[str, int]:
    """Validate URL syntax and reject unsupported ports before any request."""
    if len(url) > 2048:
        raise UnsafeSourceURL("Source URL is too long.")
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"}:
        raise UnsafeSourceURL("Only HTTP and HTTPS source URLs are supported.")
    if not parsed.hostname or parsed.username or parsed.password:
        raise UnsafeSourceURL("Source URL must have a hostname and no embedded credentials.")
    try:
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
    except ValueError as exc:
        raise UnsafeSourceURL("Source URL contains an invalid port.") from exc
    if (parsed.scheme, port) not in {("http", 80), ("https", 443)}:
        raise UnsafeSourceURL("Only standard HTTP and HTTPS ports are allowed.")
    return parsed.hostname, port


async def verify_source_url(url: str, *, timeout_seconds: float = 8.0) -> SourceVerification:
    """Check public URL reachability without following redirects or downloading bodies."""
    try:
        host, port = validate_source_url(url)
        address = await asyncio.wait_for(
            asyncio.to_thread(_resolve_public_host, host, port),
            timeout=min(timeout_seconds, 3.0),
        )
    except UnsafeSourceURL as exc:
        return SourceVerification(status="unsafe_target", detail=str(exc), checked_url=url)
    except TimeoutError:
        return SourceVerification(
            status="dns_timeout",
            detail="DNS lookup exceeded its time limit.",
            checked_url=url,
        )
    except OSError as exc:
        return SourceVerification(status="dns_error", detail=str(exc), checked_url=url)

    transport = httpx.AsyncHTTPTransport(trust_env=False)
    # HTTPX currently exposes no public network-backend injection parameter.
    # Pin the backend on its httpcore pool; the supported httpcore major is
    # explicitly constrained in project dependencies and covered by tests.
    transport._pool._network_backend = _PinnedNetworkBackend(host, address)
    try:
        async with httpx.AsyncClient(
            timeout=timeout_seconds,
            follow_redirects=False,
            trust_env=False,
            transport=transport,
            headers={"User-Agent": "CILA-source-verifier/0.2"},
        ) as client:
            response = await client.head(url)
            if response.status_code in {405, 501}:
                async with client.stream("GET", url, headers={"Range": "bytes=0-0"}) as ranged:
                    status_code = ranged.status_code
                    content_type = ranged.headers.get("content-type")
            else:
                status_code = response.status_code
                content_type = response.headers.get("content-type")
    except httpx.TimeoutException:
        return SourceVerification(
            status="timeout",
            detail="The source did not respond before the timeout.",
            checked_url=url,
        )
    except httpx.HTTPError as exc:
        return SourceVerification(
            status="request_error", detail=type(exc).__name__, checked_url=url
        )

    if 200 <= status_code < 300:
        return SourceVerification(
            status="reachable",
            http_status=status_code,
            content_type=content_type,
            detail="Public URL responded. Claim support and source authority remain unverified.",
            checked_url=url,
        )
    if 300 <= status_code < 400:
        return SourceVerification(
            status="redirect",
            http_status=status_code,
            content_type=content_type,
            detail="Redirect detected and not followed; review the destination separately.",
            checked_url=url,
        )
    return SourceVerification(
        status="http_error",
        http_status=status_code,
        content_type=content_type,
        detail="Source returned a non-success HTTP status.",
        checked_url=url,
    )
