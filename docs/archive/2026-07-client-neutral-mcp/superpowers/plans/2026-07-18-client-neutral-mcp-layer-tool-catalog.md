# FastMCP tool catalog

[回目錄](2026-07-18-client-neutral-mcp-layer.md)

### Task 3: Build the transport-neutral FastMCP tool catalog

**Files:**
- Modify: `pyproject.toml`
- Modify: `environment.yml`
- Create: `src/adapters/mcp_server/__init__.py`
- Create: `src/adapters/mcp_server/schemas.py`
- Create: `src/adapters/mcp_server/server.py`
- Test: `tests/unit/adapters/test_mcp_server.py`

**Interfaces:**
- Consumes: `SceneQueryPort`, `SceneCommandPort`, and Task 1 domain values.
- Produces: `create_mcp_server(queries, commands) -> FastMCP` with the exact eight-tool catalog.

- [ ] **Step 1: Pin FastMCP 3.x in both dependency SSOTs**

Add `"fastmcp>=3.4,<4"` next to `"mcp"` in `pyproject.toml` and `fastmcp>=3.4,<4` next to `mcp` in `environment.yml`. Keep `mcp` because the project still contains an official SDK client adapter.

```diff
 dependencies = [
     "mcp",
+    "fastmcp>=3.4,<4",
     "anthropic",
```

```diff
   - pip:
     - mcp
+    - fastmcp>=3.4,<4
     - anthropic
```

Install the edited project into the existing development environment:

Run: `~/miniconda3/envs/blender-mcp/bin/python -m pip install -e '.[dev]'`

Expected: installation succeeds and `~/miniconda3/envs/blender-mcp/bin/python -c "import fastmcp; print(fastmcp.__version__)"` prints a `3.4.x` version.

- [ ] **Step 2: Write failing catalog and safety tests using the in-memory client**

```python
import pytest
from fastmcp import Client

from src.adapters.mcp_server import create_mcp_server
from src.core.domain.scene_operations import (
    BlenderStatus, ObjectDetails, OperationReceipt, SceneSummary, Vector3, ViewportImage,
)


EXPECTED = {
    "blender_status", "get_scene_info", "get_object_info", "get_viewport_screenshot",
    "create_object", "modify_object", "delete_object", "apply_material",
}


class FakeSceneService:
    def __init__(self) -> None:
        self.calls: list[str] = []

    async def status(self) -> BlenderStatus:
        self.calls.append("status")
        return BlenderStatus(True)
    async def get_scene_info(self) -> SceneSummary:
        self.calls.append("get_scene_info")
        return SceneSummary("Scene", 0, 0, ())
    async def get_object_info(self, name: str) -> ObjectDetails:
        self.calls.append("get_object_info")
        return ObjectDetails(name, "MESH", Vector3(), Vector3(), Vector3(1, 1, 1), True, ())
    async def get_viewport_screenshot(self, max_size: int = 800) -> ViewportImage:
        self.calls.append("get_viewport_screenshot")
        return ViewportImage(b"\x89PNG\r\n\x1a\n", 1, 1)
    async def create_object(self, spec) -> OperationReceipt:
        self.calls.append("create_object")
        return OperationReceipt("create_object", spec.name or "active object", "created")
    async def modify_object(self, spec) -> OperationReceipt:
        self.calls.append("modify_object")
        return OperationReceipt("modify_object", spec.name, "modified")
    async def delete_object(self, name: str) -> OperationReceipt:
        self.calls.append("delete_object")
        return OperationReceipt("delete_object", name, "deleted")
    async def apply_material(self, spec) -> OperationReceipt:
        self.calls.append("apply_material")
        return OperationReceipt("apply_material", spec.object_name, "applied")


@pytest.fixture
def fake_scene_service() -> FakeSceneService:
    return FakeSceneService()


@pytest.mark.asyncio
async def test_catalog_is_narrow_and_has_annotations(fake_scene_service: FakeSceneService) -> None:
    server = create_mcp_server(fake_scene_service, fake_scene_service)
    async with Client(server) as client:
        tools = await client.list_tools()
    assert {tool.name for tool in tools} == EXPECTED
    assert "execute_code" not in {tool.name for tool in tools}
    by_name = {tool.name: tool for tool in tools}
    assert by_name["get_scene_info"].annotations.readOnlyHint is True
    assert by_name["delete_object"].annotations.destructiveHint is True
    assert all(tool.annotations.title for tool in tools)


@pytest.mark.asyncio
async def test_invalid_color_is_rejected_before_service(fake_scene_service: FakeSceneService) -> None:
    server = create_mcp_server(fake_scene_service, fake_scene_service)
    async with Client(server) as client:
        result = await client.call_tool("apply_material", {
            "object_name": "Cube", "material_name": "Red", "color": [2.0, 0.0, 0.0, 1.0]
        })
    assert result.is_error
    assert fake_scene_service.calls == []
```

- [ ] **Step 3: Verify RED**

Run: `~/miniconda3/envs/blender-mcp/bin/python -m pytest tests/unit/adapters/test_mcp_server.py -q --no-cov`

Expected: FAIL because `src.adapters.mcp_server` does not exist.

- [ ] **Step 4: Add strict MCP boundary schemas**

```python
# src/adapters/mcp_server/schemas.py
from __future__ import annotations

from typing import Annotated, Literal
from pydantic import Field

Name = Annotated[str, Field(min_length=1, max_length=63)]
Vec3 = tuple[float, float, float]
RGBA = tuple[
    Annotated[float, Field(ge=0.0, le=1.0)],
    Annotated[float, Field(ge=0.0, le=1.0)],
    Annotated[float, Field(ge=0.0, le=1.0)],
    Annotated[float, Field(ge=0.0, le=1.0)],
]
ObjectTypeInput = Literal["MESH", "CURVE", "LIGHT", "CAMERA"]
UnitFloat = Annotated[float, Field(ge=0.0, le=1.0)]
MaxViewportSize = Annotated[int, Field(ge=200, le=1600)]
```

- [ ] **Step 5: Register all eight dedicated tools**

```python
# src/adapters/mcp_server/server.py
from __future__ import annotations

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.utilities.types import Image
from mcp.types import ToolAnnotations

from src.adapters.mcp_server.schemas import MaxViewportSize, Name, ObjectTypeInput, RGBA, UnitFloat, Vec3
from src.core.domain.exceptions import BlenderConnectionError, SceneOperationError
from src.core.domain.scene_operations import (
    BlenderStatus, ColorRGBA, CreateObjectSpec, MaterialSpec, ModifyObjectSpec,
    ObjectDetails, ObjectType, OperationReceipt, SceneSummary, Vector3,
)
from src.core.ports.scene_operations_port import SceneCommandPort, SceneQueryPort


def _vec(value: tuple[float, float, float] | None) -> Vector3 | None:
    return None if value is None else Vector3(*value)


def _tool_error(exc: Exception) -> ToolError:
    if isinstance(exc, BlenderConnectionError):
        return ToolError("Blender is unavailable. Start Blender and enable the addon on port 9876.")
    return ToolError(str(exc))


def create_mcp_server(queries: SceneQueryPort, commands: SceneCommandPort) -> FastMCP:
    mcp = FastMCP(
        "blender-mcp-studio",
        instructions="Use dedicated scene tools; arbitrary Python execution is intentionally unavailable.",
        mask_error_details=True,
    )

    @mcp.tool(timeout=5.0, annotations=ToolAnnotations(title="Blender status", readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False))
    async def blender_status() -> BlenderStatus:
        """Check whether the shared Blender addon connection is currently available."""
        return await queries.status()

    @mcp.tool(timeout=10.0, annotations=ToolAnnotations(title="Get scene info", readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False))
    async def get_scene_info() -> SceneSummary:
        """Return the current Blender scene name, counts, and up to ten object summaries."""
        try:
            return await queries.get_scene_info()
        except (SceneOperationError, BlenderConnectionError) as exc:
            raise _tool_error(exc) from exc

    @mcp.tool(timeout=10.0, annotations=ToolAnnotations(title="Get object info", readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False))
    async def get_object_info(name: Name) -> ObjectDetails:
        """Return transforms, visibility, and materials for one Blender object by exact name."""
        try:
            return await queries.get_object_info(name)
        except (SceneOperationError, BlenderConnectionError) as exc:
            raise _tool_error(exc) from exc

    @mcp.tool(timeout=30.0, annotations=ToolAnnotations(title="Get viewport screenshot", readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False))
    async def get_viewport_screenshot(max_size: MaxViewportSize = 800) -> Image:
        """Capture the active Blender 3D viewport as a PNG, limited to 200-1600 pixels."""
        try:
            shot = await queries.get_viewport_screenshot(max_size)
            return Image(data=shot.png_bytes, format="png")
        except (SceneOperationError, BlenderConnectionError) as exc:
            raise _tool_error(exc) from exc

    @mcp.tool(timeout=30.0, annotations=ToolAnnotations(title="Create object", readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False))
    async def create_object(
        object_type: ObjectTypeInput,
        name: Name | None = None,
        location: Vec3 = (0.0, 0.0, 0.0),
        scale: Vec3 = (1.0, 1.0, 1.0),
    ) -> OperationReceipt:
        """Create one cube mesh, Bezier curve, light, or camera with an optional name and transform."""
        try:
            return await commands.create_object(CreateObjectSpec(ObjectType(object_type), name, Vector3(*location), Vector3(*scale)))
        except (SceneOperationError, BlenderConnectionError) as exc:
            raise _tool_error(exc) from exc

    @mcp.tool(timeout=30.0, annotations=ToolAnnotations(title="Modify object", readOnlyHint=False, destructiveHint=True, idempotentHint=True, openWorldHint=False))
    async def modify_object(
        name: Name,
        location: Vec3 | None = None,
        rotation: Vec3 | None = None,
        scale: Vec3 | None = None,
        visible: bool | None = None,
    ) -> OperationReceipt:
        """Set selected transforms or visibility on one existing Blender object; omitted fields remain unchanged."""
        try:
            return await commands.modify_object(ModifyObjectSpec(name, _vec(location), _vec(rotation), _vec(scale), visible))
        except (SceneOperationError, BlenderConnectionError) as exc:
            raise _tool_error(exc) from exc

    @mcp.tool(timeout=30.0, annotations=ToolAnnotations(title="Delete object", readOnlyHint=False, destructiveHint=True, idempotentHint=False, openWorldHint=False))
    async def delete_object(name: Name) -> OperationReceipt:
        """Permanently remove one Blender object by exact name from the active scene."""
        try:
            return await commands.delete_object(name)
        except (SceneOperationError, BlenderConnectionError) as exc:
            raise _tool_error(exc) from exc

    @mcp.tool(timeout=30.0, annotations=ToolAnnotations(title="Apply material", readOnlyHint=False, destructiveHint=True, idempotentHint=False, openWorldHint=False))
    async def apply_material(
        object_name: Name,
        material_name: Name,
        color: RGBA | None = None,
        metallic: UnitFloat | None = None,
        roughness: UnitFloat | None = None,
    ) -> OperationReceipt:
        """Create or update a Principled BSDF material and apply it to one Blender object."""
        rgba = None if color is None else ColorRGBA(*color)
        try:
            return await commands.apply_material(MaterialSpec(object_name, material_name, rgba, metallic, roughness))
        except (SceneOperationError, BlenderConnectionError) as exc:
            raise _tool_error(exc) from exc

    return mcp
```

`src/adapters/mcp_server/__init__.py` contains only `from .server import create_mcp_server` and `__all__ = ["create_mcp_server"]`.

- [ ] **Step 6: Run catalog tests, lint, and commit**

Run: `~/miniconda3/envs/blender-mcp/bin/python -m pytest tests/unit/adapters/test_mcp_server.py -q --no-cov`

Run: `~/miniconda3/envs/blender-mcp/bin/python -m ruff check src/adapters/mcp_server tests/unit/adapters/test_mcp_server.py`

Expected: both PASS.

```bash
git add pyproject.toml environment.yml src/adapters/mcp_server tests/unit/adapters/test_mcp_server.py
git commit -m "feat: expose curated Blender tools over FastMCP"
```

---
