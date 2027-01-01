import asyncio
import socket

import pytest

from cila.source_verification import (
    UnsafeSourceURL,
    _PinnedNetworkBackend,
    _resolve_public_host,
    validate_source_url,
    verify_source_url,
)


def test_loopback_source_url_is_blocked_before_http_request():
    verified = asyncio.run(verify_source_url("http://127.0.0.1"))
    assert verified.status == "unsafe_target"


def test_localhost_and_internal_names_are_blocked():
    localhost = asyncio.run(verify_source_url("http://localhost"))
    internal = asyncio.run(verify_source_url("http://db.internal"))
    assert localhost.status == "unsafe_target"
    assert internal.status == "unsafe_target"


def test_only_standard_http_ports_are_allowed():
    with pytest.raises(ValueError):
        validate_source_url("https://example.com:8443")


def test_embedded_credentials_are_rejected():
    with pytest.raises(ValueError):
        validate_source_url("https://user:pass@example.com")


def test_dns_resolution_returns_the_address_that_will_be_pinned(monkeypatch):
    records = [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443)),
    ]
    monkeypatch.setattr(socket, "getaddrinfo", lambda *args, **kwargs: records)
    assert _resolve_public_host("example.com", 443) == "93.184.216.34"


def test_dns_resolution_rejects_mixed_public_and_private_answers(monkeypatch):
    records = [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443)),
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443)),
    ]
    monkeypatch.setattr(socket, "getaddrinfo", lambda *args, **kwargs: records)
    with pytest.raises(UnsafeSourceURL):
        _resolve_public_host("example.com", 443)


def test_pinned_backend_connects_to_validated_ip(monkeypatch):
    class FakeBackend:
        async def connect_tcp(self, **kwargs):
            self.kwargs = kwargs
            return "connected"

    backend = _PinnedNetworkBackend("example.com", "93.184.216.34")
    fake = FakeBackend()
    backend._backend = fake
    result = asyncio.run(backend.connect_tcp("example.com", 443))
    assert result == "connected"
    assert fake.kwargs["host"] == "93.184.216.34"
    assert fake.kwargs["port"] == 443


def test_pinned_backend_rejects_unexpected_host():
    backend = _PinnedNetworkBackend("example.com", "93.184.216.34")
    with pytest.raises(OSError):
        asyncio.run(backend.connect_tcp("attacker.example", 443))
