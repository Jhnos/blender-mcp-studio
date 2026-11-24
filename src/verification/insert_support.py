"""Measure saved DST insert-nest solids at named loading and mislocation poses."""

from __future__ import annotations

import math
from typing import Any

from src.verification.mesh_integrity import solid_overlap_volume


def inspect_support_poses(evidence: dict[str, Any]) -> dict[str, object]:
    (role,) = evidence["reference"]["roles"]
    cx, cy = {"cartridge": (-20, -20), "fixed-socket": (5, -17)}[role]
    nest = evidence["surfaces"]["insert_support"]
    host = evidence["surfaces"]["workpiece"]
    poses = {
        "above_0.02": (0, 0, 0.02, 0),
        "above_1": (0, 0, 1, 0),
        "above_5": (0, 0, 5, 0),
        "above_12": (0, 0, 12, 0),
        "right": (0.6, 0, 0.02, 0),
        "left": (-0.6, 0, 0.02, 0),
        "front": (0, -0.6, 0.02, 0),
        "back": (0, 0.6, 0.02, 0),
        "yaw_plus_5": (0, 0, 0.02, 5),
        "yaw_minus_5": (0, 0, 0.02, -5),
        "reverse_180": (0, 0, 0.02, 180),
    }
    volumes = {}
    for name, (dx, dy, dz, degrees) in poses.items():
        angle = math.radians(degrees)
        c, s = math.cos(angle), math.sin(angle)
        vertices = [
            (cx + c * (x - cx) - s * (y - cy) + dx, cy + s * (x - cx) + c * (y - cy) + dy, z + dz)
            for x, y, z in host["vertices"]
        ]
        volumes[name] = solid_overlap_volume(nest, {"vertices": vertices, "faces": host["faces"]})
    failures = [name for name, v in volumes.items() if (v == 0) != name.startswith("above_")]
    return {
        "fixture_role": role,
        "rotation_center_xy_mm": [cx, cy],
        "poses_dx_dy_dz_mm_yaw_deg": poses,
        "intersection_mm3": volumes,
        "failed": failures,
    }
