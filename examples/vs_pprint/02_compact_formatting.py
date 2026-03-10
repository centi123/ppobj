"""Formatting: pprint uses Python repr syntax, ppobj uses valid JSON.

Both support width-aware compact output. The key difference is the output format:
pprint produces Python repr (single quotes, True/False/None) while ppobj produces
valid JSON (double quotes, true/false/null).
"""

import pprint

from ppobj import pp, to_json

# --- Small structures: pprint vs ppobj compact mode ---
print("=" * 60)
print("1. Small dict — pprint collapses, ppobj compact matches it")
print("=" * 60)

small = {"name": "Alice", "age": 30, "active": True}

print("\n--- pprint ---")
pprint.pprint(small)

print("\n--- ppobj (default, expanded) ---")
pp(small)

print("\n--- ppobj (compact=True) ---")
pp(small, compact=True)


# --- Python repr vs JSON ---
print("\n" + "=" * 60)
print("2. Output format: single quotes vs double quotes")
print("=" * 60)

data = {"key": "value", "items": ["one", "two", "three"]}

print("\n--- pprint (Python repr — single quotes, not valid JSON) ---")
pprint.pprint(data)

print("\n--- ppobj (valid JSON — double quotes, null/true/false) ---")
pp(data, compact=True)


# --- Mixed types showing format differences ---
print("\n" + "=" * 60)
print("3. Booleans and None: Python vs JSON syntax")
print("=" * 60)

flags = {"debug": True, "verbose": False, "callback": None}

print("\n--- pprint (True, False, None) ---")
pprint.pprint(flags)

print("\n--- ppobj (true, false, null) ---")
pp(flags, compact=True)


# --- Width control ---
print("\n" + "=" * 60)
print("4. Width control: ppobj collapses what fits, expands what doesn't")
print("=" * 60)

data = {
    "id": 1,
    "user": {"name": "Bob", "age": 25},
    "tags": ["python", "dev"],
    "metadata": {
        "created": "2026-01-15",
        "source": "api",
        "version": 2,
        "flags": {"reviewed": True, "published": False},
    },
}

print("\n--- pprint (width=60) ---")
pprint.pprint(data, width=60)

print("\n--- ppobj (width=60) — leaf dicts/lists collapse, outer structure expands ---")
pp(data, width=60)


# --- Sorted keys ---
print("\n" + "=" * 60)
print("5. Sorted keys")
print("=" * 60)

unsorted = {"zebra": 1, "apple": 2, "mango": 3}

print("\n--- pprint (sorts by default) ---")
pprint.pprint(unsorted)

print("\n--- ppobj (preserves insertion order by default) ---")
pp(unsorted, compact=True)

print("\n--- ppobj (sort_keys=True) ---")
pp(unsorted, compact=True, sort_keys=True)
