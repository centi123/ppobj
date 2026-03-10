"""Tests for BeautifulSoup4 objects serialized through the generic fallback.

ppobj has no special handler for BS4 — these tests verify that
BS4 objects serialize correctly through the generic __dict__/iterable path.
"""

from __future__ import annotations

import json

import pytest
from bs4 import BeautifulSoup

from ppobj import to_dict, to_json

SIMPLE_HTML = """
<html>
<head><title>Test Page</title></head>
<body>
    <h1>Hello World</h1>
    <p class="intro">This is a paragraph.</p>
    <a href="https://example.com" id="link1">Example</a>
</body>
</html>
"""

COMPLEX_HTML = """
<html>
<head><title>Complex Page</title><meta charset="utf-8"></head>
<body>
    <div id="container" class="main-content wrapper">
        <nav>
            <ul>
                <li><a href="/">Home</a></li>
                <li><a href="/about">About</a></li>
                <li><a href="/contact">Contact</a></li>
            </ul>
        </nav>
        <article>
            <h1>Article Title</h1>
            <p>First paragraph with <strong>bold</strong> and <em>italic</em>.</p>
            <img src="image.jpg" alt="An image">
        </article>
    </div>
</body>
</html>
"""

TABLE_HTML = """
<table id="data-table">
    <thead><tr><th>Name</th><th>Age</th></tr></thead>
    <tbody>
        <tr><td>Alice</td><td>30</td></tr>
        <tr><td>Bob</td><td>25</td></tr>
    </tbody>
</table>
"""


class TestBeautifulSoupSerialization:
    """Verify BS4 objects serialize without crashing and produce valid JSON."""

    def test_soup_produces_valid_json(self):
        soup = BeautifulSoup(SIMPLE_HTML, "html.parser")
        json_str = to_json(soup)
        parsed = json.loads(json_str)
        assert isinstance(parsed, dict)

    def test_soup_does_not_crash(self):
        soup = BeautifulSoup(COMPLEX_HTML, "html.parser")
        result = to_dict(soup)
        assert isinstance(result, dict)

    def test_tag_serializes(self):
        soup = BeautifulSoup("<h1>Hello</h1>", "html.parser")
        result = to_dict(soup.h1)
        assert isinstance(result, dict)
        json_str = to_json(soup.h1)
        json.loads(json_str)  # must be valid JSON

    def test_find_all_produces_list(self):
        soup = BeautifulSoup(SIMPLE_HTML, "html.parser")
        tags = soup.find_all("p")
        result = to_dict(tags)
        assert isinstance(result, list)

    def test_tag_attrs_accessible(self):
        soup = BeautifulSoup(
            '<a href="https://example.com" class="link" id="main">Click</a>',
            "html.parser",
        )
        to_dict(soup.a)
        json_str = to_json(soup.a)
        # attrs should appear somewhere in the output
        assert "example.com" in json_str

    def test_table_serializes(self):
        soup = BeautifulSoup(TABLE_HTML, "html.parser")
        table = soup.find("table")
        result = to_dict(table)
        assert isinstance(result, dict)

    def test_navigable_string(self):
        soup = BeautifulSoup("<p>Hello World</p>", "html.parser")
        text = soup.p.string
        result = to_dict(text)
        # NavigableString should serialize (either as string or dict)
        assert isinstance(result, (str, dict))


class TestBs4EdgeCases:
    def test_empty_html(self):
        soup = BeautifulSoup("", "html.parser")
        result = to_dict(soup)
        assert isinstance(result, dict)

    def test_malformed_html(self):
        soup = BeautifulSoup("<div><p>Unclosed", "html.parser")
        result = to_dict(soup)
        assert isinstance(result, dict)

    def test_html_with_script(self):
        html = "<html><body><script>var x = 1;</script><p>Text</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        result = to_dict(soup)
        assert isinstance(result, dict)

    def test_deeply_nested_html(self):
        depth = 30
        html = "<div>" * depth + "deep" + "</div>" * depth
        soup = BeautifulSoup(html, "html.parser")
        json_str = to_json(soup)
        assert isinstance(json_str, str)

    def test_many_siblings(self):
        items = "".join(f"<li>Item {i}</li>" for i in range(100))
        soup = BeautifulSoup(f"<ul>{items}</ul>", "html.parser")
        result = to_dict(soup)
        assert isinstance(result, dict)


class TestBs4WithRealPages:
    """Integration: fetch real pages and ensure BS4 parse results serialize."""

    @pytest.mark.network
    def test_parse_httpbin_html(self):
        import httpx

        resp = httpx.get("https://httpbin.org/html")
        soup = BeautifulSoup(resp.text, "html.parser")
        json_str = to_json(soup)
        parsed = json.loads(json_str)
        assert isinstance(parsed, dict)

    @pytest.mark.network
    def test_parse_example_com(self):
        import httpx

        resp = httpx.get("https://example.com", verify=False)
        soup = BeautifulSoup(resp.text, "html.parser")
        result = to_dict(soup)
        assert isinstance(result, dict)

    @pytest.mark.network
    def test_find_all_links_from_real_page(self):
        import httpx

        resp = httpx.get("https://example.com", verify=False)
        soup = BeautifulSoup(resp.text, "html.parser")
        links = soup.find_all("a")
        result = to_dict(links)
        assert isinstance(result, list)
        for item in result:
            assert isinstance(item, dict)
