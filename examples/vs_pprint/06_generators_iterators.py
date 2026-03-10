"""Generators and iterators: pprint shows <generator object>, ppobj shows values."""

import pprint

from ppobj import pp

# --- Simple generator ---
print("=" * 60)
print("1. Generator expression")
print("=" * 60)

print("\n--- pprint ---")
pprint.pprint(x ** 2 for x in range(10))

print("\n--- ppobj (consumes and shows actual values) ---")
pp(x ** 2 for x in range(10))


# --- map / filter / zip ---
print("\n" + "=" * 60)
print("2. map, filter, zip")
print("=" * 60)

names = ["Alice", "Bob", "Charlie"]
scores = [95, 82, 78]

print("\n--- pprint ---")
print("map:")
pprint.pprint(map(str.upper, names))
print("filter:")
pprint.pprint(filter(lambda x: x > 80, scores))
print("zip:")
pprint.pprint(zip(names, scores))

print("\n--- ppobj ---")
print("map:")
pp(map(str.upper, names))
print("filter:")
pp(filter(lambda x: x > 80, scores))
print("zip:")
pp(zip(names, scores))


# --- Generator function ---
print("\n" + "=" * 60)
print("3. Generator function")
print("=" * 60)


def fibonacci(n):
    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b


print("\n--- pprint ---")
pprint.pprint(fibonacci(15))

print("\n--- ppobj ---")
pp(fibonacci(15))


# --- Infinite generator (ppobj truncates safely) ---
print("\n" + "=" * 60)
print("4. Infinite generator (ppobj truncates, pprint shows nothing)")
print("=" * 60)


def count_forever(start=0):
    n = start
    while True:
        yield n
        n += 1


print("\n--- pprint ---")
pprint.pprint(count_forever())

print("\n--- ppobj (stops at max_generator_items, shows truncation message) ---")
from ppobj import PrettyPrinter
p = PrettyPrinter(max_generator_items=15)
p.pp(count_forever())
