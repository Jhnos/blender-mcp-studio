# Incoming ports, tool catalog and transport

[回目錄](MCP_LAYER_DEVELOPMENT.md)

## 8. Incoming ports 與 CQS

### 8.1 `SceneQueryPort`

```python
@runtime_checkable
class SceneQueryPort(Protocol):
    async def status(self) -> BlenderStatus: ...
    async def get_scene_info(self) -> SceneSummary: ...
    async def get_object_info(self, name: str) -> ObjectDetails: ...
    async def get_viewport_screenshot(self, max_size: int = 800) -> ViewportImage: ...
```

Query 不得改變使用者可觀察的 Blender scene。Screenshot 可以使用並清除 temporary file，但不得留下 scene mutation 或永久檔案。

### 8.2 `SceneCommandPort`

```python
@runtime_checkable
class SceneCommandPort(Protocol):
    async def create_object(self, spec: CreateObjectSpec) -> OperationReceipt: ...
    async def modify_object(self, spec: ModifyObjectSpec) -> OperationReceipt: ...
    async def delete_object(self, name: str) -> OperationReceipt: ...
    async def apply_material(self, spec: MaterialSpec) -> OperationReceipt: ...
```

Query/command 分開是 ISP 與 CQS 的結構性保證：read-only consumer 不依賴 mutation methods；MCP annotations 能直接對應 port 類型。

### 8.3 `PrintReadinessQueryPort`

```python
class PrintReadinessQueryPort(Protocol):
    async def check(self, spec: PrintReadinessSpec) -> PrintReadinessReport: ...
```

REST 與 MCP 共用同一 `PrintReadinessService`，而 Blender inspection 由獨立 outgoing
`PrintReadinessPort.inspect(spec)` 實作；不把健檢塞入 scene command/query port。

### 8.4 LSP contract

任何 `SceneQueryPort` 或 `SceneCommandPort` substitute 必須跑同一組 contract tests。Fake 不可強化 precondition、改變 missing-object error 或回傳不同 shape。

## 9. Tool catalog contract

### 9.1 Exact catalog

`tools/list` 必須回傳且只回傳下表。Catalog 測試使用 set equality，不使用 subset assertion。

| Tool | Port | Timeout | readOnly | destructive | idempotent | openWorld |
|---|---|---:|---:|---:|---:|---:|
| `blender_status` | Query | 5s | true | false | true | false |
| `get_scene_info` | Query | 10s | true | false | true | false |
| `get_object_info` | Query | 10s | true | false | true | false |
| `get_viewport_screenshot` | Query | 30s | true | false | true | false |
| `check_print_readiness` | Print query | 30s | true | false | true | false |
| `create_object` | Command | 30s | false | false | false | false |
| `modify_object` | Command | 30s | false | true | true | false |
| `delete_object` | Command | 30s | false | true | false | false |
| `apply_material` | Command | 30s | false | true | false | false |

Annotations 是 host UX hint，不是 security boundary；每個 command 仍必須通過 identity gate、schema validation、application rule 與 Blender sandbox。

### 9.2 Input invariants

| Input | Constraint |
|---|---|
| object/material name | 1–63 characters |
| object type | `MESH`, `CURVE`, `LIGHT`, `CAMERA` |
| vector | exactly three finite numbers |
| color | exactly four numbers in `[0, 1]` |
| metallic/roughness | number in `[0, 1]` |
| viewport max size | integer in `[200, 1600]` |
| minimum wall thickness | finite number in `(0, 10]` mm |
| overhang angle | finite number in `[0, 90]` degrees |
| unknown fields | rejected, not silently ignored |

Schema validation 在 MCP adapter boundary 使用 Pydantic/FastMCP；domain value objects 不承擔 transport coercion。

### 9.3 Accurate descriptions

- `MESH` 的 backend behavior 是建立 cube，因此 description 必須說「cube mesh」，不得宣稱可建立任意 mesh primitive。
- `get_scene_info` 由 addon 限制最多十個 object summary，description 必須說明 truncation。
- `modify_object` 只設定提供的欄位；未提供欄位保持不變。
- `delete_object` 是永久 scene mutation，必須明確寫出。

### 9.4 Output contract

- Domain dataclass return type產生 `outputSchema` 與 `structuredContent`。
- FastMCP 同時產生 text content fallback，確保只讀 text block 的 host 仍可使用。
- Screenshot 回標準 `ImageContent`，MIME type 固定 `image/png`。
- Mutation 回 `OperationReceipt`，不得只回裸字串 `ok`。
- Error 使用 MCP tool error；不得把 traceback、HTML 500 page 或 raw exception object 回給 client。

## 10. Transport design

### 10.1 Streamable HTTP

依 [MCP 2025-11-25 transport specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) 使用 Streamable HTTP。Server framework 負責：

- initialize / initialized lifecycle。
- protocol version negotiation。
- `MCP-Protocol-Version` validation。
- JSON-RPC framing。
- Host／Origin protection。
- content/schema serialization。

Version one 使用 stateless HTTP，因為 tools 不依賴 sampling、elicitation 或跨 request session state。不得自行重寫 MCP lifecycle 或 session ID parser。

### 10.2 Existing FastAPI process

FastMCP ASGI app mount 在 `/mcp`，並與既有 FastAPI lifespan 組合。原因：

- 共用唯一 `BlenderPort` instance。
- 沿用既有 identity middleware、logging 與 process supervision。
- 避免第二個 process 搶 port `9876` 或形成另一套 sandbox policy。

### 10.3 stdio proxy

stdio compatibility 是 transport bridge，不是第二套 server：

```text
stdio-only host -> local FastMCP proxy -> /blender/mcp -> shared runtime -> BlenderPort
```

Proxy 只讀 `BLENDER_MCP_URL`；不得 import scene application service 或 Blender adapter。依 [FastMCP proxy provider](https://gofastmcp.com/servers/providers/proxy) 使用標準 feature forwarding。

### 10.4 No client branching

`clientInfo` MAY 用於 debug telemetry，但：

- MUST NOT 決定 authorization。
- MUST NOT 變更 tool catalog 或 schema。
- MUST NOT 變更 destructive annotation。
- MUST NOT 成為 `if client == "codex"` branch。

相同 initialize capabilities 下，五種 client name 的 catalog hash 必須相同。

## 11. Runtime ownership 與 lifecycle

`api/runtime.py` 是唯一 composition root，建立：

- one `BlenderPort`
- one `SceneOperationsService`
- existing LLM/session/snapshot/security adapters

FastAPI 與 MCP app 都取得同一 runtime reference。

### 11.1 Lifecycle invariants

| Invariant | Proof |
|---|---|
| API startup 最多呼叫一次 `blender.connect()` | assembly test counter = 1 |
| shutdown 呼叫一次 `blender.disconnect()` | assembly test counter = 1 |
| Blender offline 時 API 可啟動但必須 visible degradation | warning log + `blender_status.connected=false` |
| unexpected startup exception 不可被吞掉 | test asserts non-connection exception propagates |
| MCP app lifespan 有啟動 | initialize integration test；缺 lifespan 時此測試必須紅 |

禁止 `contextlib.suppress(Exception)` 包住全部 connection startup。只可明確處理預期的 `BlenderConnectionError`。
