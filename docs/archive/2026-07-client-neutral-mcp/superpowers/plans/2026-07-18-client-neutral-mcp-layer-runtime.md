# Runtime composition and Streamable HTTP

[回目錄](2026-07-18-client-neutral-mcp-layer.md)

### Task 4: Compose one runtime and mount Streamable HTTP

**Files:**
- Create: `api/runtime.py`
- Modify: `api/main.py`
- Modify: `api/routers/scene.py`
- Modify: `api/require_identity.py`
- Test: `tests/e2e/test_mcp_streamable_http.py`
- Test: `tests/e2e/test_require_identity.py`

**Interfaces:**
- Consumes: `create_mcp_server`, `SceneOperationsService`, and existing adapter factories.
- Produces: internal endpoint `http://127.0.0.1:19505/mcp` and a single shared runtime instance.

- [ ] **Step 1: Write a failing shared-runtime test**

```python
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from api.main import create_app
from api.runtime import AppRuntime
from src.core.domain.command import Command
from src.core.ports.blender_port import BlenderPort
from src.core.ports.mcp_port import ToolResult
from src.core.use_cases.scene_operations import SceneOperationsService


class CountingBlender(BlenderPort):
    def __init__(self) -> None:
        self.connect_calls = 0
        self.disconnect_calls = 0
    async def connect(self) -> None: self.connect_calls += 1
    async def disconnect(self) -> None: self.disconnect_calls += 1
    async def is_connected(self) -> bool: return True
    async def get_scene_info(self) -> dict[str, object]:
        return {"name": "Scene", "object_count": 0, "materials_count": 0, "objects": []}
    async def execute(self, command: Command) -> ToolResult: return ToolResult(True, "ok")
    async def call_tool(self, tool_name: str, arguments: dict[str, object]) -> ToolResult:
        return ToolResult(False, None, "unused by initialize test")


def make_fake_runtime() -> AppRuntime:
    blender = CountingBlender()
    marker = MagicMock()
    return AppRuntime(
        blender=blender, scene_operations=SceneOperationsService(blender),
        event_bus=marker, adapter_factory=marker, sandbox=marker, sanitizer=marker,
        vision=None, prompt_builder=marker, session_store=marker, snapshot_store=marker,
        polyhaven=marker, text3d=None,
    )


def test_rest_and_mcp_share_one_blender_connection() -> None:
    runtime = make_fake_runtime()
    app = create_app(runtime=runtime, require_identity=False)
    with TestClient(app) as client:
        assert client.get("/api/health").status_code == 200
        response = client.post("/mcp", headers={"accept": "application/json, text/event-stream"}, json={
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "contract-test", "version": "1"}},
        })
        assert response.status_code == 200
    assert runtime.blender.connect_calls == 1
    assert runtime.blender.disconnect_calls == 1
```

- [ ] **Step 2: Introduce the composition-root runtime**

```python
# api/runtime.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from src.core.ports.adapter_factory_port import AdapterFactoryPort
from src.core.ports.blender_port import BlenderPort
from src.core.ports.code_sandbox_port import CodeSandboxPort
from src.core.ports.event_bus_port import EventBusPort
from src.core.ports.input_sanitizer_port import InputSanitizerPort
from src.core.ports.polyhaven_port import PolyHavenPort
from src.core.ports.prompt_builder_port import PromptBuilderPort
from src.core.ports.session_store_port import SessionStorePort
from src.core.ports.snapshot_store_port import SnapshotStorePort
from src.core.ports.text3d_port import Text3DGenerationPort
from src.core.ports.vision_port import VisionPort
from src.core.use_cases.scene_operations import SceneOperationsService


@dataclass(frozen=True, slots=True)
class AppRuntime:
    blender: BlenderPort
    scene_operations: SceneOperationsService
    event_bus: EventBusPort
    adapter_factory: AdapterFactoryPort
    sandbox: CodeSandboxPort
    sanitizer: InputSanitizerPort
    vision: VisionPort | None
    prompt_builder: PromptBuilderPort
    session_store: SessionStorePort
    snapshot_store: SnapshotStorePort
    polyhaven: PolyHavenPort
    text3d: Text3DGenerationPort | None


def build_runtime(env_file: Path | None = None) -> AppRuntime:
    from src.adapters.events.in_memory_event_bus import InMemoryEventBus
    from src.adapters.factory.concrete_adapter_factory import ConcreteAdapterFactory
    from src.adapters.mcp.factory import build_blender_adapter
    from src.adapters.polyhaven.polyhaven_adapter import PolyHavenAdapter
    from src.adapters.prompt.blender_context_prompt_builder import BlenderContextPromptBuilder
    from src.adapters.security.blender_code_sandbox import BlenderCodeSandbox
    from src.adapters.security.prompt_injection_sanitizer import PromptInjectionSanitizer
    from src.adapters.session.sqlite_session_store import SQLiteSessionStore
    from src.adapters.snapshot.sqlite_snapshot_store import SQLiteSnapshotStore
    from src.adapters.text3d.hunyuan3d_adapter import build_text3d_adapter
    from src.adapters.vision.factory import build_vision_adapter
    from src.infrastructure.env_loader import load_env

    load_env(env_file)
    sandbox = BlenderCodeSandbox()
    blender = build_blender_adapter(sandbox=sandbox)
    return AppRuntime(
        blender=blender, scene_operations=SceneOperationsService(blender),
        event_bus=InMemoryEventBus(), adapter_factory=ConcreteAdapterFactory(), sandbox=sandbox,
        sanitizer=PromptInjectionSanitizer(), vision=build_vision_adapter(),
        prompt_builder=BlenderContextPromptBuilder(), session_store=SQLiteSessionStore(),
        snapshot_store=SQLiteSnapshotStore(), polyhaven=PolyHavenAdapter(), text3d=build_text3d_adapter(),
    )
```

- [ ] **Step 3: Refactor `create_app` to accept and share `AppRuntime`**

In `api/main.py`, preserve existing `cors_origins`, `env_file`, and `require_identity` parameters and add `runtime: AppRuntime | None = None`. Build the runtime once, assign it to `app.state.runtime`, keep compatibility aliases such as `app.state.blender`, and have `_lifespan` connect/disconnect only `runtime.blender`.

Replace the current `contextlib.suppress(Exception)` around Blender connection with an explicit `except BlenderConnectionError as exc: logger.warning(...)`. The API may start while Blender is offline, but the degraded state must appear in logs and through `blender_status`; unexpected exception types must still fail startup.

```python
runtime = runtime or build_runtime(env_file)
mcp = create_mcp_server(runtime.scene_operations, runtime.scene_operations)
allowed_origins = origins
allowed_host_set = {"127.0.0.1", "localhost"}
for origin in origins:
    hostname = urlparse(origin).hostname
    if hostname is not None:
        allowed_host_set.add(hostname)
mcp_app = mcp.http_app(
    path="/", stateless_http=True,
    allowed_hosts=sorted(allowed_host_set),
    allowed_origins=allowed_origins,
)
lifespan = combine_lifespans(_lifespan, mcp_app.lifespan)
app = FastAPI(title="Blender MCP Studio API", version="0.1.0", lifespan=lifespan)
app.state.runtime = runtime
app.state.blender = runtime.blender
app.state.scene_operations = runtime.scene_operations
app.mount("/mcp", mcp_app)
```

Use imports from `urllib.parse`, `fastmcp.utilities.lifespan`, `api.runtime`, and `src.adapters.mcp_server`. Keep the mount protected by `RequireTailnetIdentity`; do not add `/mcp` to `_EXEMPT_PATHS`.

- [ ] **Step 4: Rewire overlapping REST operations to the same service**

Update `/api/scene`, `/api/object/{name}` modification/deletion, and preview code to call `request.app.state.scene_operations`. Convert `SceneOperationError` to actionable `HTTPException` responses. Do not keep duplicate inline `bpy` for operations the service now owns.

```python
@router.delete("/object/{name}")
async def delete_object(name: str, request: Request) -> dict[str, object]:
    try:
        receipt = await request.app.state.scene_operations.delete_object(name)
    except SceneOperationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"deleted": True, "name": receipt.object_name, "message": receipt.message}
```

For rename/select, retain the existing REST-only implementation because neither operation is in the version-one MCP contract. Split visibility updates so `visible` uses `modify_object`, while rename/select continues through the existing helper.

- [ ] **Step 5: Add identity and protocol tests**

Tests must assert:

```python
def test_mcp_requires_tailnet_identity() -> None:
    app = create_app(runtime=make_fake_runtime(), require_identity=True)
    request = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}
    }}
    with TestClient(app) as client:
        assert client.post("/mcp", json=request).status_code == 401
        assert client.post("/mcp", json=request, headers={"x-mes-identity": "tester@example.com", "accept": "application/json, text/event-stream"}).status_code == 200
```

Also assert an unsupported `MCP-Protocol-Version` receives HTTP 400, invalid `Origin` is rejected, and `/api/health` remains the only unauthenticated HTTP path.

- [ ] **Step 6: Run API/MCP regression tests and commit**

Run: `~/miniconda3/envs/blender-mcp/bin/python -m pytest tests/e2e/test_mcp_streamable_http.py tests/e2e/test_require_identity.py tests/unit/adapters/test_scene_graph.py -q --no-cov`

Expected: PASS.

```bash
git add api/runtime.py api/main.py api/routers/scene.py api/require_identity.py tests/e2e/test_mcp_streamable_http.py tests/e2e/test_require_identity.py
git commit -m "feat: mount shared Streamable HTTP MCP endpoint"
```

---
