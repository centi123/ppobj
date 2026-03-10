# ppobj

**Pretty-print any Python object as clean, formatted JSON — even HTTP responses, dataclasses, and objects that normally crash serializers.**

```bash
pip install ppobj
```

## Why ppobj?

Python's built-in `pprint` doesn't handle modern objects well. HTTP responses, dataclasses, Pydantic models, and custom classes all produce unreadable output. `ppobj` serializes *everything* into clean JSON — and never crashes, even on the messiest objects.

- **Zero dependencies** — pure stdlib at runtime
- **Never crashes** — unserializable fields become descriptive placeholders, not exceptions
- **Two lines of code** — `from ppobj import pp` then `pp(anything)`

## Quick Start

```python
from ppobj import pp

pp({"name": "Alice", "age": 30, "hobbies": ["reading", "coding"]})
```

```json
{
  "name": "Alice",
  "age": 30,
  "hobbies": [
    "reading",
    "coding"
  ]
}
```

## HTTP Responses in Seconds

Debugging API calls? Just `pp()` the response — headers, parsed JSON body, status, timing, all laid out:

```python
import httpx
from ppobj import pp

response = httpx.get("https://httpbin.org/json")
pp(response)
```

```json
{
  "__type__": "httpx.Response",
  "status_code": 200,
  "url": "https://httpbin.org/json",
  "reason_phrase": "OK",
  "http_version": "HTTP/1.1",
  "is_redirect": false,
  "headers": {
    "date": "Tue, 10 Mar 2026 09:32:30 GMT",
    "content-type": "application/json",
    "content-length": "429",
    "server": "gunicorn/19.9.0",
    "access-control-allow-origin": "*",
    "access-control-allow-credentials": "true"
  },
  "body": {
    "slideshow": {
      "author": "Yours Truly",
      "date": "date of publication",
      "slides": [
        {
          "title": "Wake up to WonderWidgets!",
          "type": "all"
        },
        {
          "items": [
            "Why <em>WonderWidgets</em> are great",
            "Who <em>buys</em> WonderWidgets"
          ],
          "title": "Overview",
          "type": "all"
        }
      ],
      "title": "Sample Slide Show"
    }
  },
  "elapsed": "0:00:00.900709"
}
```

Works with both `httpx` and `requests` — no extra imports needed.

## API

```python
from ppobj import pp, to_json, to_dict

# Print to stdout
pp(obj)
pp(obj, indent=4, sort_keys=True)

# Get as JSON string
json_str = to_json(obj)

# Get as dict/list/primitive for further processing
data = to_dict(obj)
```

### PrettyPrinter class

For reusable, configured output:

```python
from ppobj import PrettyPrinter

printer = PrettyPrinter(
    indent=4,
    max_depth=10,
    max_items=500,
    max_string_length=5000,
    sort_keys=True,
)
printer.pp(my_object)
```

### Custom handlers

Extend ppobj with your own type serializers:

```python
from ppobj import BaseHandler, PrettyPrinter

class MyTypeHandler(BaseHandler):
    def can_handle(self, obj):
        return isinstance(obj, MySpecialType)

    def serialize(self, obj, *, recurse, context):
        return {"custom_field": recurse(obj.data)}

printer = PrettyPrinter()
printer.registry.register(MyTypeHandler())
```

## Supported Types

| Category | Types |
|---|---|
| Primitives | `str`, `int`, `float`, `bool`, `None` |
| Containers | `dict`, `list`, `tuple`, `set`, `frozenset` |
| Collections | `OrderedDict`, `defaultdict`, `Counter`, `deque`, `namedtuple` |
| Date/Time | `datetime`, `date`, `time`, `timedelta` |
| Enums | `Enum`, `IntEnum`, `StrEnum`, `Flag` |
| Dataclasses | `@dataclass` (including frozen and slotted) |
| Exceptions | All `Exception` subclasses with chaining info |
| HTTP | `httpx.Response`, `requests.Response` |
| Pydantic | `BaseModel` v1 and v2 |
| Stdlib | `Path`, `UUID`, `Decimal`, `re.Pattern`, `bytes`, `complex`, `range` |
| Iterators | Generators, `map`, `filter`, `zip`, custom iterators |
| Custom | Any object with `__dict__` or `__slots__` |

No library imports required — ppobj detects types by structure, not by importing the library.

## Graceful Error Handling

ppobj never raises on bad data. When a field can't be serialized, you get a clear placeholder:

```json
{
  "normal_field": "works fine",
  "problematic_field": "<unserializable: SomeType, len=3, repr=<SomeType object>>"
}
```

Other safety placeholders:

| Placeholder | Meaning |
|---|---|
| `<circular reference: ClassName>` | Circular reference detected |
| `<max depth (20) exceeded: ClassName>` | Nesting too deep |
| `<not yet consumed>` | HTTP response body not read yet |
| `<stream not consumed>` | Streaming response not consumed |

## Requirements

- Python 3.10+
- Zero runtime dependencies

## License

MIT
