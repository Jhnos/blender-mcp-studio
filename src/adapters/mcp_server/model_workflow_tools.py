"""Thin typed delivery boundary for the shared evidence-led modeling service."""

from __future__ import annotations

import json
from typing import Annotated, Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.utilities.types import Image
from mcp.types import TextContent
from pydantic import Field

from src.adapters.model_workflow_input import ModelBasisInput
from src.core.domain.model_workflow import (
    ModelWorkflowError,
    ResearchSource,
    ReviewSubmission,
)
from src.core.use_cases.model_workflow import ModelWorkflowService

Revision = Annotated[int, Field(ge=0, strict=True)]


def register_model_workflow_tools(mcp: FastMCP, service: ModelWorkflowService) -> None:
    async def invoke(method: str, *args: Any) -> dict[str, Any]:
        try:
            result: dict[str, Any] = await getattr(service, method)(*args)
            return result
        except ModelWorkflowError as exc:
            raise ToolError(str(exc)) from exc

    @mcp.tool()
    async def start_model_workflow(recipe: str, brief: str) -> dict[str, Any]:
        """Start a source-first digital-static workflow. Select a registered recipe such as bearing-cup or insert-support-nest.

        Read project skills; consult manufacturer, industry, GitHub reuse and repo before
        recording research. No arbitrary script, motion or slicing is accepted.
        """
        return await invoke("start", recipe, brief)

    @mcp.tool()
    async def get_model_workflow(workflow_id: str) -> dict[str, Any]:
        """Read the persisted stage, revision, source baseline and outstanding review requirements."""
        return await invoke("get", workflow_id)

    @mcp.tool()
    async def record_model_research(
        workflow_id: str, expected_revision: Revision, sources: tuple[ResearchSource, ...]
    ) -> dict[str, Any]:
        """Record actual LLM consultation, limitations and source URIs; this does not certify truth."""
        return await invoke("research", workflow_id, expected_revision, sources)

    @mcp.tool()
    async def record_model_basis(
        workflow_id: str, expected_revision: Revision, basis: ModelBasisInput
    ) -> dict[str, Any]:
        """Seal source-linked dimensions, explicit design choices and unresolved physical unknowns."""
        return await invoke("basis", workflow_id, expected_revision, basis)

    @mcp.tool(timeout=280.0)
    async def build_model_candidate(
        workflow_id: str, expected_revision: Revision
    ) -> dict[str, Any]:
        """Build/save/reopen one candidate in the existing runtime without switching working scene.

        Numeric checks leave the result at part_review, never design accepted. Do not retry an
        interrupted build; inspect its persisted state and native journal first.
        """
        return await invoke("build", workflow_id, expected_revision)

    @mcp.tool(timeout=60.0)
    async def get_model_evidence(
        workflow_id: str, expected_revision: Revision, stage: str, context_id: str
    ) -> list[TextContent | Image]:
        """Obtain same-capture native PNG views before a named LLM review. Part must pass first.

        Inspect ALL whole-part views; local numeric green cannot establish design suitability.
        Independent review uses a fresh context with requirements and raw evidence first.
        """
        state = await invoke("open_evidence", workflow_id, expected_revision, stage, context_id)
        result: list[TextContent | Image] = [TextContent(type="text", text=json.dumps(state))]
        for name in state["available_views"]:
            result.append(TextContent(type="text", text=name))
            result.append(
                Image(data=await service.image(workflow_id, stage, context_id, name), format="png")
            )
        return result

    @mcp.tool()
    async def record_model_review(
        workflow_id: str, expected_revision: Revision, review: ReviewSubmission
    ) -> dict[str, Any]:
        """Record LLM observations, alternatives and verdicts bound to actually obtained views.

        Distinct primary and independent contexts must pass all criteria. Pending/failure blocks
        progression. Static reviewed remains digital-only; material/fit/load are unqualified.
        """
        return await invoke("review", workflow_id, expected_revision, review)
