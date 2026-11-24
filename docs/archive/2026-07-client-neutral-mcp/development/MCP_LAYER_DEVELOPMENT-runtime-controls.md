# Concurrency, safety and delivery rules

[回目錄](MCP_LAYER_DEVELOPMENT.md)

## 12. Concurrency

Addon 可接受多 client thread，但本專案的命令順序仍以共享 `BlenderSocketClient._lock` serialize。MCP layer 不新增第二把 transport lock，避免 lock ordering 與 deadlock。

Concurrency contract：

- 每個 tool call 等待同一 socket lock。
- Response 必須回到發出 command 的 caller，不得交錯。
- Client cancellation 應取消等待中的 application coroutine；不得留下 temporary screenshot file。
- Long-running future tools 必須另做 progress/cancellation 設計，不能延長所有 tool timeout。

## 13. Security model

### 13.1 Trust boundaries

```mermaid
flowchart LR
    U["Untrusted MCP host input"] --> V["Schema validation"]
    V --> I["Tailnet identity gate"]
    I --> A["Application ports"]
    A --> S["Code sandbox / translation chokepoint"]
    S --> B["Blender addon"]
```

實際 HTTP middleware 次序可不同，但所有 boundary 都必須通過；任何一層都不能因另一層存在而省略。

### 13.2 Required controls

- `/mcp` 不在 anonymous exempt paths；只有 `/api/health` 可免 identity。
- Validate `Host` 與 browser `Origin`，防 DNS rebinding。
- Tailnet gateway 必須 strip spoofed identity header 後再注入可信任值。
- Tool catalog 不包含 arbitrary code execution。
- High-level command 仍通過 `BlenderMCPAdapter._dispatch` translation 與 sandbox。
- Error details masking 開啟；只有受控 `ToolError` message 回 client。
- Logs 不記錄 secrets、完整 auth header 或 binary image。

### 13.3 Threat-to-test mapping

| Threat | Required failing test |
|---|---|
| anonymous MCP caller | initialize returns 401 without trusted identity |
| spoofed/invalid Origin | request rejected before tool execution |
| arbitrary code tool accidentally exposed | exact catalog inequality |
| extra unexpected parameter | schema validation error; fake service call count remains zero |
| client name impersonation | catalog/policy remains identical |
| socket bypass | AST constructor/import sentinel |
| traceback disclosure | forced unexpected exception returns masked error |

## 14. Error taxonomy

| Layer | Error | Client behavior | Server behavior |
|---|---|---|---|
| MCP schema | invalid argument | MCP validation error with field path | no application call |
| Application | `SceneOperationError` | actionable MCP tool error | warning/info according to consequence |
| Blender gateway | `BlenderConnectionError` | “start Blender / addon 9876” | connected=false, warning |
| MCP protocol | unsupported version/header | HTTP 400 / protocol error | no tool call |
| Auth | missing identity | HTTP 401 | no MCP initialization |
| Unexpected defect | any other exception | masked generic error | error log with traceback/correlation id |

NO_SILENT_FALLBACK：

- Missing object 不是 success receipt。
- Bad raw JSON shape 不是 empty scene。
- Blender offline 不是 `status: ok, connected: true`。
- Screenshot failure 不是 placeholder PNG。

## 15. SOLID compliance

### 15.1 SRP

| Unit | One reason to change |
|---|---|
| domain values | scene vocabulary/invariants change |
| incoming ports | use-case capability contract changes |
| scene service | application orchestration changes |
| MCP schemas | wire validation changes |
| MCP server registry | public tool catalog/metadata changes |
| runtime | production assembly/lifecycle changes |
| stdio proxy | transport bridge changes |

Files over 350 lines進入 review zone；超過 550 lines 必須因 responsibility split 拆分，禁止刪註解或壓縮空行逃避。

### 15.2 OCP

目前九個 tools 仍以 dedicated registration 維持精確 schema 與 policy；只有 tool family 出現第二個真實 plugin/provider 時才引入 registry。

禁止以一個 `execute_action(action_id, params)` 取代窄工具來假裝 OCP，因為它破壞 schema、安全 annotation 與 read/write separation。

### 15.3 LSP

- Fake scene service 與 real service 跑相同 port contract tests。
- stdio proxy 與 HTTP endpoint 回同一 catalog/schema。
- 不允許 alternate implementation 對合法 input 增加限制，或把 error 改成 silent empty result。

### 15.4 ISP

`SceneQueryPort`、`SceneCommandPort` 與 `PrintReadinessQueryPort` 分開。Screenshot consumer 不依賴 delete；列印健檢 consumer 不依賴 scene mutation。

### 15.5 DIP

- MCP server factory接收 Protocol，不 import concrete scene/print service。
- Scene service接收 `BlenderPort`，不 build socket。
- Concrete construction只在 `api/runtime.py`。

## 16. Extension rules

新增 MCP tool 必須依序回答：

1. 這是 query 還是 command？
2. 是既有 bounded context 的 capability，還是新 context？
3. 是否已存在 application use case？若沒有，先建立 use case，不得把 business logic 寫在 decorator function。
4. 是否能用窄 schema 表達？若只能接 arbitrary code/path/body，拒絕設計。
5. 回傳是否有 immutable domain result？
6. Annotation、timeout、error 與 idempotency 是否真實？
7. 哪一個 RED test 先失敗？
8. 哪一個 real/integration oracle 能證明它真的做了事？

只有文件描述但沒有 exact-catalog test 的 tool 不存在；只有 class 定義但 production runtime 未 construct 的 service 也不存在。

## 17. Observability

每次 MCP call至少有：

- request/correlation id
- tool name
- duration
- success/error class
- clientInfo name（telemetry only）
- Blender connected state when failure relates to gateway

不得記錄：

- auth token / trusted identity header原文（可記 hash 或 redacted subject）
- full image base64
- arbitrary user prompt全文
- generated `bpy` code全文（除非 debug 且已 scrub）

Metrics MAY 後續加入；version one 不為單機服務預建 distributed tracing backend。

## 18. Code placement

```text
src/core/domain/scene_operations.py
src/core/ports/scene_operations_port.py
src/core/use_cases/scene_operations.py
src/adapters/mcp_server/__init__.py
src/adapters/mcp_server/schemas.py
src/adapters/mcp_server/server.py
api/runtime.py
api/main.py
scripts/run_mcp_stdio_proxy.py
scripts/verify/mcp_verify_real.py
```

Rules：

- Decorator只做 validation mapping、port call、result/error mapping。
- `bpy` 只留在 Blender addon/backend translation concern。
- Router不得複製 MCP tool behavior；兩者呼叫同一 application service。
- Test helper只在 tests；production class不得新增 test-only lifecycle method。

## 19. Definition of Done

永久決策、替代方案與status transition由 [MCP_LAYER_ADR.md](MCP_LAYER_ADR.md) 負責。只有下列全部成立，ADR-005 才能改為 Accepted：

- [x] Exact nine-tool catalog與 annotations contract通過。
- [ ] Domain/application layer-direction sentinel通過且曾用 negative fixture證明會紅。
- [ ] Assembly test證明 REST/MCP共用 instance且 connect/disconnect各一次。
- [ ] Identity、Origin、protocol version、masked error tests通過。
- [ ] Structured content、text fallback與 PNG image content通過真 MCP client test。
- [ ] stdio proxy與 HTTP endpoint catalog一致。
- [ ] `scripts/ci.sh`全綠。
- [ ] `scripts/ci.sh --real`以 MCP mutation + independent socket oracle全綠並清理 nonce。
- [ ] `rg`/AST exhaustive check證明 public MCP code沒有 `execute_code`、`bpy` 或 socket constructor。
- [ ] README、ARCHITECTURE、INTEGRATION、TECH_SPEC只在能力真的部署後改成現在式。

## 20. References

- [MCP transport specification 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- [MCP tool specification 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
- [FastMCP FastAPI integration](https://gofastmcp.com/integrations/fastapi)
- [FastMCP HTTP deployment and Origin protection](https://gofastmcp.com/deployment/http)
- [FastMCP proxy provider](https://gofastmcp.com/servers/providers/proxy)
- [Claude custom connector technical guidance](https://claude.com/docs/connectors/building)
