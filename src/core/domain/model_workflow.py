"""Immutable contracts for evidence-led native-model reviews, independent of transports."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from src.core.domain.exceptions import ModelWorkflowError as ModelWorkflowError
from src.core.domain.model_source import ModelSourceReference


@dataclass(frozen=True, slots=True)
class ResearchSource:
    source_id: str
    kind: Literal["manufacturer", "industry", "reuse", "repo"]
    uri: str
    consulted_at: str
    observation: str


@dataclass(frozen=True, slots=True)
class DesignFact:
    name: str
    value_mm: float
    source_id: str
    classification: Literal["reference", "design"]
    rationale: str


@dataclass(frozen=True, slots=True)
class ModelBasis:
    facts: tuple[DesignFact, ...]
    unknowns: tuple[str, ...]
    intended_use: str
    material_status: str
    native_source: ModelSourceReference | None = None


@dataclass(frozen=True, slots=True)
class ReviewFinding:
    criterion: str
    verdict: Literal["pass", "fail", "pending"]
    observation: str
    alternative_and_check: str
    views: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ReviewSubmission:
    stage: Literal["part", "static"]
    context_id: str
    role: Literal["primary", "independent"]
    candidate_sha256: str
    findings: tuple[ReviewFinding, ...]


@dataclass(frozen=True, slots=True)
class ModelArtifact:
    run_id: str
    candidate_sha256: str
    evidence_sha256: str


@dataclass(frozen=True, slots=True)
class EvidenceView:
    name: str
    data: bytes


@dataclass(frozen=True, slots=True)
class WorkflowRecord:
    workflow_id: str
    revision: int
    document: str
