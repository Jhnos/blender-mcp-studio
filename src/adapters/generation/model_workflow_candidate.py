"""Closed registered static recipe, over the runtime's existing port/lease/journal."""

from __future__ import annotations

import asyncio
import hashlib
import json
import math
import re
import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Any

from src.adapters.artifacts.native_execution import NativeExecutionJournal
from src.adapters.artifacts.native_source import read_source_asset
from src.adapters.generation.native_runner import NativeRunner
from src.adapters.security.request_script_authority import RequestScriptAuthority
from src.core.domain.command import Command
from src.core.domain.model_workflow import ModelArtifact, ModelBasis, ModelWorkflowError
from src.core.domain.native_revision import SourceArtifact
from src.core.ports.blender_port import BlenderPort
from src.core.use_cases.blender_lease import BlenderLease, run_to_completion
from src.verification.generator_imports import module_file_for, reload_modules_for
from src.verification.mesh_integrity import require_triangle_surface

ROOT = Path(__file__).resolve().parents[3]


class NativeModelCandidate:
    def __init__(
        self,
        blender: BlenderPort,
        lease: BlenderLease,
        authority: RequestScriptAuthority,
        runs_dir: Path,
    ) -> None:
        self._blender, self._lease, self._authority, self._runs = (
            blender,
            lease,
            authority,
            runs_dir,
        )

    def _directory(self, run_id: str) -> Path:
        if re.fullmatch(r"[0-9a-f]{32}", run_id) is None:
            raise ModelWorkflowError("invalid artifact id")
        p = self._runs / run_id / "native-execution"
        if any(x.is_symlink() for x in (p, *p.parents)):
            raise ModelWorkflowError("workflow artifacts cannot be symlinked")
        return p

    async def build(self, basis: ModelBasis, workflow_id: str) -> ModelArtifact:
        return await run_to_completion(self._build(basis, workflow_id))

    async def _parameters(self, basis: ModelBasis) -> dict[str, Any]:
        return {f.name: f.value_mm for f in basis.facts}

    async def _build(self, basis: ModelBasis, ident: str) -> ModelArtifact:
        async with self._lease.hold("model-workflow"):
            folder = self._directory(ident)
            values = await self._parameters(basis)
            source_sha = hashlib.sha256(
                json.dumps(asdict(basis), sort_keys=True).encode()
            ).hexdigest()
            script = ROOT / "scripts/model_workflow_execution.py"
            modules = reload_modules_for(ROOT, script)
            files = {
                p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [script, *(module_file_for(ROOT, n) for n in modules)]
            }
            body = f"""import sys, importlib, hashlib
from pathlib import Path
root=Path({str(ROOT)!r})
for rel, expected in {files!r}.items():
    if hashlib.sha256((root/rel).read_bytes()).hexdigest()!=expected:
        raise RuntimeError('model workflow dependency changed')
sys.path.insert(0,str(root))
for name in {modules!r}:
    if name in sys.modules: importlib.reload(sys.modules[name])
execute = importlib.reload(importlib.import_module("scripts.model_workflow_execution")).execute
execute({str(folder)!r}, {values!r}, {source_sha!r}, _native_program_sha256)
"""
            journal = NativeExecutionJournal(folder)
            journal.reserve(uuid.uuid4().hex, body, source_sha)
            code = NativeRunner.dispatch_program(body)
            try:
                with self._authority.scope(code, timeout=240.0):
                    await self._blender.execute(
                        Command(tool_name="execute_code", arguments={"code": code})
                    )
                deadline = asyncio.get_running_loop().time() + 240
                while journal.read_terminal() is None:
                    if asyncio.get_running_loop().time() > deadline:
                        raise ModelWorkflowError("native completion unconfirmed")
                    await asyncio.sleep(0.1)
                terminal = journal.acknowledge()
            except BaseException:
                # Includes disconnects and cancellation: an observation is not proof of restoration.
                self._lease.quarantine()
                raise
            if terminal["status"] != "completed":
                raise ModelWorkflowError(
                    "native candidate failed with restoration confirmed; inspect its private execution journal"
                )
            native = journal.artifact(terminal["output"], "candidate.blend", 512 * 1024 * 1024)
            evidence = journal.artifact(
                terminal["surfaces"], "changed-surfaces.json", 128 * 1024 * 1024
            )
            artifact = ModelArtifact(ident, native.sha256, evidence.sha256)
            await asyncio.to_thread(self._check_geometry, artifact, values)
            return artifact

    def _read(self, artifact: ModelArtifact) -> dict[str, Any]:
        folder = self._directory(artifact.run_id)
        journal = NativeExecutionJournal(folder)
        terminal = journal.read_terminal()
        if (
            terminal is None
            or terminal["restored"] is not True
            or terminal["status"] != "completed"
        ):
            raise ModelWorkflowError("native terminal/restoration is unproven")
        n = journal.artifact(terminal["output"], "candidate.blend", 512 * 1024 * 1024)
        e = journal.artifact(terminal["surfaces"], "changed-surfaces.json", 128 * 1024 * 1024)
        if n.sha256 != artifact.candidate_sha256 or e.sha256 != artifact.evidence_sha256:
            raise ModelWorkflowError("candidate fingerprint changed")
        data: dict[str, Any] = json.loads((folder / "changed-surfaces.json").read_text())
        if (
            data["candidate_sha256"] != n.sha256
            or not data["restored"]
            or data["state_before"] != data["state_after"]
        ):
            raise ModelWorkflowError("evidence source or restoration mismatch")
        return data

    def _check_geometry(self, artifact: ModelArtifact, values: dict[str, Any]) -> None:
        proof = self._read(artifact)
        if set(proof["surfaces"]) != {"holder", "bearing_reference"}:
            raise ModelWorkflowError("native part identity set changed")
        for surface in proof["surfaces"].values():
            require_triangle_surface(surface)
        holder = proof["surfaces"]["holder"]["vertices"]
        bearing = proof["surfaces"]["bearing_reference"]["vertices"]
        outer = max(p[0] for p in bearing) - min(p[0] for p in bearing)
        width = max(p[2] for p in bearing) - min(p[2] for p in bearing)
        if (
            abs(outer - values["bearing_outer_diameter_mm"]) > 1e-4
            or abs(width - values["bearing_width_mm"]) > 1e-4
        ):
            raise ModelWorkflowError("saved reference dimensions disagree with baseline")
        expected = (
            values["bearing_outer_diameter_mm"]
            + values["diametral_clearance_mm"]
            + 2 * values["wall_mm"]
        )
        if abs(max(p[0] for p in holder) - min(p[0] for p in holder) - expected) > 1e-4:
            raise ModelWorkflowError("saved holder envelope disagrees with baseline")

    @staticmethod
    def _dimensions(proof: dict[str, Any]) -> dict[str, float]:
        holder = proof["surfaces"]["holder"]["vertices"]
        bearing = proof["surfaces"]["bearing_reference"]["vertices"]
        hr = sorted({round(math.hypot(p[0], p[1]), 4) for p in holder})
        br = sorted({round(math.hypot(p[0], p[1]), 4) for p in bearing})
        hz = sorted({round(p[2], 4) for p in holder})
        bz = sorted({round(p[2], 4) for p in bearing})
        if len(hr) != 3 or len(br) != 2 or len(hz) != 3 or len(bz) != 2:
            raise ModelWorkflowError("saved recipe cross-section is not identifiable")
        return {
            "cavity_diameter_mm": 2 * hr[1],
            "holder_outer_diameter_mm": 2 * hr[2],
            "bearing_outer_diameter_mm": 2 * br[1],
            "bearing_bore_mm": 2 * br[0],
            "bearing_width_mm": bz[1] - bz[0],
            "holder_height_mm": hz[2] - hz[0],
            "floor_mm": hz[1] - hz[0],
            "wall_radial_mm": hr[2] - hr[1],
            "bottom_hole_diameter_mm": 2 * hr[0],
            "radial_vertex_clearance_mm": hr[1] - br[1],
            "seat_gap_mm": bz[0] - hz[1],
            "top_offset_mm": bz[1] - hz[2],
        }

    async def evidence(self, artifact: ModelArtifact) -> dict[str, object]:
        proof = await asyncio.to_thread(self._read, artifact)
        return {
            "measurements": self._dimensions(proof),
            **{
                k: proof[k]
                for k in [
                    "candidate_sha256",
                    "part_views",
                    "static_views",
                    "objects",
                    "scope",
                    "state_before",
                    "state_after",
                    "reference",
                ]
            },
        }

    async def image(self, artifact: ModelArtifact, name: str) -> bytes:
        return await asyncio.to_thread(self._image, artifact, name)

    def _image(self, artifact: ModelArtifact, name: str) -> bytes:
        proof = self._read(artifact)
        if name not in proof["views"] or re.fullmatch(r"(part|static)-[a-z]+", name) is None:
            raise ModelWorkflowError("unknown evidence view")
        view = proof["views"][name]
        p = self._directory(artifact.run_id) / view["path"]
        if p.relative_to(self._directory(artifact.run_id)).as_posix() != f"views/{name}.png":
            raise ModelWorkflowError("invalid evidence image identity")
        return read_source_asset(
            self._directory(artifact.run_id),
            SourceArtifact(view["path"], view["sha256"], p.stat().st_size),
            4 * 1024 * 1024,
        )
