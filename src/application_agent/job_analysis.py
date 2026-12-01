"""Fetch the text of a job posting from a web page."""

from html.parser import HTMLParser
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class PageTextParser(HTMLParser):
    """Collect visible text while skipping scripts and styles."""
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden_depth = 0

    # Override method to handle data
    def handle_data(self, data):
        if not self.hidden_depth and data.strip():
            self.parts.append(" ".join(data.split()))

    # Override method to handle end tags
    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript"} and self.hidden_depth:
            self.hidden_depth -= 1

    # Override methods to handle HTML tags and data
    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript"}:
            self.hidden_depth += 1


def read_job_description_from_url(url: str) -> str:
    """Fetch an HTTP(S) page and extract its text."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Enter a complete HTTP or HTTPS URL.")

    # Use a User-Agent header to avoid being blocked by some websites
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=15) as response:
        if response.headers.get_content_type() != "text/html":
            raise ValueError("The URL did not return an HTML page.")
        encoding = response.headers.get_content_charset() or "utf-8"
        html = response.read().decode(encoding, errors="replace")

    # Parse the HTML and extract visible text
    parser = PageTextParser()
    parser.feed(html)
    text = "\n".join(parser.parts)
    if not text:
        raise ValueError("No page text was found.")
    return text
