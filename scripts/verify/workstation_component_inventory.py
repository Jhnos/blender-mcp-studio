"""Read the selected EC78 capillary links and the scene state they depend on."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from hashlib import file_digest
from pathlib import Path
from typing import TYPE_CHECKING

from scripts.verify.workstation_cup_checks import TRANSFER_LINES
from src.infrastructure.narrowing import as_mapping

if TYPE_CHECKING:
    import bpy

LINK_MESH = "V89_LINK150_shared"
LINK_PARENTS = {
    "S_capillary_upper": "V45_capillary_upper_lift",
    "S_capillary_upper_follower": "V45_capillary_second_upper_lift",
    "TE_capillary_lower": "V45_capillary_lower_adjust",
    "TE_capillary_follower": "V45_capillary_follower_adjust",
}
# Six planned review frames plus a subframe in each corresponding motion section.
FRAMES = (1.0, 1.5, 1345.0, 1347.5, 1500.0, 1500.5, 2025.0, 2025.5, 2497.0, 2497.5, 8340.5, 8341.0)


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def require_source(observed: str, expected: str) -> None:
    if observed != expected:
        raise ValueError("source SHA-256 differs from the formal ModelSpec")


def require_link_parents(parents: Mapping[str, str | None]) -> None:
    if parents.keys() != LINK_PARENTS.keys():
        raise ValueError("capillary link role inventory differs")
    for name, expected in LINK_PARENTS.items():
        if parents[name] != expected:
            raise ValueError(f"{name}: parent controller differs from {expected}")


def _curve_points(obj: bpy.types.Object) -> list[object]:
    points: list[object] = []
    for spline in obj.data.splines:
        if spline.type != "BEZIER" or not len(spline.bezier_points):
            raise ValueError(f"{obj.name}: expected a nonempty Bezier spline")
        points.append(
            [
                [
                    list(obj.matrix_world @ vector)
                    for vector in (point.co, point.handle_left, point.handle_right)
                ]
                + [point.radius, point.tilt]
                for point in spline.bezier_points
            ]
        )
    if not points:
        raise ValueError(f"{obj.name}: expected an evaluated curve")
    return points


def capture_inventory(source_sha256: str) -> dict[str, object]:
    import bpy

    from scripts.verify.native_scene_oracle import mesh_geometry, portable_native_state, relations

    scene = bpy.context.scene
    roles = {name: scene.objects[name] for name in LINK_PARENTS}
    parents = {name: obj.parent.name if obj.parent else None for name, obj in roles.items()}
    require_link_parents(parents)
    if any(obj.type != "MESH" for obj in roles.values()):
        raise ValueError("all capillary links must be meshes")
    data_names = {obj.data.name for obj in roles.values()}
    if len(data_names) != 1:
        raise ValueError("capillary links must share one mesh")
    mesh_name = next(iter(data_names))
    mesh_users = sorted(
        obj.name for obj in scene.objects if obj.type == "MESH" and obj.data.name == mesh_name
    )
    static = portable_native_state(source_sha256)
    objects = as_mapping(static["objects"])
    if objects is None:
        raise ValueError("scene observer did not return object states")
    static["objects"] = {name: state for name, state in objects.items() if name not in LINK_PARENTS}
    rows = {
        name: {
            "relations": {key: value for key, value in relations(obj).items() if key != "data"},
            "geometry": mesh_geometry(obj),
            "basis": [list(row) for row in obj.matrix_basis],
            "parent_inverse": [list(row) for row in obj.matrix_parent_inverse],
            "properties": dict(obj.items()),
            "visibility": [obj.hide_render, obj.hide_viewport, obj.hide_get()],
            "collections": sorted(collection.name for collection in obj.users_collection),
            "constraints": [
                (
                    constraint.name,
                    constraint.type,
                    getattr(getattr(constraint, "target", None), "name", None),
                )
                for constraint in obj.constraints
            ],
        }
        for name, obj in roles.items()
    }
    samples = {str(frame): sample for frame, sample in iter_motion_samples(FRAMES)}
    return {
        "source_sha256": source_sha256,
        "mesh": mesh_name,
        "mesh_users": mesh_users,
        "roles": rows,
        "non_target": static,
        "samples": samples,
    }


def iter_motion_samples(frames: Iterable[float]) -> Iterator[tuple[float, dict[str, object]]]:
    import bpy

    scene = bpy.context.scene
    roles = {name: scene.objects[name] for name in LINK_PARENTS}
    original = scene.frame_current, scene.frame_subframe
    try:
        for frame in frames:
            scene.frame_set(int(frame), subframe=frame % 1)
            graph = bpy.context.evaluated_depsgraph_get()
            yield (
                frame,
                {
                    "matrices": {
                        name: [list(row) for row in obj.evaluated_get(graph).matrix_world]
                        for name, obj in roles.items()
                    },
                    "lines": {
                        name: _curve_points(scene.objects[name].evaluated_get(graph))
                        for name in TRANSFER_LINES
                    },
                },
            )
    finally:
        scene.frame_set(original[0], subframe=original[1])
