"""Safe configuration for the Streamlit dashboard's CILA API endpoint."""

from ipaddress import ip_address
from urllib.parse import urlsplit


def resolve_api_base_url(configured_url: str | None) -> str:
    """Resolve a trusted operator-configured API URL.

    Arbitrary browser/user-provided URLs are deliberately not accepted. Plain
    HTTP is restricted to loopback for local development; remote endpoints
    must use HTTPS.
    """
    raw = (configured_url or "http://127.0.0.1:8000").strip()
    if not raw or any(char.isspace() for char in raw) or "\\" in raw:
        raise ValueError("CILA_API_URL must be a valid absolute URL without whitespace")

    parsed = urlsplit(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("CILA_API_URL must use http:// or https:// and include a host")
    if parsed.username or parsed.password:
        raise ValueError("CILA_API_URL must not contain embedded credentials")
    if parsed.query or parsed.fragment or "?" in raw or "#" in raw:
        raise ValueError("CILA_API_URL must not contain a query string or fragment")

    if parsed.scheme == "http":
        host = parsed.hostname.casefold()
        try:
            is_loopback = ip_address(host).is_loopback
        except ValueError:
            is_loopback = host == "localhost"
        if not is_loopback:
            raise ValueError("Non-local CILA_API_URL endpoints must use HTTPS")

    return raw.rstrip("/")
