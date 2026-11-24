"""Protocol-neutral validation of source identity before delivery coercion can erase types."""

from __future__ import annotations

import json
from dataclasses import fields
from typing import Annotated

from pydantic import BeforeValidator, TypeAdapter

from src.core.domain.model_source import ModelSourceReference
from src.core.domain.model_workflow import ModelBasis
from src.infrastructure.narrowing import as_str_keyed_exact

_REFERENCE = TypeAdapter(ModelSourceReference)
_FIELDS = {field.name for field in fields(ModelSourceReference)}


def _source_binding(value: object) -> object:
    basis = as_str_keyed_exact(value)
    if basis is None or basis.get("native_source") is None:
        return value
    source = basis["native_source"]
    if isinstance(source, ModelSourceReference):
        return value
    raw = as_str_keyed_exact(source)
    if raw is None or set(raw) - _FIELDS:
        raise ValueError("native source requires declared identity fields only, never host paths")
    reference = _REFERENCE.validate_json(json.dumps(raw, allow_nan=False), strict=True)
    return {**basis, "native_source": reference}


ModelBasisInput = Annotated[ModelBasis, BeforeValidator(_source_binding)]
