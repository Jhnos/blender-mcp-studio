"""Portable identities and coordinate declarations for registered static native inputs."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from src.core.domain.exceptions import ModelWorkflowError

Matrix4 = tuple[
    tuple[float, float, float, float],
    tuple[float, float, float, float],
    tuple[float, float, float, float],
    tuple[float, float, float, float],
]


def _label(value: str) -> None:
    if (
        type(value) is not str
        or not value.strip()
        or len(value) > 160
        or any(ord(c) < 32 for c in value)
    ):
        raise ModelWorkflowError("source label must be bounded, nonempty text")


def validate_source_id(source_id: str) -> None:
    if type(source_id) is not str or re.fullmatch(r"[a-z][a-z0-9-]{0,63}", source_id) is None:
        raise ModelWorkflowError("invalid registered source id")


def _identity(source_id: str, scene: str, frame: int, datum: str, units: str) -> None:
    validate_source_id(source_id)
    _label(scene)
    _label(datum)
    if type(frame) is not int or not 1 <= frame <= 1_000_000 or units != "mm":
        raise ModelWorkflowError("source pose must name a frame and millimetre geometry")


@dataclass(frozen=True, slots=True)
class ModelSourceReference:
    source_id: str
    manifest_sha256: str
    native_sha256: str
    scene: str
    frame: int
    roles: tuple[str, ...]
    datum: str
    units: str = "mm"

    def __post_init__(self) -> None:
        _identity(self.source_id, self.scene, self.frame, self.datum, self.units)
        for value in (self.manifest_sha256, self.native_sha256):
            if type(value) is not str or re.fullmatch(r"[0-9a-f]{64}", value) is None:
                raise ModelWorkflowError("source SHA must be a complete lowercase SHA-256")
        if type(self.roles) is not tuple or not 1 <= len(self.roles) <= 16:
            raise ModelWorkflowError("source roles must be a bounded nonempty tuple")
        for role in self.roles:
            _label(role)
        if len(set(self.roles)) != len(self.roles):
            raise ModelWorkflowError("source roles must be unique")


@dataclass(frozen=True, slots=True)
class ModelSourceDefinition:
    source_id: str
    scene: str
    frame: int
    role_objects: tuple[tuple[str, str], ...]
    datum: str
    world_from_datum_m: Matrix4
    units: str = "mm"

    def __post_init__(self) -> None:
        _identity(self.source_id, self.scene, self.frame, self.datum, self.units)
        if type(self.role_objects) is not tuple or not 1 <= len(self.role_objects) <= 16:
            raise ModelWorkflowError("source role map must be bounded and nonempty")
        for pair in self.role_objects:
            if type(pair) is not tuple or len(pair) != 2:
                raise ModelWorkflowError("source role map entries must contain role and object")
            for value in pair:
                _label(value)
        if any(
            len({pair[i] for pair in self.role_objects}) != len(self.role_objects) for i in (0, 1)
        ):
            raise ModelWorkflowError("source role and object mappings must be unique")
        m = self.world_from_datum_m
        if (
            type(m) is not tuple
            or len(m) != 4
            or any(type(row) is not tuple or len(row) != 4 for row in m)
        ):
            raise ModelWorkflowError("source datum requires a 4x4 matrix")
        if any(
            type(x) not in (int, float) or not math.isfinite(x) or abs(x) > 10000
            for row in m
            for x in row
        ):
            raise ModelWorkflowError("source datum must contain bounded finite numbers")
        if any(abs(m[3][i] - (1 if i == 3 else 0)) > 1e-8 for i in range(4)):
            raise ModelWorkflowError("source datum must be affine")
        if any(
            abs(sum(m[i][k] * m[j][k] for k in range(3)) - (i == j)) > 1e-5
            for i in range(3)
            for j in range(3)
        ):
            raise ModelWorkflowError("source datum cannot scale or shear")
        a, b, c = m[:3]
        det = (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        )
        if det < 0.99999:
            raise ModelWorkflowError("source datum cannot mirror geometry")
