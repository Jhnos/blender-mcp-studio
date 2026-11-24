# Scope, bounded contexts and domain model

[回目錄](MCP_LAYER_DEVELOPMENT.md)

# Client-neutral MCP layer 開發規範

> 狀態：Deployed；2026-07-19 擴充第九項唯讀列印健檢工具。完成條件見本文「Definition of Done」與 [MCP_LAYER_TDD.md](MCP_LAYER_TDD.md)。

## 1. 目的
Blender MCP Studio 需要一個真正符合 Model Context Protocol 的入口，讓任何相容 MCP host 都能控制 Blender，而不是只讓 Codex 使用，也不是把既有 REST API 換個名字叫 MCP。

這一層的目的只有三個：

1. 把穩定、窄化、可驗證的 Blender scene capability 暴露成 MCP tools。
2. 讓 MCP、REST、WebSocket 共用同一套 application service、security policy 與 Blender socket。
3. 隔離 MCP transport／SDK，使 domain 與 application logic 不知道呼叫者是 Codex、Claude、Cursor、VS Code 或其他 host。

## 2. 規範語言
- **MUST / MUST NOT**：違反時必須有測試、AST sentinel 或 CI gate 變紅。
- **SHOULD / SHOULD NOT**：可例外，但 PR 必須記錄理由與替代驗證。
- **MAY**：不影響契約的選項。
- 本文件說明「應該建成什麼」；逐檔實作順序由 [implementation plan](../superpowers/plans/2026-07-18-client-neutral-mcp-layer.md) 負責。

## 3. Scope

### 3.1 Version-one capability
公開工具固定為九個：

1. `blender_status`
2. `get_scene_info`
3. `get_object_info`
4. `get_viewport_screenshot`
5. `create_object`
6. `modify_object`
7. `delete_object`
8. `apply_material`
9. `check_print_readiness`

主要 transport 是 Streamable HTTP：

- API 內部：`http://127.0.0.1:19505/mcp`
- Tailnet 外部：`https://bearmacminimac-mini.tail56c751.ts.net/blender/mcp`
- stdio-only host：啟動本地 HTTP-to-stdio proxy，仍轉回上述 MCP HTTP endpoint。

### 3.2 Explicit non-goals

Version one 不包含：

- 公開 `execute_code`、自由格式 `bpy`、通用 `call_tool` 或 `execute_action`。
- 自動把全部 REST/OpenAPI endpoint 轉成 tools。
- legacy HTTP+SSE endpoint。
- 公網匿名服務、OAuth 2.1、公開 connector directory、多租戶授權。
- MCP resources、prompts、sampling、elicitation 或 MCP App widgets。
- Hunyuan3D、Poly Haven、snapshot、export、pipeline、undo/redo 的 MCP tools。
- 依據 `clientInfo.name` 改變工具、schema、權限或回傳。

這些不是預留的空殼。出現第二個真實需求前不得先建抽象；這是 YAGNI gate。

## 4. Ubiquitous language

| 名詞 | 唯一定義 |
|---|---|
| MCP host | 發起 MCP lifecycle、列出並呼叫 tools 的 client，例如 Codex 或 Claude；不是授權身分來源 |
| MCP inbound adapter | 把 MCP request 轉成 application port 呼叫的外層 adapter |
| Scene query | 不改變 Blender scene 的讀取操作 |
| Scene command | 會建立、修改或刪除 scene state 的操作 |
| Operation receipt | command 成功後的 immutable 結果，包含 operation、object name 與 message |
| Scene operations service | 實作 scene query/command use cases 的 application service |
| Blender gateway | 實作 `BlenderPort`、隔離 addon raw JSON／TCP／`bpy` 方言的 anti-corruption layer |
| Runtime | composition root 建立、持有並管理一次生命週期的 adapter/service 集合 |
| Oracle | 不經被測入口、用另一條觀測路徑取得的真值；真機測試使用 direct addon socket |
| Tool catalog | MCP client 經 `tools/list` 實際取得的公開工具集合，不是文件裡宣稱的集合 |

同一 bounded context 內不得用「MCP server」同時指 raw addon socket 與標準 MCP endpoint。本文稱前者為 **Blender addon socket**，後者為 **MCP endpoint**。

## 5. Bounded contexts 與 context map

### 5.1 MCP delivery context

責任：

- MCP lifecycle、Streamable HTTP、stdio proxy。
- tool name、description、input/output schema、annotations。
- MCP error 與 content blocks。
- Host／Origin transport protection。

不得擁有：

- Blender socket。
- `bpy` code generation。
- scene business decisions。
- Tailnet identity 的信任建立。

### 5.2 Scene operations application context

責任：

- 將 typed scene query/command 轉為 `BlenderPort` 呼叫。
- 將外部 raw result 窄化成 immutable domain value objects。
- 明確失敗，不把異常回覆變成 `{}`、`None` 或假成功。

不得擁有：

- FastMCP、FastAPI、HTTP、MCP content types。
- socket 或 `bpy` dialect。
- client-specific behavior。

### 5.3 Blender gateway context

責任：

- addon TCP protocol 與 connection lifecycle。
- high-level tool 到 backend-specific `execute_code` 的 translation。
- code sandbox、single dispatch chokepoint、concurrency lock。
- addon response decoding。

它是 anti-corruption layer：raw addon JSON 不得直接成為 MCP output schema 或 domain model。

### 5.4 Identity/gateway context

責任：

- Tailscale／MacHomeHub 建立可信任的 `x-mes-identity`。
- 移除 client spoofed identity header。
- reverse proxy `/blender/mcp` 到 API `/mcp`。

MCP layer 只消費已建立的 identity；不得把 unauthenticated `clientInfo` 當 authorization input。

### 5.5 Context map

```mermaid
flowchart LR
    Host["MCP host"] --> Delivery["MCP delivery context"]
    REST["REST / WebSocket"] --> App["Scene operations application context"]
    Delivery -->|"SceneQueryPort / SceneCommandPort"| App
    App -->|"BlenderPort"| Gateway["Blender gateway ACL"]
    Gateway -->|"TCP JSON :9876"| Addon["Blender addon"]
    Identity["Tailnet identity gateway"] -->|"trusted HTTP request"| Delivery
```

## 6. Hexagonal dependency rule

允許的 dependency direction：

```text
api / MCP delivery adapter
            |
            v
application use cases -> domain values
            |
            v
       output ports
            ^
            |
 Blender / storage adapters
```

### 6.1 Mechanical rules

| Rule | Mechanical enforcement |
|---|---|
| `src/core/**` 不得 import FastMCP、FastAPI、Starlette、MCP SDK 或 HTTP client | AST layer-direction sentinel |
| 新增的 `src/core/domain/scene_operations.py` 只可 import stdlib與同層domain | AST domain-purity sentinel |
| MCP adapter 不得 import `BlenderMCPAdapter` 或 `BlenderSocketClient` | AST forbidden-import test |
| MCP adapter 不得生成包含 `bpy` 的 code | AST/string sentinel scoped to `src/adapters/mcp_server/**` |
| Production socket constructor 只能由 Blender adapter/composition root 擁有 | AST constructor-exclusivity test |
| REST 與 MCP 必須取得同一個 `SceneOperationsService` 與 `BlenderPort` instance | assembly test with identity assertion and connect-count assertion |
| stdio proxy 不得連 `9876` | source sentinel plus proxy integration test |

如果無法指出「哪個 test 會紅」，就不得聲稱 dependency 已解耦。

### 6.2 Existing domain debt ratchet

既有 `src/core/domain/command.py`、`scene.py` 與 `session.py` 使用 Pydantic；本次不趁機重構不相關 domain，但也不得把這個既有例外擴散到新的 MCP scene values。

Domain-purity sentinel採 ratchet：

- 新檔 `scene_operations.py` 的 third-party import allowlist為空。
- 既有例外若建立全域allowlist，必須逐檔列出並在CI loud output；只可縮小。
- 既有檔移除third-party dependency後，stale allowlist entry必須讓test失敗，迫使刪除豁免。
- 禁止以「專案本來就用了Pydantic」作為新domain DTO繼續使用的理由。

## 7. DDD tactical model

### 7.1 Value objects

下列型別是 immutable value objects，使用 stdlib frozen dataclass，不使用 Pydantic：

- `Vector3`
- `ColorRGBA`
- `CreateObjectSpec`
- `ModifyObjectSpec`
- `MaterialSpec`
- `SceneObjectSummary`
- `SceneSummary`
- `ObjectDetails`
- `OperationReceipt`
- `ViewportImage`
- `BlenderStatus`

理由：它們沒有獨立 identity，以值相等；跨 application boundary 後不應被原地修改。

### 7.2 Entity / Aggregate decision

Version one 不新增 entity 或 repository：

- Blender scene 的 identity 與 transaction boundary 仍由 Blender 管理。
- MCP request 不持久化另一份 scene aggregate，避免兩個可編輯 SSOT。
- `SceneSummary` 是 query snapshot，不是第二個 scene aggregate root。

若未來需要離線 scene state、versioning 或 collaborative editing，必須另開 bounded-context/aggregate ADR；不得把 `SceneSummary` 偷偷變成 mutable cache。

### 7.3 Anti-corruption boundary

TCP JSON envelope、`status/result/message`等 addon wire shape只能存在於 Blender adapter。Adapter先重建為 `dict[str, object]`的normalized port result；application narrowing再把 `name/object_count/materials_count`等 scene semantics轉成domain values。任何未窄化mapping都不得進入domain value object。

必要欄位缺失、容器 shape 錯誤、vector 非三個數字時，MUST raise `SceneOperationError`。禁止：

```python
return raw if isinstance(raw, dict) else {}
```

也禁止把 third-party field bag 原樣回傳給 MCP client。
