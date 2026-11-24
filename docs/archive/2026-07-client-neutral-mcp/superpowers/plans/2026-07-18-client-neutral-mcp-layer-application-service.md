# Shared scene application service

[回目錄](2026-07-18-client-neutral-mcp-layer.md)

### Task 2: Implement the shared scene application service

**Files:**
- Create: `src/core/use_cases/scene_operations.py`
- Modify: `src/core/domain/exceptions.py`
- Test: `tests/unit/core/test_scene_operations.py`

**Interfaces:**
- Consumes: `BlenderPort`, the domain values from Task 1, and existing `Command`/`ToolResult`.
- Produces: `SceneOperationsService`, the sole implementation injected into REST and MCP for the eight version-one operations.

- [ ] **Step 1: Write failing command-routing and explicit-error tests**

```python
import base64
from pathlib import Path

import pytest

from src.core.domain.command import Command
from src.core.domain.scene_operations import CreateObjectSpec, ObjectType
from src.core.ports.blender_port import BlenderPort
from src.core.ports.mcp_port import ToolResult
from src.core.use_cases.scene_operations import SceneOperationsService


class FakeBlender(BlenderPort):
    def __init__(self) -> None:
        self.result = ToolResult(True, "ok")
        self.commands: list[Command] = []
        self.calls: list[tuple[str, dict[str, object]]] = []

    async def connect(self) -> None: return None
    async def disconnect(self) -> None: return None
    async def is_connected(self) -> bool: return True
    async def get_scene_info(self) -> dict[str, object]:
        return {"name": "Scene", "object_count": 0, "materials_count": 0, "objects": []}
    async def execute(self, command: Command) -> ToolResult:
        self.commands.append(command)
        return self.result
    async def call_tool(self, tool_name: str, arguments: dict[str, object]) -> ToolResult:
        self.calls.append((tool_name, arguments))
        if tool_name == "get_viewport_screenshot":
            png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
            Path(str(arguments["filepath"])).write_bytes(png)
            return ToolResult(True, {"width": 1, "height": 1})
        return self.result


@pytest.fixture
def fake_blender() -> FakeBlender:
    return FakeBlender()


@pytest.mark.asyncio
async def test_create_object_uses_high_level_command(fake_blender: FakeBlender) -> None:
    fake_blender.result = ToolResult(True, "created Cube")
    service = SceneOperationsService(fake_blender)
    receipt = await service.create_object(CreateObjectSpec(ObjectType.MESH, "Cube"))
    assert fake_blender.commands[0].tool_name == "create_object"
    assert fake_blender.commands[0].arguments == {
        "type": "MESH", "name": "Cube", "location": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]
    }
    assert receipt.object_name == "Cube"


@pytest.mark.asyncio
async def test_failed_tool_result_is_not_silently_converted(fake_blender: FakeBlender) -> None:
    from src.core.domain.exceptions import SceneOperationError
    fake_blender.result = ToolResult(False, None, "Object not found")
    service = SceneOperationsService(fake_blender)
    with pytest.raises(SceneOperationError, match="Object not found"):
        await service.delete_object("Ghost")


@pytest.mark.asyncio
async def test_scene_info_is_narrowed_to_domain_values(fake_blender: FakeBlender) -> None:
    scene = await SceneOperationsService(fake_blender).get_scene_info()
    assert scene.name == "Scene"
    assert scene.objects == ()


@pytest.mark.asyncio
async def test_object_info_is_narrowed_to_domain_values(fake_blender: FakeBlender) -> None:
    fake_blender.result = ToolResult(True, {
        "name": "Cube", "type": "MESH", "location": [0, 0, 0],
        "rotation": [0, 0, 0], "scale": [1, 1, 1], "visible": True, "materials": ["Red"],
    })
    details = await SceneOperationsService(fake_blender).get_object_info("Cube")
    assert details.name == "Cube"
    assert details.materials == ("Red",)


@pytest.mark.asyncio
async def test_screenshot_bytes_are_returned_and_temp_file_is_deleted(fake_blender: FakeBlender) -> None:
    shot = await SceneOperationsService(fake_blender).get_viewport_screenshot(800)
    screenshot_path = Path(str(fake_blender.calls[-1][1]["filepath"]))
    assert shot.png_bytes.startswith(b"\x89PNG")
    assert (shot.width, shot.height) == (1, 1)
    assert not screenshot_path.exists()
```

- [ ] **Step 2: Verify RED**

Run: `~/miniconda3/envs/blender-mcp/bin/python -m pytest tests/unit/core/test_scene_operations.py -q --no-cov`

Expected: FAIL with missing `SceneOperationsService`.

- [ ] **Step 3: Add an explicit application error**

```python
# append to src/core/domain/exceptions.py
class SceneOperationError(RuntimeError):
    """A requested scene operation failed with a recoverable, user-facing reason."""
```

- [ ] **Step 4: Implement the service and strict response narrowing**

```python
# src/core/use_cases/scene_operations.py
from __future__ import annotations

import os
import tempfile
from collections.abc import Mapping, Sequence

from src.core.domain.command import Command
from src.core.domain.exceptions import SceneOperationError
from src.core.domain.scene_operations import (
    BlenderStatus, ColorRGBA, CreateObjectSpec, MaterialSpec, ModifyObjectSpec,
    ObjectDetails, OperationReceipt, SceneObjectSummary, SceneSummary, Vector3, ViewportImage,
)
from src.core.ports.blender_port import BlenderPort
from src.core.ports.mcp_port import ToolResult


def _vector(value: object, field: str) -> Vector3:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)) or len(value) != 3:
        raise SceneOperationError(f"Blender returned invalid {field}; expected three numbers")
    try:
        return Vector3(float(value[0]), float(value[1]), float(value[2]))
    except (TypeError, ValueError) as exc:
        raise SceneOperationError(f"Blender returned non-numeric {field}") from exc


def _require_mapping(value: object, context: str) -> dict[str, object]:
    if not isinstance(value, Mapping) or any(not isinstance(key, str) for key in value):
        raise SceneOperationError(f"Blender returned invalid {context}; expected an object")
    return {str(key): item for key, item in value.items()}


class SceneOperationsService:
    def __init__(self, blender: BlenderPort) -> None:
        self._blender = blender

    async def status(self) -> BlenderStatus:
        return BlenderStatus(connected=await self._blender.is_connected())

    async def get_scene_info(self) -> SceneSummary:
        raw = _require_mapping(await self._blender.get_scene_info(), "scene info")
        required = {"name", "object_count", "materials_count", "objects"}
        missing = sorted(required.difference(raw))
        if missing:
            raise SceneOperationError(f"Blender scene info is missing: {', '.join(missing)}")
        raw_objects = raw.get("objects", [])
        if not isinstance(raw_objects, Sequence) or isinstance(raw_objects, (str, bytes)):
            raise SceneOperationError("Blender returned invalid scene objects; expected a list")
        objects: list[SceneObjectSummary] = []
        for item in raw_objects:
            obj = _require_mapping(item, "scene object")
            objects.append(SceneObjectSummary(
                name=str(obj.get("name", "")),
                object_type=str(obj.get("type", "UNKNOWN")),
                location=_vector(obj.get("location"), "object location"),
            ))
        return SceneSummary(
            name=str(raw.get("name", "")),
            object_count=int(raw.get("object_count", len(objects))),
            materials_count=int(raw.get("materials_count", 0)),
            objects=tuple(objects),
        )

    async def get_object_info(self, name: str) -> ObjectDetails:
        result = await self._blender.call_tool("get_object_info", {"name": name})
        raw = _require_mapping(self._success(result, "get_object_info"), "object info")
        required = {"name", "type", "location", "rotation", "scale", "visible", "materials"}
        missing = sorted(required.difference(raw))
        if missing:
            raise SceneOperationError(f"Blender object info is missing: {', '.join(missing)}")
        materials = raw.get("materials", [])
        if not isinstance(materials, Sequence) or isinstance(materials, (str, bytes)):
            raise SceneOperationError("Blender returned invalid material names")
        return ObjectDetails(
            name=str(raw.get("name", name)), object_type=str(raw.get("type", "UNKNOWN")),
            location=_vector(raw.get("location"), "location"),
            rotation=_vector(raw.get("rotation"), "rotation"),
            scale=_vector(raw.get("scale"), "scale"),
            visible=bool(raw.get("visible", True)),
            materials=tuple(str(item) for item in materials),
        )

    async def get_viewport_screenshot(self, max_size: int = 800) -> ViewportImage:
        handle, path = tempfile.mkstemp(suffix=".png")
        os.close(handle)
        try:
            result = await self._blender.call_tool(
                "get_viewport_screenshot", {"filepath": path, "max_size": max_size, "format": "png"}
            )
            metadata = _require_mapping(self._success(result, "get_viewport_screenshot"), "screenshot metadata")
            if not os.path.exists(path):
                raise SceneOperationError("Blender reported a screenshot but created no PNG file")
            with open(path, "rb") as image_file:
                data = image_file.read()
            return ViewportImage(data, int(metadata.get("width", 0)), int(metadata.get("height", 0)))
        finally:
            if os.path.exists(path):
                os.unlink(path)

    async def create_object(self, spec: CreateObjectSpec) -> OperationReceipt:
        args: dict[str, object] = {
            "type": spec.object_type.value, "location": spec.location.as_list(), "scale": spec.scale.as_list()
        }
        if spec.name is not None:
            args["name"] = spec.name
        message = self._success(await self._blender.execute(Command(tool_name="create_object", arguments=args)), "create_object")
        return OperationReceipt("create_object", spec.name or "active object", str(message))

    async def modify_object(self, spec: ModifyObjectSpec) -> OperationReceipt:
        args: dict[str, object] = {"name": spec.name}
        for key, value in (("location", spec.location), ("rotation", spec.rotation), ("scale", spec.scale)):
            if value is not None:
                args[key] = value.as_list()
        if spec.visible is not None:
            args["visible"] = spec.visible
        message = self._success(await self._blender.execute(Command(tool_name="modify_object", arguments=args)), "modify_object")
        return OperationReceipt("modify_object", spec.name, str(message))

    async def delete_object(self, name: str) -> OperationReceipt:
        message = self._success(await self._blender.execute(Command(tool_name="delete_object", arguments={"name": name})), "delete_object")
        return OperationReceipt("delete_object", name, str(message))

    async def apply_material(self, spec: MaterialSpec) -> OperationReceipt:
        args: dict[str, object] = {"object_name": spec.object_name, "material_name": spec.material_name}
        if isinstance(spec.color, ColorRGBA):
            args["color"] = spec.color.as_list()
        if spec.metallic is not None:
            args["metallic"] = spec.metallic
        if spec.roughness is not None:
            args["roughness"] = spec.roughness
        message = self._success(await self._blender.execute(Command(tool_name="apply_material", arguments=args)), "apply_material")
        return OperationReceipt("apply_material", spec.object_name, str(message))

    @staticmethod
    def _success(result: ToolResult, operation: str) -> object:
        if not result.success:
            raise SceneOperationError(result.error or f"{operation} failed without an error message")
        return result.output
```

- [ ] **Step 5: Run service and existing adapter tests**

Run: `~/miniconda3/envs/blender-mcp/bin/python -m pytest tests/unit/core/test_scene_operations.py tests/unit/adapters/test_blender_mcp_adapter.py -q --no-cov`

Expected: PASS, including proof that high-level commands still reach the socket as sandboxed `execute_code`.

- [ ] **Step 6: Commit**

```bash
git add src/core/domain/exceptions.py src/core/use_cases/scene_operations.py tests/unit/core/test_scene_operations.py
git commit -m "feat: add shared Blender scene application service"
```

---
