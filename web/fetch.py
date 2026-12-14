import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import httpx
import trafilatura

headers = {"User-Agent": "VergilAssistant/1.0 (https://github.com/Wiisum15/Vergil)"}

MAX_REDIRECTS = 5


def _check_url(url: str) -> None:
    """
    Raise ValueError if a URL isn't http(s) or points to a private/local address.

    Must be called before every request, including each redirect, so that a web page
    can't steer Vergil to devices on the home network.
    """
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")
    if not parsed.hostname:
        raise ValueError("Invalid URL: no hostname found.")

    for info in socket.getaddrinfo(parsed.hostname, None):
        address = info[4][0]
        if not ipaddress.ip_address(address).is_global:
            raise ValueError("Access to private IP addresses is not allowed for security reasons.")


def fetch(url: str, max_chars: int = 16000) -> dict:
    """
    Fetch a webpage and extract its readable text.

    Args:
        url (str): The URL of the webpage to fetch.
        max_chars (int): The maximum number of characters of text to return.

    Returns:
        dict: The page's 'url' (after any redirects), 'title', 'date', and 'text' (markdown).
            'title' and 'date' are None if the page doesn't provide them.

    Raises:
        ValueError: If the URL isn't allowed, redirects too often, isn't HTML, or has no readable text.
        httpx.HTTPError: If the request fails or returns an error status.
        OSError: If the hostname can't be found.
    """
    # Follow redirects by hand so every address is checked before it is requested.
    for _ in range(MAX_REDIRECTS + 1):
        _check_url(url)
        response = httpx.get(url, headers=headers, timeout=10)
        if not response.is_redirect:
            break
        url = urljoin(url, response.headers["location"])
    else:
        raise ValueError("Too many redirects.")

    response.raise_for_status()  # Raise an error for bad responses (4xx or 5xx)

    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type.lower():
        raise ValueError(f"Not an HTML page (content type: {content_type or 'unknown'}).")

    text = trafilatura.extract(response.text, url=url, output_format="markdown")
    if not text:
        raise ValueError("Failed to extract text from the webpage. The content may be empty or not suitable for extraction.")
    metadata = trafilatura.extract_metadata(response.text, default_url=url)

    return {"url": url, "title": metadata.title, "date": metadata.date, "text": text[:max_chars]}
