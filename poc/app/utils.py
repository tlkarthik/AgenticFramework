"""
Shared utilities for the LG Product Search POC.
"""

import re
import uuid

# Stable namespace for SKU -> Qdrant point ID derivation (Fix #5)
_SKU_NAMESPACE = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")


def fix_unicode_escapes(text: str) -> str:
    """
    The LG CSV has malformed unicode escapes: u00ae instead of \\u00ae.
    Replace them with the actual characters.
    (Fix #8 — single source of truth, imported by ingest.py and catalog_brain.py)
    """
    return re.sub(
        r"u([0-9a-fA-F]{4})",
        lambda m: chr(int(m.group(1), 16)),
        text,
    )


def sku_to_point_id(sku: str) -> str:
    """
    Derive a stable UUID point ID from a product SKU.
    Deterministic: same SKU always maps to the same UUID.
    Safe for re-ingest: no positional drift. (Fix #5)
    """
    return str(uuid.uuid5(_SKU_NAMESPACE, sku.strip()))
