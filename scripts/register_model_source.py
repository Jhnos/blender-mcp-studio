"""Operator-only immutable source registration; never opens Blender or qualifies geometry.

The normal MCP/REST workflow consumes the printed logical reference. Host input
paths are allowed only at this CLI boundary and must be in configured artifact roots.
"""

from __future__ import annotations

import argparse
import asyncio
import json
from dataclasses import asdict
from pathlib import Path

from pydantic import TypeAdapter

from src.adapters.artifacts.model_source_catalog import FileModelSourceCatalog
from src.adapters.artifacts.native_source import unique_native_object
from src.core.domain.model_source import ModelSourceDefinition
from src.core.domain.model_workflow import ModelWorkflowError
from src.infrastructure.tools_config import load_tools_config


async def register(native: Path, definition_file: Path) -> dict[str, object]:
    if any(p.is_symlink() for p in (definition_file, *definition_file.absolute().parents)):
        raise ModelWorkflowError("source definition must not be a symlink")
    with definition_file.open("rb") as handle:
        raw = handle.read(65537)
    if len(raw) > 65536:
        raise ModelWorkflowError("source definition exceeds its byte budget")
    # Reject duplicate keys before typed decoding; no silent last-key-wins declaration.
    json.loads(raw, object_pairs_hook=unique_native_object)
    definition = TypeAdapter(ModelSourceDefinition).validate_json(raw, strict=True)
    tools = load_tools_config()
    catalog = FileModelSourceCatalog(
        tools.design_runs_dir / "model-sources",
        approved_roots=tools.artifact_roots,
    )
    reference = await catalog.register(native, definition)
    return {
        "native_source": asdict(reference),
        "qualification": "file_identity_only_not_native_geometry_or_design_acceptance",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--definition", type=Path, required=True)
    args = parser.parse_args()
    print(
        json.dumps(
            asyncio.run(register(args.native, args.definition)),
            ensure_ascii=False,
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
