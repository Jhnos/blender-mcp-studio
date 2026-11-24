# Constraints, architecture and scene contracts

[回目錄](2026-07-18-client-neutral-mcp-layer.md)

# Client-Neutral MCP Layer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a standards-based MCP server layer that lets Codex, Claude, Cursor, VS Code, and other MCP hosts control Blender through the same secured application services without creating another Blender socket connection.

**Architecture:** Treat MCP as an inbound adapter beside REST and WebSocket. A transport-neutral FastMCP server depends only on `SceneQueryPort` and `SceneCommandPort`; `SceneOperationsService` implements those ports and delegates to the existing `BlenderPort`, whose adapter remains the single translation, sandbox, locking, and TCP chokepoint. Serve Streamable HTTP at `/mcp` in the existing FastAPI process and provide an optional stdio-to-HTTP proxy for hosts that cannot connect to remote HTTP.

**Tech Stack:** Python 3.11, FastAPI, FastMCP 3.4.x, MCP specification 2025-11-25, Pydantic v2 at the transport boundary, pytest/pytest-asyncio, Vite proxy, Tailscale identity gateway.

**Normative development docs:** Architecture/DDD/SOLID contracts live in [`docs/development/MCP_LAYER_DEVELOPMENT.md`](../../development/MCP_LAYER_DEVELOPMENT.md); TDD and mechanical verification contracts live in [`docs/development/MCP_LAYER_TDD.md`](../../development/MCP_LAYER_TDD.md); architectural rationale lives in [`docs/development/MCP_LAYER_ADR.md`](../../development/MCP_LAYER_ADR.md). This plan owns execution order and exact file changes only.

## Global Constraints

- The server is client-neutral: no Codex-, Claude-, Cursor-, or VS Code-specific branches in production code.
- Primary transport is MCP Streamable HTTP; do not add new legacy SSE endpoints.
- `/mcp` runs inside the existing API process and shares exactly one `BlenderPort` instance and its locked TCP connection to addon port `9876`.
- `src/core/**` must not import `fastmcp`, `fastapi`, Starlette, HTTP clients, or transport-specific types.
- Do not expose `execute_code`, a generic `call_tool`, arbitrary REST paths, or arbitrary `bpy` code as public MCP tools.
- Version-one tools are exactly: `blender_status`, `get_scene_info`, `get_object_info`, `get_viewport_screenshot`, `create_object`, `modify_object`, `delete_object`, and `apply_material`.
- Every tool has a title, a narrow input schema, an accurate description, a timeout, and correct `readOnlyHint`, `destructiveHint`, `idempotentHint`, and `openWorldHint` annotations.
- All structured tools return typed structured content plus the framework-generated text fallback; screenshots return standard MCP `ImageContent`.
- Remote access remains Tailnet-only through the existing `x-mes-identity` gate. OAuth, public-directory publication, MCP Apps/widgets, resources, prompts, sampling, text-to-3D, export, snapshots, and Poly Haven are outside this plan.
- Preserve `scripts/ci.sh` as the only CI entry point. `scripts/ci.sh --real` is the only gate allowed to require Blender on socket `9876`.
- Follow `docs/LESSONS_LEARNED.md`: no silent fallback, no mock-only claim that MCP changed Blender, and no second dispatch path around `BlenderMCPAdapter._dispatch`.

---

## Architecture and dependency direction

```mermaid
flowchart LR
    C["Any MCP host"] -->|"Streamable HTTP"| H["FastMCP inbound adapter"]
    S["stdio-only MCP host"] --> P["stdio proxy"]
    P -->|"Streamable HTTP"| H
    R["REST / WebSocket"] --> A["Application services"]
    H --> Q["SceneQueryPort / SceneCommandPort"]
    Q --> A
    A --> B["BlenderPort"]
    B --> M["BlenderMCPAdapter"]
    M -->|"locked TCP :9876"| D["Blender addon"]
```

The MCP adapter is not permitted to import `BlenderMCPAdapter`, construct sockets, generate `bpy`, or call FastAPI routes. The application service speaks existing high-level commands; the existing adapter translates them to backend-specific `execute_code` only after sandbox validation.

## File map

- Create `src/core/domain/scene_operations.py`: immutable, stdlib-only request/result value objects shared by inbound ports.
- Create `src/core/ports/scene_operations_port.py`: split read and write Protocols.
- Create `src/core/use_cases/scene_operations.py`: application service that maps typed operations to `BlenderPort` calls and fails explicitly.
- Create `src/adapters/mcp_server/schemas.py`: strict Pydantic MCP input/output schemas; no domain behavior.
- Create `src/adapters/mcp_server/server.py`: client-neutral FastMCP tool registration and error mapping.
- Create `src/adapters/mcp_server/__init__.py`: exports only `create_mcp_server`.
- Create `api/runtime.py`: one composition-root object shared by REST, WebSocket, and MCP.
- Modify `api/main.py`: build runtime once, combine FastAPI/FastMCP lifespans, mount `/mcp`.
- Modify `api/routers/scene.py`: route the overlapping scene/object operations through `SceneOperationsService`.
- Modify `api/require_identity.py`: keep `/mcp` protected and document that only `/api/health` is exempt.
- Modify `web/vite.config.ts`: proxy `/blender/mcp` without rewriting MCP messages.
- Create `scripts/run_mcp_stdio_proxy.py`: generic stdio-to-HTTP bridge; never connects to port `9876`.
- Create `scripts/verify/mcp_verify_real.py`: real MCP interaction plus independent Blender oracle.
- Create `tests/unit/core/test_scene_operations.py`: use-case contract tests.
- Create `tests/unit/adapters/test_mcp_server.py`: in-memory MCP schema, annotations, tool, and error tests.
- Create `tests/e2e/test_mcp_streamable_http.py`: real ASGI Streamable HTTP and identity tests.
- Create `tests/unit/core/test_mcp_layer_boundaries.py`: AST dependency-direction sentinel.
- Modify `scripts/ci.sh`: add hermetic MCP tests to T2 and real MCP verification to T3.
- Create `docs/MCP_CLIENTS.md`: generic HTTP/stdio connection guide and compatibility matrix.
- Modify `README.md`, `docs/ARCHITECTURE.md`, `docs/INTEGRATION.md`: document the new inbound adapter and endpoint.

---

### Task 1: Add the client-neutral scene contracts

**Files:**
- Create: `src/core/domain/scene_operations.py`
- Create: `src/core/ports/scene_operations_port.py`
- Create: `tests/unit/core/test_scene_operation_contracts.py`
- Create: `tests/unit/core/test_mcp_layer_boundaries.py`

**Interfaces:**
- Produces: `ObjectType`, `Vector3`, `ColorRGBA`, `CreateObjectSpec`, `ModifyObjectSpec`, `MaterialSpec`, `SceneObjectSummary`, `SceneSummary`, `ObjectDetails`, `OperationReceipt`, `ViewportImage`, `BlenderStatus`.
- Produces: `SceneQueryPort` and `SceneCommandPort` Protocols used by the application service and MCP adapter.

- [ ] **Step 1: Write failing value-object and Protocol tests**

```python
from dataclasses import FrozenInstanceError

import pytest

from src.core.domain.scene_operations import CreateObjectSpec, ObjectType, Vector3
from src.core.ports.scene_operations_port import SceneCommandPort, SceneQueryPort


def test_scene_operation_values_are_immutable() -> None:
    spec = CreateObjectSpec(object_type=ObjectType.MESH, name="Cube", location=Vector3(1, 2, 3))
    with pytest.raises(FrozenInstanceError):
        spec.name = "Changed"  # type: ignore[misc]


def test_scene_ports_are_runtime_checkable() -> None:
    class BothPorts:
        async def status(self): return None
        async def get_scene_info(self): return None
        async def get_object_info(self, name): return None
        async def get_viewport_screenshot(self, max_size=800): return None
        async def create_object(self, spec): return None
        async def modify_object(self, spec): return None
        async def delete_object(self, name): return None
        async def apply_material(self, spec): return None

    service = BothPorts()
    assert isinstance(service, SceneQueryPort)
    assert isinstance(service, SceneCommandPort)
```

- [ ] **Step 2: Run the focused test and verify the missing-module failure**

Run: `~/miniconda3/envs/blender-mcp/bin/python -m pytest tests/unit/core/test_scene_operation_contracts.py -q --no-cov`

Expected: FAIL during collection with `ModuleNotFoundError: src.core.domain.scene_operations`.

- [ ] **Step 3: Implement pure immutable domain values**

```python
# src/core/domain/scene_operations.py
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class ObjectType(StrEnum):
    MESH = "MESH"
    CURVE = "CURVE"
    LIGHT = "LIGHT"
    CAMERA = "CAMERA"


@dataclass(frozen=True, slots=True)
class Vector3:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def as_list(self) -> list[float]:
        return [self.x, self.y, self.z]


@dataclass(frozen=True, slots=True)
class ColorRGBA:
    red: float
    green: float
    blue: float
    alpha: float = 1.0

    def as_list(self) -> list[float]:
        return [self.red, self.green, self.blue, self.alpha]


@dataclass(frozen=True, slots=True)
class CreateObjectSpec:
    object_type: ObjectType
    name: str | None = None
    location: Vector3 = Vector3()
    scale: Vector3 = Vector3(1.0, 1.0, 1.0)


@dataclass(frozen=True, slots=True)
class ModifyObjectSpec:
    name: str
    location: Vector3 | None = None
    rotation: Vector3 | None = None
    scale: Vector3 | None = None
    visible: bool | None = None


@dataclass(frozen=True, slots=True)
class MaterialSpec:
    object_name: str
    material_name: str
    color: ColorRGBA | None = None
    metallic: float | None = None
    roughness: float | None = None


@dataclass(frozen=True, slots=True)
class SceneObjectSummary:
    name: str
    object_type: str
    location: Vector3


@dataclass(frozen=True, slots=True)
class SceneSummary:
    name: str
    object_count: int
    materials_count: int
    objects: tuple[SceneObjectSummary, ...]


@dataclass(frozen=True, slots=True)
class ObjectDetails:
    name: str
    object_type: str
    location: Vector3
    rotation: Vector3
    scale: Vector3
    visible: bool
    materials: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class OperationReceipt:
    operation: str
    object_name: str
    message: str


@dataclass(frozen=True, slots=True)
class ViewportImage:
    png_bytes: bytes
    width: int
    height: int


@dataclass(frozen=True, slots=True)
class BlenderStatus:
    connected: bool
    endpoint: str = "Blender addon socket"
```

- [ ] **Step 4: Implement split incoming ports**

```python
# src/core/ports/scene_operations_port.py
from __future__ import annotations

from typing import Protocol, runtime_checkable

from src.core.domain.scene_operations import (
    BlenderStatus, CreateObjectSpec, MaterialSpec, ModifyObjectSpec,
    ObjectDetails, OperationReceipt, SceneSummary, ViewportImage,
)


@runtime_checkable
class SceneQueryPort(Protocol):
    async def status(self) -> BlenderStatus: ...
    async def get_scene_info(self) -> SceneSummary: ...
    async def get_object_info(self, name: str) -> ObjectDetails: ...
    async def get_viewport_screenshot(self, max_size: int = 800) -> ViewportImage: ...


@runtime_checkable
class SceneCommandPort(Protocol):
    async def create_object(self, spec: CreateObjectSpec) -> OperationReceipt: ...
    async def modify_object(self, spec: ModifyObjectSpec) -> OperationReceipt: ...
    async def delete_object(self, name: str) -> OperationReceipt: ...
    async def apply_material(self, spec: MaterialSpec) -> OperationReceipt: ...
```

- [ ] **Step 5: Add a dependency-direction sentinel**

```python
# tests/unit/core/test_mcp_layer_boundaries.py
import ast
from pathlib import Path

import pytest


FORBIDDEN = {"fastapi", "fastmcp", "starlette", "httpx", "mcp"}
PURE_DOMAIN_FORBIDDEN = FORBIDDEN | {"pydantic", "yaml", "requests", "src"}


def forbidden_imports(path: Path, forbidden: set[str]) -> list[str]:
    tree = ast.parse(path.read_text(), filename=str(path))
    violations: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module]
        else:
            names = []
        for name in names:
            root = name.split(".", 1)[0]
            if root in forbidden:
                violations.append(f"{path}:{node.lineno}:{name}")
    return violations


def test_core_does_not_import_mcp_or_http_frameworks() -> None:
    violations: list[str] = []
    for path in Path("src/core").rglob("*.py"):
        violations.extend(forbidden_imports(path, FORBIDDEN))
    assert violations == []


def test_new_scene_domain_values_are_stdlib_only() -> None:
    path = Path("src/core/domain/scene_operations.py")
    violations = forbidden_imports(path, PURE_DOMAIN_FORBIDDEN)
    assert violations == []


@pytest.mark.parametrize(
    "source",
    ["import fastmcp\n", "from pydantic import BaseModel\n", "from src.adapters.mcp import client\n"],
)
def test_import_sentinel_negative_fixture_fires(tmp_path: Path, source: str) -> None:
    bad_module = tmp_path / "bad_dependency.py"
    bad_module.write_text(source)
    assert forbidden_imports(bad_module, PURE_DOMAIN_FORBIDDEN) != []
```

Run the negative-fixture test once with `assert ... == []` and record the observed
failure before restoring the assertion above. This is required evidence that the
guard fires; merely committing the scanner is insufficient.

- [ ] **Step 6: Run tests and commit**

Run: `~/miniconda3/envs/blender-mcp/bin/python -m pytest tests/unit/core/test_scene_operation_contracts.py tests/unit/core/test_mcp_layer_boundaries.py -q --no-cov`

Expected: PASS.

```bash
git add src/core/domain/scene_operations.py src/core/ports/scene_operations_port.py tests/unit/core/test_scene_operation_contracts.py tests/unit/core/test_mcp_layer_boundaries.py
git commit -m "feat: define client-neutral scene operation ports"
```

---
