"""REST delivery for the same AppRuntime modeling service used by MCP."""

from typing import Any

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from src.adapters.model_workflow_input import ModelBasisInput
from src.core.domain.model_workflow import ResearchSource, ReviewSubmission
from src.core.use_cases.model_workflow import ModelWorkflowService

router = APIRouter(prefix="/api/model-workflows", tags=["model-workflows"])


def service(request: Request) -> ModelWorkflowService:
    result: ModelWorkflowService | None = request.app.state.runtime.model_workflows
    if result is None:
        raise HTTPException(503, "Model workflow is not configured")
    return result


class Start(BaseModel):
    model_config = ConfigDict(extra="forbid")
    recipe: str
    brief: str


class Revision(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=0, strict=True)


class Research(Revision):
    sources: tuple[ResearchSource, ...]


class Basis(Revision):
    basis: ModelBasisInput


class Evidence(Revision):
    stage: str
    context_id: str


class Review(Revision):
    review: ReviewSubmission


@router.post("")
async def start(data: Start, request: Request) -> dict[str, Any]:
    return await service(request).start(data.recipe, data.brief)


@router.get("/{ident}")
async def state(ident: str, request: Request) -> dict[str, Any]:
    return await service(request).get(ident)


@router.post("/{ident}/research")
async def research(ident: str, data: Research, request: Request) -> dict[str, Any]:
    return await service(request).research(ident, data.expected_revision, data.sources)


@router.post("/{ident}/basis")
async def basis(ident: str, data: Basis, request: Request) -> dict[str, Any]:
    return await service(request).basis(ident, data.expected_revision, data.basis)


@router.post("/{ident}/build")
async def build(ident: str, data: Revision, request: Request) -> dict[str, Any]:
    return await service(request).build(ident, data.expected_revision)


@router.post("/{ident}/evidence")
async def evidence(ident: str, data: Evidence, request: Request) -> dict[str, Any]:
    return await service(request).open_evidence(
        ident, data.expected_revision, data.stage, data.context_id
    )


@router.get("/{ident}/images/{stage}/{context_id}/{name}")
async def image(ident: str, stage: str, context_id: str, name: str, request: Request) -> Response:
    return Response(
        await service(request).image(ident, stage, context_id, name), media_type="image/png"
    )


@router.post("/{ident}/review")
async def review(ident: str, data: Review, request: Request) -> dict[str, Any]:
    return await service(request).review(ident, data.expected_revision, data.review)
