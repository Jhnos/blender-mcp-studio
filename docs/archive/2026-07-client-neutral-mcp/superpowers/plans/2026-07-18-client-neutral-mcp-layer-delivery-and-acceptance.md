# Delivery paths, verification and acceptance

[回目錄](2026-07-18-client-neutral-mcp-layer.md)

### Task 5: Expose the endpoint through `/blender` and add stdio compatibility

**Files:**
- Modify: `web/vite.config.ts`
- Create: `scripts/run_mcp_stdio_proxy.py`
- Create: `tests/unit/adapters/test_mcp_stdio_proxy.py`
- Modify: `deploy/launchd/README.md`

**Interfaces:**
- Produces: external Streamable HTTP URL `https://bearmacminimac-mini.tail56c751.ts.net/blender/mcp`.
- Produces: a stdio bridge configured only by `BLENDER_MCP_URL`; it forwards MCP and never imports the project Blender adapter.

- [ ] **Step 1: Add the Vite proxy before the `/blender/api` entry**

```typescript
'/blender/mcp': {
  target: 'http://localhost:19505',
  changeOrigin: false,
  rewrite: (path: string) => path.replace(/^\/blender/, ''),
},
```

The proxy must preserve `GET`, `POST`, `DELETE`, `Accept`, `MCP-Protocol-Version`, and `MCP-Session-Id`. Do not enable response buffering.

- [ ] **Step 2: Write and implement the stdio proxy**

```python
#!/usr/bin/env python3
from __future__ import annotations

import os
from fastmcp.server import create_proxy


DEFAULT_URL = "https://bearmacminimac-mini.tail56c751.ts.net/blender/mcp"


def main() -> None:
    url = os.environ.get("BLENDER_MCP_URL", DEFAULT_URL)
    proxy = create_proxy(url, name="blender-mcp-studio-stdio")
    proxy.run(transport="stdio")


if __name__ == "__main__":
    main()
```

The unit test monkeypatches `create_proxy`, calls `main()`, and asserts `run(transport="stdio")` and the chosen URL. Add a source inspection assertion that the script contains neither `9876` nor `BlenderMCPAdapter`.

- [ ] **Step 3: Build the frontend, run the proxy unit test, and commit**

Run: `cd web && npm run build`

Run: `~/miniconda3/envs/blender-mcp/bin/python -m pytest tests/unit/adapters/test_mcp_stdio_proxy.py -q --no-cov`

Expected: both PASS.

```bash
git add web/vite.config.ts scripts/run_mcp_stdio_proxy.py tests/unit/adapters/test_mcp_stdio_proxy.py deploy/launchd/README.md
git commit -m "feat: expose MCP route and stdio transport bridge"
```

---

### Task 6: Add discriminating protocol and safety verification

**Files:**
- Expand: `tests/unit/adapters/test_mcp_server.py`
- Expand: `tests/e2e/test_mcp_streamable_http.py`
- Modify: `scripts/ci.sh`

**Interfaces:**
- Verifies: tools/list schema quality, annotations, `structuredContent`, image content, error mapping, identity, origin, protocol negotiation, and one shared adapter instance.

- [ ] **Step 1: Add contract assertions for every tool**

The table-driven test must encode the exact policy:

```python
POLICY = {
    "blender_status": (True, False, True, False),
    "get_scene_info": (True, False, True, False),
    "get_object_info": (True, False, True, False),
    "get_viewport_screenshot": (True, False, True, False),
    "create_object": (False, False, False, False),
    "modify_object": (False, True, True, False),
    "delete_object": (False, True, False, False),
    "apply_material": (False, True, False, False),
}
```

For each listed tool, assert title exists, name length is at most 64, description is non-empty, and the four annotation flags equal the table. Assert `create_object`, `modify_object`, and `apply_material` schemas have `additionalProperties: false` after FastMCP schema generation.

- [ ] **Step 2: Test result content and recoverable errors**

Call `get_scene_info` and assert both `result.structured_content["name"]` and a text content block are present. Call `get_viewport_screenshot` and assert one image content block with MIME type `image/png`. Force `SceneOperationError("Object not found: Ghost")` and assert the tool result has `is_error=True` and the actionable message, not an HTTP 500 or traceback.

- [ ] **Step 3: Test client-name neutrality**

Parametrize initialize requests with `clientInfo.name` values `codex`, `claude-code`, `cursor`, `Visual Studio Code`, and `unknown-host`; assert identical capabilities and tool catalogs. This prevents client-name branching from entering production accidentally.

- [ ] **Step 4: Add MCP checks to the existing T2 gate**

Keep the single existing pytest invocation, because it already runs all `tests/unit` and `tests/e2e`. Add `src/adapters/mcp_server` and `api/runtime.py` to the existing ruff, format, mypy, and container-narrowing scopes by keeping them under the already-gated `src`/`api` roots. Add a comment beside T2 stating that the hermetic MCP tests exercise real MCP framing with fake Blender only.

- [ ] **Step 5: Run the full hermetic CI and commit**

Run: `scripts/ci.sh`

Expected: `CI PASSED — all hard gates green`; T3 explicitly skipped unless `--real` is supplied.

```bash
git add tests/unit/adapters/test_mcp_server.py tests/e2e/test_mcp_streamable_http.py scripts/ci.sh
git commit -m "test: gate MCP protocol and client neutrality"
```

---

### Task 7: Prove the real MCP-to-Blender path

**Files:**
- Create: `scripts/verify/mcp_verify_real.py`
- Modify: `scripts/ci.sh`
- Modify: `docs/verification/frontend-redesign/mcp-pipeline-verification-plan.md`

**Interfaces:**
- Interacts through: `https://bearmacminimac-mini.tail56c751.ts.net/blender/mcp` using Streamable HTTP.
- Independently observes through: raw addon socket `9876`, matching the existing real-verification doctrine.

- [ ] **Step 1: Implement a nonce-based real verifier**

The verifier must:

1. Exit with explicit `SKIP` and code 0 only when socket `9876` is not listening.
2. Generate `verify_mcp_<random>`.
3. Call MCP `create_object` with `MESH` and the nonce name.
4. Use a direct socket `execute_code` oracle to assert the object exists and has exactly eight vertices.
5. Call MCP `modify_object` with location `[1, 2, 3]`; use the oracle to assert those coordinates.
6. Call MCP `delete_object`; use the oracle to assert the nonce is gone.
7. Always remove remaining `verify_mcp_` objects in `finally`.
8. Print a compact evidence matrix and exit nonzero if any hypothesis fails.

Use `fastmcp.Client` for interaction and preserve the existing direct-socket JSON framing from `scripts/verify/mcp_verify_rest.py` for the oracle. Do not call REST scene/object endpoints in this verifier.

- [ ] **Step 2: Add the real MCP gate**

Inside the existing `if nc -z localhost 9876` T3 branch, run both discriminating checks:

```bash
_run hard "REST pipeline (nonce + independent oracle)" "$PY" scripts/verify/mcp_verify_rest.py
_run hard "MCP protocol (nonce + independent oracle)" "$PY" scripts/verify/mcp_verify_real.py
```

- [ ] **Step 3: Run hermetic CI, then real CI with Blender available**

Run: `scripts/ci.sh`

Expected: PASS with T3 skipped.

Run after starting Blender: `scripts/ci.sh --real`

Expected: PASS for both REST and MCP nonce/oracle gates; final oracle contains no `verify_mcp_` object.

- [ ] **Step 4: Commit**

```bash
git add scripts/verify/mcp_verify_real.py scripts/ci.sh docs/verification/frontend-redesign/mcp-pipeline-verification-plan.md
git commit -m "test: verify real MCP to Blender mutations"
```

---

### Task 8: Document client-neutral operation and ownership boundaries

**Files:**
- Create: `docs/MCP_CLIENTS.md`
- Modify: `README.md`
- Modify: `docs/ARCHITECTURE.md`
- Modify: `docs/INTEGRATION.md`
- Modify: `docs/TECH_SPEC.md`

**Interfaces:**
- Documents: one canonical HTTP URL, one optional stdio command, the eight-tool catalog, auth behavior, compatibility test method, and non-goals.

- [ ] **Step 1: Write the generic connection contract**

`docs/MCP_CLIENTS.md` must begin with:

```markdown
# MCP clients

Blender MCP Studio exposes standard MCP Streamable HTTP at:

`https://bearmacminimac-mini.tail56c751.ts.net/blender/mcp`

The server does not detect or special-case the MCP host. Any client that supports
MCP Streamable HTTP can use the URL while authenticated to the Tailnet.

For a client that only launches stdio servers, run:

`~/miniconda3/envs/blender-mcp/bin/python scripts/run_mcp_stdio_proxy.py`

The stdio process proxies the HTTP MCP endpoint; it does not open another Blender
socket and can coexist with the Web UI and REST API.
```

Add a table covering Streamable HTTP, stdio proxy, Tailnet requirement, screenshots, structured output, and destructive confirmations. Include generic JSON stdio configuration using the absolute Python/script paths and `BLENDER_MCP_URL`, plus separate host-specific examples clearly labeled as configuration examples rather than server requirements.

- [ ] **Step 2: Update architecture and integration diagrams**

Show MCP as an inbound adapter, `/blender/mcp` proxying to API `19505`, and the single shared `BlenderMCPAdapter`/socket. Replace any statement that the project merely offers an “MCP-style HTTP API” with the distinction between the REST API and standards-compliant MCP endpoint.

- [ ] **Step 3: Document security and explicit non-goals**

State that:

- `/mcp` is Tailnet-authenticated and is not exempt from identity middleware.
- Tool annotations are advisory UX hints, not authorization.
- `execute_code` is deliberately absent even though it exists internally.
- Public Internet distribution requires a separate OAuth 2.1/CIMD design and is not authorized by this implementation.
- Legacy SSE is not exposed.
- Client identity strings are used only for logs/telemetry and never authorization.

- [ ] **Step 4: Run documentation-sensitive gates and commit**

Run: `scripts/ci.sh`

Expected: PASS.

```bash
git add docs/MCP_CLIENTS.md README.md docs/ARCHITECTURE.md docs/INTEGRATION.md docs/TECH_SPEC.md
git commit -m "docs: describe client-neutral MCP integration"
```

---

## Acceptance criteria

- `tools/list` returns exactly the eight documented tools with stable schemas and annotations.
- A client calling `/blender/mcp` can initialize, list tools, read scene data, receive an image, create/modify/delete an object, and apply a material.
- The same catalog is returned for at least five different `clientInfo.name` values.
- `execute_code`, raw socket tools, arbitrary endpoints, and free-form action dispatch are absent.
- REST, WebSocket, and MCP share one `BlenderPort`; startup calls `connect()` once.
- Concurrent requests are serialized by the existing `BlenderSocketClient._lock` rather than by a new transport-specific lock.
- Missing Blender, invalid Blender response shapes, missing objects, invalid tool inputs, unsupported protocol versions, invalid origins, and missing Tailnet identity all fail visibly and actionably.
- `scripts/ci.sh` passes hermetically.
- `scripts/ci.sh --real` proves MCP mutation through an independent socket oracle and cleans up its nonce objects.
- Both the remote Streamable HTTP endpoint and stdio proxy are documented without making the server depend on any specific MCP host.

## Explicit follow-up boundary

A public multi-user connector is a separate product decision. It requires OAuth 2.1 authorization-server metadata/CIMD, per-user authorization, audit logging, rate limits, privacy documentation, and public hosting. None of those concerns should be pre-built into this Tailnet-only version; add them only when a real public-user requirement exists.

## Reference baseline

- MCP specification 2025-11-25: Streamable HTTP, lifecycle negotiation, tools, structured content, and tool annotations.
- FastMCP 3.4 documentation: FastAPI mounting, combined lifespans, host/origin protection, in-memory client testing, media helpers, structured output, and HTTP-to-stdio proxying.
- Claude connector documentation: Streamable HTTP preferred over legacy SSE, read/write separation, annotations, narrow descriptions, and real-client testing. These requirements are treated as compatibility quality gates, not as Claude-specific server behavior.
