import asyncio

import pytest

from cila.source_verification import validate_source_url, verify_source_url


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
