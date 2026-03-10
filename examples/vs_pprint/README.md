# ppobj vs pprint — Side-by-Side Comparisons

These examples run the same objects through Python's built-in `pprint` and through `ppobj`, printing both outputs so you can see the difference.

## Running

```bash
# Run all comparisons
uv run python examples/vs_pprint/01_custom_objects.py
uv run python examples/vs_pprint/02_compact_formatting.py
uv run python examples/vs_pprint/03_dataclasses_enums.py
uv run python examples/vs_pprint/04_safety_and_edge_cases.py
uv run python examples/vs_pprint/05_http_responses.py        # requires network
uv run python examples/vs_pprint/06_generators_iterators.py
```

## What to Look For

| Example | What pprint does | What ppobj does differently |
|---|---|---|
| `01_custom_objects.py` | Shows `<ClassName object at 0x...>` for classes without `__repr__` | Extracts `__dict__`/`__slots__` attributes as structured JSON |
| `02_compact_formatting.py` | Python repr syntax (single quotes, `True`/`False`/`None`) | Valid JSON with width-aware compact mode |
| `03_dataclasses_enums.py` | Handles dataclasses well (since 3.10), uses Python repr syntax | Outputs structured JSON, ISO 8601 dates, enum name+value dicts |
| `04_safety_and_edge_cases.py` | Crashes on broken `__repr__`, no collection/string truncation | Never crashes, configurable truncation limits |
| `05_http_responses.py` | Shows `<Response [200]>` one-liner | Parses status, headers, body into structured JSON |
| `06_generators_iterators.py` | Shows `<generator object at 0x...>` | Consumes and shows actual values with configurable limits |
