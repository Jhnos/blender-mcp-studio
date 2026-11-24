"""Public protocol exercises the application gates, not a duplicated state machine."""

import json
from dataclasses import asdict

import pytest
from fastmcp import Client, FastMCP
from fastmcp.exceptions import ToolError

from src.adapters.jobs.sqlite_model_workflow import SQLiteModelWorkflowStore
from src.adapters.mcp_server.model_workflow_tools import register_model_workflow_tools
from src.core.use_cases.model_workflow import ModelWorkflowService
from tests.unit.core.test_model_workflow import Candidate, basis, sources


async def test_public_mcp_cannot_bypass_baseline_and_evidence(tmp_path):
    candidate = Candidate()
    service = ModelWorkflowService(SQLiteModelWorkflowStore(tmp_path / "jobs.sqlite"), candidate)
    mcp = FastMCP("workflow-test", strict_input_validation=True)
    register_model_workflow_tools(mcp, service)
    async with Client(mcp) as client:
        assert len(await client.list_tools()) == 7
        result = await client.call_tool(
            "start_model_workflow",
            {"recipe": "bearing-cup", "brief": "608 static inspection cradle"},
        )
        w = result.data
        ident = w["workflow_id"]
        with pytest.raises(ToolError, match="research"):
            await client.call_tool(
                "build_model_candidate", {"workflow_id": ident, "expected_revision": 0}
            )
        assert candidate.builds == 0
        w = (
            await client.call_tool(
                "record_model_research",
                {
                    "workflow_id": ident,
                    "expected_revision": 0,
                    "sources": [asdict(s) for s in sources()],
                },
            )
        ).data
        with pytest.raises(ToolError, match="missing"):
            await client.call_tool(
                "record_model_basis",
                {
                    "workflow_id": ident,
                    "expected_revision": 1,
                    "basis": {**asdict(basis()), "facts": []},
                },
            )
        w = (
            await client.call_tool(
                "record_model_basis",
                {"workflow_id": ident, "expected_revision": 1, "basis": asdict(basis())},
            )
        ).data
        w = (
            await client.call_tool(
                "build_model_candidate", {"workflow_id": ident, "expected_revision": w["revision"]}
            )
        ).data
        assert w["stage"] == "part_review"
        with pytest.raises(ToolError, match="part"):
            await client.call_tool(
                "get_model_evidence",
                {
                    "workflow_id": ident,
                    "expected_revision": w["revision"],
                    "stage": "static",
                    "context_id": "independent",
                },
            )
        response = await client.call_tool(
            "get_model_evidence",
            {
                "workflow_id": ident,
                "expected_revision": w["revision"],
                "stage": "part",
                "context_id": "primary",
            },
        )
        images = [c for c in response.content if c.type == "image"]
        assert len(images) == 2
        assert json.loads(response.content[0].text)["stage"] == "part_review"
        persisted = await service.get(ident)
        assert persisted["observations"][0]["context_id"] == "primary"


async def test_sqlite_compare_and_swap_survives_second_service(tmp_path):
    database = tmp_path / "jobs.sqlite"
    s = ModelWorkflowService(SQLiteModelWorkflowStore(database), Candidate())
    w = await s.start("bearing-cup", "Independent persistence and stale revision")
    second = ModelWorkflowService(SQLiteModelWorkflowStore(database), Candidate())
    assert await second.get(w["workflow_id"]) == w
    await s.research(w["workflow_id"], 0, sources())
    with pytest.raises(Exception, match="stale"):
        await second.research(w["workflow_id"], 0, sources())


def test_workflow_downloads_do_not_expose_execution_journal(tmp_path):
    from src.core.use_cases.design_files import public_run_file

    root = tmp_path / "run"
    native = root / "native-execution"
    native.mkdir(parents=True)
    (native / "pending.json").write_text("{}")
    assert not public_run_file(root, native / "pending.json")
    assert not public_run_file(root, native / "program.py")
    assert public_run_file(root, native / "candidate.blend")
    assert public_run_file(root, native / "views" / "part-top.png")


async def test_rest_and_mcp_use_identical_persisted_service(tmp_path):
    from types import SimpleNamespace

    from fastapi import FastAPI
    from httpx import ASGITransport, AsyncClient

    from api.routers.model_workflow import router

    app = FastAPI()
    candidate = Candidate()
    service = ModelWorkflowService(SQLiteModelWorkflowStore(tmp_path / "jobs.sqlite"), candidate)
    app.state.runtime = SimpleNamespace(model_workflows=service)
    app.include_router(router)
    mcp = FastMCP("shared")
    register_model_workflow_tools(mcp, service)
    async with Client(mcp) as client:
        w = (
            await client.call_tool(
                "start_model_workflow",
                {"recipe": "bearing-cup", "brief": "Source-first shared service proof"},
            )
        ).data
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        result = await http.get("/api/model-workflows/" + w["workflow_id"])
        assert result.status_code == 200
        assert result.json() == w
        result = await http.post(
            "/api/model-workflows/" + w["workflow_id"] + "/research",
            json={"expected_revision": 0, "sources": [asdict(s) for s in sources()]},
        )
        assert result.status_code == 200
    async with Client(mcp) as client:
        w = (await client.call_tool("get_model_workflow", {"workflow_id": w["workflow_id"]})).data
        assert w["stage"] == "basis_required" and w["revision"] == 1
    assert candidate.builds == 0


async def test_registered_recipe_is_shared_by_rest_and_mcp_without_default_dispatch(tmp_path):
    from types import SimpleNamespace

    from fastapi import FastAPI
    from httpx import ASGITransport, AsyncClient

    from api.routers.model_workflow import router
    from src.core.use_cases.model_workflow import RegisteredModelRecipe

    cup, support = Candidate(), Candidate()
    registration = RegisteredModelRecipe(
        support,
        lambda b, s: None,
        ("integrity", "support", "relief"),
        ("fit", "tool", "use"),
        contract_version="nest/v1",
    )
    service = ModelWorkflowService(
        SQLiteModelWorkflowStore(tmp_path / "jobs.sqlite"),
        cup,
        recipes={"insert-support-nest": registration},
    )
    app = FastAPI()
    app.state.runtime = SimpleNamespace(model_workflows=service)
    app.include_router(router)
    mcp = FastMCP("shared-registered-recipe")
    register_model_workflow_tools(mcp, service)
    async with Client(mcp) as client:
        state = (
            await client.call_tool(
                "start_model_workflow",
                {"recipe": "insert-support-nest", "brief": "Shared source-bound support contract"},
            )
        ).data
    ident = state["workflow_id"]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        response = await http.post(
            f"/api/model-workflows/{ident}/research",
            json={"expected_revision": 0, "sources": [asdict(s) for s in sources()]},
        )
        assert response.status_code == 200
        response = await http.post(
            f"/api/model-workflows/{ident}/basis",
            json={"expected_revision": 1, "basis": asdict(basis())},
        )
        assert response.status_code == 200
    async with Client(mcp) as client:
        state = (await client.call_tool("get_model_workflow", {"workflow_id": ident})).data
        assert state["criteria"]["part"] == ["integrity", "support", "relief"]
        state = (
            await client.call_tool(
                "build_model_candidate",
                {"workflow_id": ident, "expected_revision": state["revision"]},
            )
        ).data
        with pytest.raises(ToolError, match="part"):
            await client.call_tool(
                "get_model_evidence",
                {
                    "workflow_id": ident,
                    "expected_revision": state["revision"],
                    "stage": "static",
                    "context_id": "early-review",
                },
            )
    assert state["stage"] == "part_review"
    assert cup.builds == 0 and support.builds == 1


async def test_source_binding_roundtrips_between_mcp_rest_and_rejects_frame_swap(tmp_path):
    from dataclasses import replace
    from types import SimpleNamespace

    from fastapi import FastAPI
    from httpx import ASGITransport, AsyncClient

    from api.routers.model_workflow import router
    from src.adapters.artifacts.model_source_catalog import FileModelSourceCatalog
    from src.core.domain.model_source import ModelSourceDefinition
    from src.core.use_cases.model_workflow import RegisteredModelRecipe

    native = tmp_path / "input.blend"
    native.write_bytes(b"fixture-only-source-not-Blender-qualified")
    catalog = FileModelSourceCatalog(tmp_path / "catalog", approved_roots=(tmp_path,))
    reference = await catalog.register(
        native,
        ModelSourceDefinition(
            "source-a",
            "Declared static scene",
            1,
            (("host", "PART_host"),),
            "datum-a",
            (
                (1.0, 0.0, 0.0, 0.0),
                (0.0, 1.0, 0.0, 0.0),
                (0.0, 0.0, 1.0, 0.0),
                (0.0, 0.0, 0.0, 1.0),
            ),
        ),
    )
    cup, support = Candidate(), Candidate()
    service = ModelWorkflowService(
        SQLiteModelWorkflowStore(tmp_path / "jobs.sqlite"),
        cup,
        recipes={
            "source-nest": RegisteredModelRecipe(
                support,
                lambda b, s: None,
                ("integrity",),
                ("fit",),
                "source-nest/v1",
                source_catalog=catalog,
            )
        },
    )
    app = FastAPI()
    app.state.runtime = SimpleNamespace(model_workflows=service)
    app.include_router(router)
    # Identity must stay strict even when the embedding host allows ordinary coercion.
    mcp = FastMCP("source-shared", strict_input_validation=False)
    register_model_workflow_tools(mcp, service)
    async with Client(mcp) as client:
        w = (
            await client.call_tool(
                "start_model_workflow",
                {
                    "recipe": "source-nest",
                    "brief": "Source binding across the normal deliveries",
                },
            )
        ).data
        ident = w["workflow_id"]
        w = (
            await client.call_tool(
                "record_model_research",
                {
                    "workflow_id": ident,
                    "expected_revision": 0,
                    "sources": [asdict(s) for s in sources()],
                },
            )
        ).data
        payload = asdict(replace(basis(), native_source=replace(reference, frame=2)))
        with pytest.raises(ToolError, match="pose|datum"):
            await client.call_tool(
                "record_model_basis",
                {
                    "workflow_id": ident,
                    "expected_revision": 1,
                    "basis": payload,
                },
            )
        for key, value in [
            ("frame", True),
            ("frame", "1"),
            ("frame", 1.0),
            ("native_sha256", 13),
            ("path", "/private/source.blend"),
        ]:
            invalid = asdict(replace(basis(), native_source=reference))
            invalid["native_source"][key] = value
            with pytest.raises(ToolError):
                await client.call_tool(
                    "record_model_basis",
                    {
                        "workflow_id": ident,
                        "expected_revision": 1,
                        "basis": invalid,
                    },
                )
        assert support.builds == cup.builds == 0
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        response = await http.post(
            f"/api/model-workflows/{ident}/basis",
            json={
                "expected_revision": 1,
                "basis": asdict(replace(basis(), native_source=reference)),
            },
        )
        assert response.status_code == 200, response.text
        assert response.json()["basis"]["native_source"] == {
            **asdict(reference),
            "roles": list(reference.roles),
        }
    async with Client(mcp) as client:
        w = (await client.call_tool("get_model_workflow", {"workflow_id": ident})).data
        assert w["basis"]["native_source"]["native_sha256"] == reference.native_sha256
        w = (
            await client.call_tool(
                "build_model_candidate",
                {
                    "workflow_id": ident,
                    "expected_revision": w["revision"],
                },
            )
        ).data
        assert w["stage"] == "part_review"
        assert support.builds == 1 and cup.builds == 0


@pytest.mark.parametrize("frame", [True, "1", 1.0])
def test_rest_source_frame_does_not_coerce_boolean_to_frame_one(frame):
    from pydantic import ValidationError

    from api.routers.model_workflow import Basis

    payload = asdict(basis())
    payload["native_source"] = {
        "source_id": "source-a",
        "manifest_sha256": "a" * 64,
        "native_sha256": "b" * 64,
        "scene": "Static",
        "frame": frame,
        "roles": ["host"],
        "datum": "datum-a",
        "units": "mm",
    }
    with pytest.raises(ValidationError):
        Basis.model_validate({"expected_revision": 1, "basis": payload})
