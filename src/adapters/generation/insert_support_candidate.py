"""Closed r12 support-nest registration. Geometry choices are explicit in the baseline."""

from __future__ import annotations

import math
from dataclasses import asdict
from pathlib import Path
from typing import Any

from src.adapters.artifacts.model_source_catalog import FileModelSourceCatalog
from src.adapters.generation.model_workflow_candidate import NativeModelCandidate
from src.adapters.security.request_script_authority import RequestScriptAuthority
from src.core.domain.model_workflow import ModelArtifact, ModelBasis, ModelWorkflowError
from src.core.ports.blender_port import BlenderPort
from src.core.use_cases.blender_lease import BlenderLease
from src.core.use_cases.model_recipe import RegisteredModelRecipe
from src.verification.insert_support import inspect_support_poses
from src.verification.mesh_integrity import bounded_sides, require_triangle_surface

PADS = {
    "cartridge": (((-30.5, -20.0), (-9.5, -20.0)), -0.4),
    "fixed-socket": (((5.0, -17.0),), 14.0),
}
DIMENSIONS = {"inner_mm": 2.4, "outer_mm": 4.7, "base_mm": 5.0, "rise_mm": 8.0, "margin_mm": 6.0}
# axis, actual host face, outward sign and tangent coordinate in the fixture frame (mm).
LOCATORS = {
    "cartridge": (
        (0, -36.0, -1, -20.0),
        (0, 10.1, 1, -28.0),
        (1, -11.0, 1, -28.0),
        (1, -29.0, -1, -28.0),
    ),
    "fixed-socket": (
        (0, -3.5, -1, -18.0),
        (0, 10.4, 1, -18.0),
        (1, -24.0, -1, 4.0),
        (1, -10.0, 1, 6.0),
    ),
}
MANIFEST = "bb8b78ed31bfa1021559a62aa2ed2cb3be82c88fdf1057fd45ebda5410beac04"


def validate(basis: ModelBasis, sources: list[dict[str, Any]]) -> None:
    ref = basis.native_source
    if (
        ref is None
        or ref.manifest_sha256 != MANIFEST
        or len(ref.roles) != 1
        or ref.roles[0] not in PADS
    ):
        raise ModelWorkflowError("one r12 host from the measured support manifest is required")
    if (
        len(basis.facts) != len(DIMENSIONS)
        or {f.name: f.value_mm for f in basis.facts} != DIMENSIONS
    ):
        raise ModelWorkflowError("support dimensions outside this prototype contract")
    ids = {s["source_id"] for s in sources}
    if any(
        f.source_id not in ids or f.classification != "design" or len(f.rationale.strip()) < 16
        for f in basis.facts
    ):
        raise ModelWorkflowError("support dimensions require a cited design rationale")
    if not basis.unknowns or not all(
        x.strip() for x in (*basis.unknowns, basis.intended_use, basis.material_status)
    ):
        raise ModelWorkflowError("material, use and unresolved physical qualification required")


class InsertSupportCandidate(NativeModelCandidate):
    def __init__(
        self,
        blender: BlenderPort,
        lease: BlenderLease,
        authority: RequestScriptAuthority,
        runs_dir: Path,
        catalog: FileModelSourceCatalog,
    ) -> None:
        super().__init__(blender, lease, authority, runs_dir)
        self.catalog = catalog

    def registration(self) -> RegisteredModelRecipe:
        return RegisteredModelRecipe(
            self,
            validate,
            ("integrity", "support_faces", "relief"),
            ("seating", "location", "tool_access"),
            "dst-r12-support/v4",
            self.catalog,
        )

    async def _parameters(self, basis: ModelBasis) -> dict[str, Any]:
        ref = basis.native_source
        if ref is None:
            raise ModelWorkflowError("support source missing")
        source = await self.catalog.resolve(ref)
        pads, plane = PADS[ref.roles[0]]
        return {
            **DIMENSIONS,
            "reference": asdict(ref),
            "definition": asdict(source.definition),
            "native_path": str(self.catalog.native_path(ref)),
            "pads": pads,
            "locators": LOCATORS[ref.roles[0]],
            "locator_height_mm": 18.0 if ref.roles[0] == "cartridge" else 21.0,
            "backing_plane_mm": plane,
        }

    def _check_geometry(self, artifact: ModelArtifact, values: dict[str, Any]) -> None:
        proof = self._read(artifact)
        if proof["reference"] != {
            **values["reference"],
            "roles": list(values["reference"]["roles"]),
        }:
            raise ModelWorkflowError("saved workpiece source changed")
        surfaces = proof["surfaces"]
        if set(surfaces) != {"insert_support", "workpiece"}:
            raise ModelWorkflowError("saved support roles changed")
        for surface in surfaces.values():
            require_triangle_surface(surface)
        # A skipped union leaves valid pads. Probe all four stops on the saved mesh.
        stop_queries = []
        for axis, plane, sign, along in values["locators"]:
            normal = plane + sign * 0.6
            z = values["locator_height_mm"] - 2
            stop_queries.append((normal, along, z) if axis == 0 else (along, normal, z))
        if bounded_sides(surfaces["insert_support"], stop_queries) != (1,) * len(stop_queries):
            raise ModelWorkflowError("saved locator material is missing")
        xy = [
            (cx + r * math.cos(i * math.tau / 144), cy + r * math.sin(i * math.tau / 144))
            for cx, cy in values["pads"]
            for r in (2.5, 3.5, 4.6)
            for i in range(144)
        ]
        for role, expected in (("insert_support", (1, -1)), ("workpiece", (-1, 1))):
            for z, side in zip((12.99, 13.01), expected, strict=True):
                if any(
                    v != side for v in bounded_sides(surfaces[role], [(x, y, z) for x, y in xy])
                ):
                    raise ModelWorkflowError("saved support contact probes disagree with baseline")

        failed = inspect_support_poses(proof)["failed"]
        if failed:
            raise ModelWorkflowError(f"saved workpiece fails static locator poses: {failed}")

    @staticmethod
    def _dimensions(proof: dict[str, Any]) -> dict[str, float]:
        fixture = proof["surfaces"]["insert_support"]["vertices"]
        host = proof["surfaces"]["workpiece"]["vertices"]
        levels = sorted({round(p[2], 3) for p in fixture})
        if len(levels) < 3 or levels[:3] != [0.0, 5.0, 13.0]:
            raise ModelWorkflowError("saved support profile changed")
        return {
            "base_mm": levels[1] - levels[0],
            "rise_mm": levels[2] - levels[1],
            "base_to_workpiece_gap_mm": min(p[2] for p in host) - levels[1],
        }
