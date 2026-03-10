"""HTTP responses: pprint shows a useless repr, ppobj parses everything.

This example makes real network calls. Run with:
    uv run python examples/vs_pprint/05_http_responses.py
"""

import pprint

import httpx

from ppobj import pp

# --- JSON API ---
print("=" * 60)
print("1. JSON API response")
print("=" * 60)

response = httpx.get("https://httpbin.org/json")

print("\n--- pprint ---")
pprint.pprint(response)

print("\n--- ppobj (status, headers, parsed body — all structured) ---")
pp(response)


# --- Error response ---
print("\n" + "=" * 60)
print("2. 404 error response")
print("=" * 60)

response = httpx.get("https://httpbin.org/status/404")

print("\n--- pprint ---")
pprint.pprint(response)

print("\n--- ppobj ---")
pp(response)


# --- Response with custom headers ---
print("\n" + "=" * 60)
print("3. Response headers")
print("=" * 60)

response = httpx.get("https://httpbin.org/response-headers?X-Custom=hello&X-Foo=bar")

print("\n--- pprint ---")
pprint.pprint(response)

print("\n--- ppobj (headers visible as JSON) ---")
pp(response)
