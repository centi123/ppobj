"""Constants, defaults, and template strings used throughout ppobj."""

from __future__ import annotations

# --- Attribute visibility levels ---
ATTR_VISIBILITY_PUBLIC: str = "public"
ATTR_VISIBILITY_PROTECTED: str = "protected"
ATTR_VISIBILITY_ALL: str = "all"
VALID_ATTR_VISIBILITIES: frozenset[str] = frozenset({
    ATTR_VISIBILITY_PUBLIC,
    ATTR_VISIBILITY_PROTECTED,
    ATTR_VISIBILITY_ALL,
})

# --- Serialization defaults ---
DEFAULT_INDENT: int = 2
DEFAULT_WIDTH: int = 80
DEFAULT_MAX_DEPTH: int = 20
DEFAULT_MAX_ITEMS: int = 1000
DEFAULT_MAX_STRING_LENGTH: int = 10_000
DEFAULT_GENERATOR_MAX_ITEMS: int = 100
DEFAULT_BYTES_PREVIEW_LENGTH: int = 64
DEFAULT_REPR_MAX_LENGTH: int = 100

# --- Warning / placeholder templates ---
CIRCULAR_REF_TEMPLATE: str = "<circular reference: {type_name}>"
MAX_DEPTH_TEMPLATE: str = "<max depth ({depth}) exceeded: {type_name}>"
UNSERIALIZABLE_TEMPLATE: str = "<unserializable: {type_name}{details}>"
TRUNCATED_ITEMS_TEMPLATE: str = "<... {remaining} more items (total: {total})>"
TRUNCATED_STRING_TEMPLATE: str = "<string: {length} chars, truncated>"
TRUNCATED_GENERATOR_TEMPLATE: str = "<... generator truncated after {count} items>"
BYTES_PLACEHOLDER_TEMPLATE: str = "<bytes: {length} bytes>"
NOT_CONSUMED_PLACEHOLDER: str = "<not yet consumed>"
STREAM_NOT_CONSUMED_PLACEHOLDER: str = "<stream not consumed>"

# --- Type key patterns for optional-dep handlers ---
REQUESTS_RESPONSE_KEY: str = "requests.models.Response"
HTTPX_RESPONSE_KEY: str = "httpx.Response"

PYDANTIC_BASE_MODEL_MODULE_PREFIX: str = "pydantic"

# --- Special dict keys ---
TYPE_KEY: str = "__type__"
