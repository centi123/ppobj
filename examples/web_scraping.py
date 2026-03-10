"""Examples with BeautifulSoup4 parsed HTML.

Shows that ppobj handles BS4 objects through generic serialization
(no special handler needed).
Requires network access.
"""

import httpx
from bs4 import BeautifulSoup

from ppobj import PrettyPrinter, pp

# Use a printer with limited depth to avoid massive output from BS4 internals
printer = PrettyPrinter(max_depth=5, max_items=20)

# --- Parse a simple page ---
print("=== Example.com parsed ===")
resp = httpx.get("https://example.com")
soup = BeautifulSoup(resp.text, "html.parser")
printer.pp(soup)

# --- Find specific tags ---
print("\n=== All links from example.com ===")
links = soup.find_all("a")
pp(links)

# --- Parse httpbin HTML ---
print("\n=== httpbin.org/html parsed ===")
resp = httpx.get("https://httpbin.org/html")
soup = BeautifulSoup(resp.text, "html.parser")
printer.pp(soup)

# --- Combine HTTP response + BS4 parsing ---
print("\n=== Full workflow: fetch + parse + inspect ===")
resp = httpx.get("https://httpbin.org/html")
print("--- HTTP Response ---")
pp(resp)
print("--- Parsed HTML (tag) ---")
soup = BeautifulSoup(resp.text, "html.parser")
body = soup.find("body")
if body:
    printer.pp(body)
