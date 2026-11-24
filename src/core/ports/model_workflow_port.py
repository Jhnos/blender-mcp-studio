"""Narrow persistence and closed native-build capabilities for a reviewed model workflow."""

from __future__ import annotations

from typing import Protocol

from src.core.domain.model_source import ModelSourceReference
from src.core.domain.model_workflow import ModelArtifact, ModelBasis, WorkflowRecord


class ModelWorkflowStorePort(Protocol):
    async def create(self, record: WorkflowRecord) -> None: ...
    async def get(self, workflow_id: str) -> WorkflowRecord | None: ...
    async def save(self, record: WorkflowRecord, expected_revision: int) -> None: ...


class ModelCandidatePort(Protocol):
    async def build(self, basis: ModelBasis, workflow_id: str) -> ModelArtifact: ...
    async def evidence(self, artifact: ModelArtifact) -> dict[str, object]: ...
    async def image(self, artifact: ModelArtifact, name: str) -> bytes: ...


class ModelSourceCatalogPort(Protocol):
    async def validate(self, reference: ModelSourceReference) -> None: ...
