"""Replay the frozen EC78 r4 cartridge-to-socket measurements, in millimetres."""

from __future__ import annotations

import gzip
import json
import math
from pathlib import Path

import numpy as np

from scripts.verify.lab_station_render_preflight import selected_review_native_sha256
from scripts.verify.workstation_wrist_modules import WRIST_MOUNTS
from src.verification.mesh_integrity import solid_overlap_volume

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/verification/lab-station/wrist-swap"
TRAVEL_MM = (0, 0.5, 1, 2, 4, 8, 16, 24, 32)


def cartridge_roles(parents: dict[str, str], root: str) -> list[str]:
    """Return all mesh descendants, including reference meshes nested under a probe."""
    if root not in parents:
        raise ValueError(f"missing cartridge root: {root}")
    roles = [root]
    for parent in roles:
        children = sorted(name for name, owner in parents.items() if owner == parent)
        if any(name in roles for name in children):
            raise ValueError("cyclic cartridge hierarchy")
        roles.extend(children)
    return roles


def verify_pair(roles: list[str], measured: dict[str, dict[float, float]]) -> None:
    if set(roles) != set(measured):
        raise ValueError(f"unexpected role coverage: {set(roles) ^ set(measured)}")
    for role, samples in measured.items():
        if set(samples) != set(TRAVEL_MM):
            raise ValueError(f"{role}: incomplete travel samples")
        for travel, volume in samples.items():
            if not math.isfinite(volume) or volume < 0:
                raise ValueError(f"{role}: invalid volume at {travel} mm")
            if role == roles[0] and travel in (0.5, 1, 2):
                if volume == 0:
                    raise ValueError(f"{role}: missing latch stop at {travel} mm")
            elif volume != 0:
                raise ValueError(f"{role}: unexpected overlap at {travel} mm")


def main() -> None:
    snapshot = json.loads(gzip.decompress((EVIDENCE / "frame-1.json.gz").read_bytes()))
    roster = json.loads((EVIDENCE / "source-roles.json").read_bytes())
    expected = selected_review_native_sha256(ROOT)
    if roster["formal_sha256"] != expected:
        raise ValueError("wrist role inventory differs from the selected source")
    if snapshot["native_sha256"] != expected or snapshot["frame"] != 1:
        raise ValueError("wrist evidence requires the selected native at frame 1")
    parts = snapshot["parts"]
    parents = {name: part["parent"] for name, part in parts.items()}
    fit = np.array(snapshot["cap_to_tri_mm"])
    output = {}
    for head, assembly in (("cap", "DST"), ("tri", "three-probe")):
        root = f"V87_{head}_cartridge"
        roles = cartridge_roles(parents, root)
        if parents[root] != WRIST_MOUNTS[assembly]:
            raise ValueError(f"{root}: unexpected wrist parent")
        expected_roles = set(roster["assemblies"][assembly]) - {f"V87_{head}_fixed_socket"}
        if expected_roles != set(roles):
            raise ValueError(f"{assembly}: cartridge roles differ: {expected_roles ^ set(roles)}")
        root_inverse = np.linalg.inv(parts[root]["pose"])
        for seat in ("cap", "tri"):
            socket = parts[f"V87_{seat}_fixed_socket"]
            axis = np.array(snapshot["axes"][seat])
            pairing = np.eye(4)
            if head != seat:
                pairing = fit if head == "cap" else np.linalg.inv(fit)
            measurements = {}
            for role in roles:
                part = parts[role]
                local = np.eye(4) if role == root else root_inverse @ part["pose"]
                local[:3, 3] *= 1000
                transform = pairing @ local
                shape = part["surface"]
                vertices = np.array(shape["vertices"]) @ transform[:3, :3].T + transform[:3, 3]
                faces = shape["faces"]
                if np.linalg.det(transform[:3, :3]) < 0:
                    faces = [face[::-1] for face in faces]
                measurements[role] = {
                    travel: solid_overlap_volume(
                        {"vertices": (vertices + axis * travel).tolist(), "faces": faces},
                        socket["surface"],
                    )
                    for travel in TRAVEL_MM
                }
            verify_pair(roles, measurements)
            output[f"{head}_on_{seat}"] = measurements
    print(json.dumps({"source_sha256": expected, "frame": 1, "overlap_mm3": output}, indent=2))


if __name__ == "__main__":
    main()
