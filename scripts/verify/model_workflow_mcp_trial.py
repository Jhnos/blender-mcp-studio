"""Real public-MCP driver; stops for LLM review, never synthesizes acceptance.

Prepare requires an already researched input. --tool only delivers a named public
MCP call, retaining returned PNGs and protocol receipts; no direct Blender socket.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import sys
from pathlib import Path
from typing import Any

from fastmcp import Client


async def run(args: argparse.Namespace) -> None:
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    async with Client(args.endpoint, timeout=300) as client:

        async def call(name: str, payload: dict[str, Any], label: str) -> dict[str, Any]:
            result = await client.call_tool(name, payload, raise_on_error=False)
            path = output / (label + ".json")
            if path.exists():
                raise RuntimeError("receipt already exists; use a fresh output directory")
            path.write_text(
                json.dumps(
                    {
                        "content": [c.model_dump(mode="json") for c in result.content],
                        "is_error": result.is_error,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            if result.is_error:
                return {"error": [c.text for c in result.content if c.type == "text"]}
            for i, item in enumerate(result.content):
                if item.type == "image":
                    (output / f"{label}-{i}.png").write_bytes(base64.b64decode(item.data))
            if isinstance(result.data, dict):  # narrow-ok: reconstruct JSON object below
                return json.loads(json.dumps(result.data))  # type: ignore[no-any-return]
            return json.loads(next(c.text for c in result.content if c.type == "text"))  # type: ignore[no-any-return]

        if args.tool:
            result = await call(args.tool, json.loads(Path(args.arguments).read_text()), "call")
            (output / "state.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))
            print(
                json.dumps(
                    {k: result.get(k) for k in ("workflow_id", "revision", "stage", "error")},
                    ensure_ascii=False,
                )
            )
            return
        data = json.loads(Path(args.input).read_text())
        state = await call(
            "start_model_workflow", {k: data[k] for k in ("recipe", "brief")}, "01-start"
        )
        ident = state["workflow_id"]
        (output / "workflow-id.txt").write_text(ident)

        async def reject(name: str, payload: dict[str, Any], label: str) -> None:
            result = await call(name, payload, label)
            if "error" not in result:
                raise RuntimeError("negative control unexpectedly accepted: " + label)

        await reject(
            "build_model_candidate",
            {"workflow_id": ident, "expected_revision": 0},
            "02-no-research-blocked",
        )
        state = await call(
            "record_model_research",
            {"workflow_id": ident, "expected_revision": 0, "sources": data["sources"]},
            "03-research",
        )
        incomplete = {
            **data["basis"],
            "facts": [f for f in data["basis"]["facts"] if f["name"] != "bearing_width_mm"],
        }
        await reject(
            "record_model_basis",
            {"workflow_id": ident, "expected_revision": state["revision"], "basis": incomplete},
            "04-missing-width-blocked",
        )
        state = await call(
            "record_model_basis",
            {"workflow_id": ident, "expected_revision": state["revision"], "basis": data["basis"]},
            "05-basis",
        )
        await reject(
            "build_model_candidate",
            {"workflow_id": ident, "expected_revision": 0},
            "06-stale-revision-blocked",
        )
        state = await call(
            "build_model_candidate",
            {"workflow_id": ident, "expected_revision": state["revision"]},
            "07-build",
        )
        if state.get("stage") != "part_review":
            raise RuntimeError("build did not reach unaccepted part review; inspect receipts")
        await reject(
            "get_model_evidence",
            {
                "workflow_id": ident,
                "expected_revision": state["revision"],
                "stage": "static",
                "context_id": "premature-static",
            },
            "08-static-blocked",
        )
        state = await call(
            "get_model_evidence",
            {
                "workflow_id": ident,
                "expected_revision": state["revision"],
                "stage": "part",
                "context_id": "primary-part",
            },
            "09-part-evidence",
        )
        (output / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2))
        print(
            json.dumps(
                {k: state[k] for k in ("workflow_id", "revision", "stage", "artifact")},
                ensure_ascii=False,
            )
        )
        print("STOP: primary and independent LLMs must inspect actual same-capture evidence.")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--endpoint", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--input", default="docs/verification/model-workflow-pilot/trial-input.json")
    p.add_argument("--tool")
    p.add_argument("--arguments")
    args = p.parse_args()
    if args.tool and not args.arguments:
        p.error("--tool requires --arguments")
    asyncio.run(run(args))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    main()
