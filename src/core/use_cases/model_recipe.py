"""Immutable application registration contracts for closed model recipes."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from src.core.domain.model_workflow import ModelBasis, ModelWorkflowError
from src.core.ports.model_workflow_port import ModelCandidatePort, ModelSourceCatalogPort


@dataclass(frozen=True, slots=True)
class RegisteredModelRecipe:
    """Explicit application binding; neither paths nor executable code are client input."""

    candidate: ModelCandidatePort
    validate_basis: Callable[[ModelBasis, list[dict[str, Any]]], object]
    part_criteria: tuple[str, ...]
    static_criteria: tuple[str, ...]
    contract_version: str
    source_catalog: ModelSourceCatalogPort | None = None

    def __post_init__(self) -> None:
        if (
            type(self.contract_version) is not str
            or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}", self.contract_version) is None
        ):
            raise ModelWorkflowError("recipe contract version must be an explicit bounded token")
        for criteria in (self.part_criteria, self.static_criteria):
            if (
                not isinstance(criteria, tuple)  # narrow-ok: checks every element below
                or not 1 <= len(criteria) <= 16
                or any(
                    type(item) is not str or not item.strip() or len(item) > 80 for item in criteria
                )
                or len(set(criteria)) != len(criteria)
            ):
                raise ModelWorkflowError("recipe criteria must be nonempty and unique")

    def criteria(self) -> dict[str, list[str]]:
        return {"part": list(self.part_criteria), "static": list(self.static_criteria)}
