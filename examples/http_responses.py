"""Examples with real HTTP request/response objects.

Demonstrates ppobj with both httpx and requests libraries.
Requires network access.
"""

import httpx
import requests

from ppobj import pp

# --- httpx: JSON API ---
print("=== httpx: JSON response ===")
resp = httpx.get("https://httpbin.org/json")
pp(resp)

# --- httpx: POST request ---
print("\n=== httpx: POST with JSON body ===")
resp = httpx.post("https://httpbin.org/post", json={"message": "hello", "count": 42})
pp(resp)

# --- httpx: Error response ---
print("\n=== httpx: 404 error ===")
resp = httpx.get("https://httpbin.org/status/404")
pp(resp)

# --- httpx: Headers ---
print("\n=== httpx: Custom headers ===")
resp = httpx.get("https://httpbin.org/headers", headers={"X-Custom": "ppobj-test"})
pp(resp)

# --- requests: JSON API ---
print("\n=== requests: JSON response ===")
resp = requests.get("https://httpbin.org/json")
pp(resp)

# --- requests: Redirect chain ---
print("\n=== requests: Redirect chain ===")
resp = requests.get("https://httpbin.org/redirect/2")
pp(resp)

# --- requests: POST with form data ---
print("\n=== requests: POST form data ===")
resp = requests.post("https://httpbin.org/post", data={"key": "value"})
pp(resp)

# --- SSL error (exception serialization) ---
print("\n=== Exception: SSL error ===")
try:
    httpx.get("https://expired.badssl.com/")
except Exception as exc:
    pp(exc)

# --- Connection error ---
print("\n=== Exception: Connection refused ===")
try:
    httpx.get("http://localhost:1", timeout=2)
except Exception as exc:
    pp(exc)
