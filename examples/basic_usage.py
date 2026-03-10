"""Basic usage examples for ppobj."""

from ppobj import pp, to_dict, to_json

# --- Primitives ---
print("=== Primitives ===")
pp(42)
pp("hello world")
pp(None)
pp(True)

# --- Dicts and Lists ---
print("\n=== Dict ===")
pp({
    "name": "Alice",
    "age": 30,
    "hobbies": ["reading", "coding", "hiking"],
    "address": {
        "street": "123 Main St",
        "city": "Springfield",
    },
})

# --- Get as string instead of printing ---
print("\n=== to_json ===")
json_str = to_json({"key": "value"}, indent=4)
print(f"Got a string of length {len(json_str)}")
print(json_str)

# --- Get as dict for further processing ---
print("\n=== to_dict ===")
data = to_dict({"nested": [1, 2, 3]})
print(f"Type: {type(data)}, Value: {data}")

# --- Custom indent and sorted keys ---
print("\n=== Custom options ===")
pp({"zebra": 1, "apple": 2, "mango": 3}, indent=4, sort_keys=True)
