"""Verify r12 locator controls on the saved native workflow evidence, in fixture mm."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.adapters.artifacts.native_execution import NativeExecutionJournal
from src.adapters.artifacts.native_source import read_source_asset
from src.verification.insert_support import inspect_support_poses


def verify(directory: Path) -> dict[str, object]:
    journal = NativeExecutionJournal(directory)
    terminal = journal.read_terminal()
    if not terminal or terminal["status"] != "completed" or terminal["restored"] is not True:
        raise ValueError("native capture is incomplete")
    digest = journal.artifact(terminal["output"], "candidate.blend", 512 * 1024**2).sha256
    receipt = journal.artifact(terminal["surfaces"], "changed-surfaces.json", 128 * 1024**2)
    evidence = json.loads(read_source_asset(directory, receipt, 128 * 1024**2))
    if (
        digest != evidence["candidate_sha256"]
        or not evidence["restored"]
        or evidence["state_before"] != evidence["state_after"]
    ):
        raise ValueError("candidate identity or original scene restoration mismatch")
    return {"candidate_sha256": digest, **inspect_support_poses(evidence)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    result = verify(parser.parse_args().directory)
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["failed"]))
