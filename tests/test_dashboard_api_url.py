import pytest

from dashboard.api_client import resolve_api_base_url


def test_defaults_to_local_development_api():
    assert resolve_api_base_url(None) == "http://127.0.0.1:8000"


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://[::1]:8000",
        "https://api.example.com",
        "https://api.example.com/cila",
    ],
)
def test_accepts_loopback_http_and_remote_https(url):
    assert resolve_api_base_url(url) == url.rstrip("/")


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com",
        "http://192.168.1.20:8000",
        "ftp://example.com",
        "https://user:secret@example.com",
        "https://example.com?next=internal",
        "https://example.com/#fragment",
        "https://",
        "https://example.com\\\\@127.0.0.1",
    ],
)
def test_rejects_unsafe_or_malformed_api_urls(url):
    with pytest.raises(ValueError):
        resolve_api_base_url(url)
