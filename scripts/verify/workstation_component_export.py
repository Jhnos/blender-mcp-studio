"""Export EC78 rebuilt families and qualify reuse of the selected print package."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from collections.abc import Mapping
from dataclasses import asdict
from pathlib import Path

import trimesh

from scripts.verify.lab_station_render_preflight import selected_review_native
from scripts.verify.native_pipeline_checks import object_value
from scripts.verify.workstation_component_inventory import BOTH_ARM_PARENTS, DISK_PARENTS, digest
from src.adapters.artifacts.plate_project import PlateProject
from src.infrastructure.config_loader import load_selected_model_spec
from src.verification.artifact_files import binary_stl_surface
from src.verification.mesh_binding import (
    MeshFrameBinding,
    bind_axis_frame,
    require_same_oriented_surface,
)
from src.verification.mesh_integrity import parse_closed_surface

ROOT = Path(__file__).resolve().parents[2]
# Fixed registration recorded by the original EC78 link-to-STL qualification.
LINK_FRAME = MeshFrameBinding(
    ((0, 0, 1), (0, 1, 0), (-1, 0, 0)),
    (10.0000056065619, 9.999999897554517, 8.200006839993875),
    0,
)


def require_unchanged_surface(
    original: Mapping[str, object], candidate: Mapping[str, object]
) -> None:
    if original != candidate:
        raise ValueError("candidate local surface differs from the selected source")


def _capture(blender: Path, model: Path, evidence: Path) -> Mapping[str, object]:
    result = subprocess.run(
        [
            str(blender),
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            str(model),
            "--python-exit-code",
            "73",
            "--python",
            str(ROOT / "scripts/verify/workstation_component_rebuild.py"),
            "--",
            "capture-surfaces",
            str(evidence.parent),
            "--both-arms",
            "--with-keyed-disks",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    evidence.write_text(result.stdout + result.stderr)
    result.check_returncode()
    (row,) = (line[9:] for line in result.stdout.splitlines() if line.startswith("SURFACES:"))
    return object_value(json.loads(row))


def _registered(surface: Mapping[str, object], binding: MeshFrameBinding) -> dict[str, object]:
    points, faces = parse_closed_surface(surface)
    return {"vertices": binding.transform(points), "faces": faces}


def _binary(surface: Mapping[str, object]) -> bytes:
    points, faces = parse_closed_surface(surface)
    exported = trimesh.Trimesh(vertices=points, faces=faces, process=False).export(file_type="stl")
    if not isinstance(exported, bytes):
        raise ValueError("binary STL export did not return bytes")
    return exported


def qualify(blender: Path, candidate: Path, output: Path) -> None:
    source, source_sha = selected_review_native(ROOT)
    candidate_sha = digest(candidate)
    for name in ("reopen.json", "timeline-compare.json"):
        receipt = object_value(json.loads((candidate.parent / name).read_bytes()))
        if (
            receipt.get("source_sha256") != source_sha
            or receipt.get("candidate_sha256") != candidate_sha
        ):
            raise ValueError(f"{name} does not bind the selected source and candidate")
        if receipt.get("roles") != sorted(BOTH_ARM_PARENTS | DISK_PARENTS):
            raise ValueError(f"{name} does not cover both component families")
    if receipt.get("exact_match") is not True or receipt.get("sample_count") != 16681:
        raise ValueError("candidate lacks complete r4 timeline evidence")
    output.mkdir()
    a = _capture(blender, source, output / "source-readback.log")
    b = _capture(blender, candidate, output / "candidate-readback.log")
    if a["sha256"] != source_sha or b["sha256"] != candidate_sha:
        raise ValueError("Blender readback source fingerprint differs")
    reference, rebuilt = object_value(a["surfaces"]), object_value(b["surfaces"])
    roles = BOTH_ARM_PARENTS | DISK_PARENTS
    if reference.keys() != roles.keys() or rebuilt.keys() != roles.keys():
        raise ValueError("reopened role inventory differs")
    for name in roles:
        require_unchanged_surface(object_value(reference[name]), object_value(rebuilt[name]))

    spec = object_value(load_selected_model_spec(ROOT)["source"])
    manifest = object_value(json.loads((source.parent / "SHA256.json").read_bytes()))
    paths = sorted(source.parent.glob(str(spec["stl_glob"])))
    if len(paths) != 78 or len({path.stem for path in paths}) != len(paths):
        raise ValueError("selected EC78 STL inventory differs")
    project = source.parent / str(spec["project_3mf"])
    for path in [*paths, project]:
        if digest(path) != manifest.get(path.relative_to(source.parent).as_posix()):
            raise ValueError(f"selected file differs from manifest: {path.name}")
    stls = {path.stem: binary_stl_surface(path.read_bytes()) for path in paths}
    payload = project.read_bytes()
    plate = PlateProject(payload, tuple(sorted(stls)), max_bytes=len(payload))
    evidence = {}
    exports = output / "reexports"
    exports.mkdir()
    for prefix, family, fixed in (
        ("V89_LINK150__", BOTH_ARM_PARENTS, LINK_FRAME),
        ("V89_KEYED_DISK__", DISK_PARENTS, None),
    ):
        copies = {name: surface for name, surface in stls.items() if name.startswith(prefix)}
        if len(copies) != len(family):
            raise ValueError(f"selected part count differs for {prefix}")
        owner = next(iter(family))
        local = object_value(reference[owner])
        binding = fixed or bind_axis_frame(local, next(iter(copies.values())))
        registered = _registered(local, binding)
        maximum = max(
            require_same_oriented_surface(registered, surface) for surface in copies.values()
        )
        reference_stl = _binary(registered)
        if any(object_value(reference[name]) != local for name in family):
            raise ValueError(f"family roles do not share one local surface: {prefix}")
        candidate_stl = _binary(_registered(object_value(rebuilt[owner]), binding))
        if reference_stl != candidate_stl:
            raise ValueError(f"same-exporter bytes differ for {prefix}")
        emitted = binary_stl_surface(candidate_stl)
        roundtrip = require_same_oriented_surface(registered, emitted)
        try:
            direct_error = max(
                require_same_oriented_surface(surface, emitted) for surface in copies.values()
            )
        except ValueError as exc:
            direct_comparison: dict[str, object] = {"accepted": False, "reason": str(exc)}
        else:
            direct_comparison = {"accepted": True, "max_error_mm": direct_error}
        for name in copies:
            (exports / f"{name}.stl").write_bytes(candidate_stl)
        evidence[prefix] = {
            "roles": sorted(family),
            "registration": asdict(binding),
            "formal_max_error_mm": maximum,
            "float32_roundtrip_max_error_mm": roundtrip,
            "reexport_vs_formal_stl": direct_comparison,
            "same_exporter_bytes": True,
            "reexport_sha256": digest(exports / f"{next(iter(copies))}.stl"),
            "plate_bindings": plate.bind_originals(copies),
        }

    # Only reuse canonical bytes after exact native equivalence and registration pass.
    canonical = output / "canonical"
    canonical.mkdir()
    for path in [*paths, project]:
        destination = canonical / path.relative_to(source.parent)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
        if digest(destination) != manifest[path.relative_to(source.parent).as_posix()]:
            raise ValueError(f"canonical copy differs from selected source: {path.name}")
    offsets = plate.require_same_layout((canonical / project.name).read_bytes())
    (output / "export-qualification.json").write_text(
        json.dumps(
            {
                "source_sha256": source_sha,
                "candidate_sha256": candidate_sha,
                "families": evidence,
                "canonical_stl_count": len(stls),
                "canonical_3mf_sha256": digest(project),
                "canonical_layout_max_error_mm": max(offsets.values()),
                "canonical_layout_part_count": len(offsets),
                "slice_reused_byte_for_byte": True,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blender", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    qualify(args.blender.resolve(), args.candidate.resolve(), args.output.resolve())
