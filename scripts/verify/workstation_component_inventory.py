"""Read the selected EC78 capillary links and the scene state they depend on."""

from __future__ import annotations

import json
from collections.abc import Iterable, Iterator, Mapping
from hashlib import file_digest, sha256
from pathlib import Path
from typing import TYPE_CHECKING, cast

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
BOTH_ARM_PARENTS = {
    **LINK_PARENTS,
    "S_pH_temp_upper": "V45_pH_temp_upper_lift",
    "S_pH_temp_upper_follower": "V45_pH_temp_second_upper_lift",
    "TE_pH_temp_lower": "V45_pH_temp_lower_adjust",
    "TE_pH_temp_follower": "V45_pH_temp_follower_adjust",
}
DISK_PARENTS = {
    "V89_capillary_shoulder_keyed_disk": "S_capillary_upper",
    "V89_capillary_elbow_keyed_disk": "S_capillary_upper",
    "V89_pH_temp_shoulder_keyed_disk": "S_pH_temp_upper",
    "V89_pH_temp_elbow_keyed_disk": "S_pH_temp_upper",
}
# Explicit equivalence families. The final three already share native data.
REPEAT_FAMILIES = (
    ("RH_-101_thumb_knob", "RH_101_thumb_knob"),
    ("RH_-75_clip", "RH_75_clip"),
    ("S_capillary_follower_shoulder_clip", "TE_capillary_R_clip"),
    ("S_capillary_follower_shoulder_pin", "TE_capillary_R_pin"),
    ("S_pH_temp_follower_shoulder_clip", "TE_pH_temp_C_clip", "TE_pH_temp_R_clip"),
    ("S_pH_temp_follower_shoulder_pin", "TE_pH_temp_R_pin"),
    ("TE_pH_temp_B_clip", "TE_pH_temp_D_clip"),
    ("V85_EC_liner", "V85_pH_liner"),
    ("LS_ROUTE_capillary_upper", "CANDIDATE_EC_upper_clip"),
    ("RH_-101_M3_screw", "RH_101_M3_screw"),
)
REPEAT_ROLES = frozenset(name for family in REPEAT_FAMILIES for name in family)
REPEAT_PARENTS: dict[str, str | None] = {
    "RH_-101_thumb_knob": "後蓋_鬆開旋鈕_-101",
    "RH_101_thumb_knob": "後蓋_鬆開旋鈕_101",
    "RH_-75_clip": None,
    "RH_75_clip": None,
    "S_capillary_follower_shoulder_clip": None,
    "TE_capillary_R_clip": "TE_capillary_three_point_elbow",
    "S_capillary_follower_shoulder_pin": None,
    "TE_capillary_R_pin": "TE_capillary_three_point_elbow",
    "S_pH_temp_follower_shoulder_clip": "CANDIDATE_pH_temp_locked_base_offset",
    "TE_pH_temp_C_clip": "TE_pH_temp_three_point_wrist",
    "TE_pH_temp_R_clip": "TE_pH_temp_three_point_elbow",
    "S_pH_temp_follower_shoulder_pin": "CANDIDATE_pH_temp_locked_base_offset",
    "TE_pH_temp_R_pin": "TE_pH_temp_three_point_elbow",
    "TE_pH_temp_B_clip": "TE_pH_temp_three_point_elbow",
    "TE_pH_temp_D_clip": "TE_pH_temp_three_point_wrist",
    "V85_EC_liner": "V87_tri_cartridge",
    "V85_pH_liner": "V87_tri_cartridge",
    "LS_ROUTE_capillary_upper": "S_capillary_upper",
    "CANDIDATE_EC_upper_clip": "S_pH_temp_upper",
    "RH_-101_M3_screw": "後蓋_鬆開旋鈕_-101",
    "RH_101_M3_screw": "後蓋_鬆開旋鈕_101",
}
# Six planned review frames plus a subframe in each corresponding motion section.
FRAMES = (1.0, 1.5, 1345.0, 1347.5, 1500.0, 1500.5, 2025.0, 2025.5, 2497.0, 2497.5, 8340.5, 8341.0)


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def require_source(observed: str, expected: str) -> None:
    if observed != expected:
        raise ValueError("source SHA-256 differs from the formal ModelSpec")


def require_link_parents(
    parents: Mapping[str, str | None], expected_parents: Mapping[str, str | None] = LINK_PARENTS
) -> None:
    if parents.keys() != expected_parents.keys():
        raise ValueError("link role inventory differs")
    for name, expected in expected_parents.items():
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


def require_shared_mesh(bindings: Mapping[str, str]) -> str:
    names = set(bindings.values())
    if len(names) != 1:
        raise ValueError("selected links must share one mesh")
    return next(iter(names))


def component_meshes(bindings: Mapping[str, str]) -> tuple[str, str | None]:
    disks = {name: mesh for name, mesh in bindings.items() if name in DISK_PARENTS}
    links = {name: mesh for name, mesh in bindings.items() if name not in DISK_PARENTS}
    link_mesh = require_shared_mesh(links)
    if not disks:
        return link_mesh, None
    if disks.keys() != DISK_PARENTS.keys():
        raise ValueError("keyed disk role inventory differs")
    disk_mesh = require_shared_mesh(disks)
    if disk_mesh == link_mesh:
        raise ValueError("links and disks require separate meshes")
    return link_mesh, disk_mesh


def require_equivalent_mesh_state(states: Mapping[str, object]) -> None:
    if len(states) < 2 or len({json.dumps(x, sort_keys=True) for x in states.values()}) != 1:
        raise ValueError(f"mesh data differ across repeated roles: {', '.join(states)}")


def repeat_mesh_state(obj: bpy.types.Object) -> str:
    from scripts.verify.native_scene_oracle import mesh_geometry, oracle_property

    mesh = obj.data
    if mesh.shape_keys is not None or mesh.animation_data is not None:
        raise ValueError(f"{obj.name}: animated mesh data cannot be consolidated")

    def field(value: object) -> object:
        if isinstance(value, (str, int, float, bool)) or value is None:
            return value
        # Blender RNA arrays can implement indexed iteration without __iter__.
        try:
            return list(cast(Iterable[object], value))
        except TypeError:
            return oracle_property(value)

    state = {
        "geometry": mesh_geometry(obj),
        "properties": dict(mesh.items()),
        "materials": [material.name if material else None for material in mesh.materials],
        "face_materials": [face.material_index for face in mesh.polygons],
        "attributes": {
            attr.name: [
                attr.domain,
                attr.data_type,
                [
                    {
                        p.identifier: field(getattr(item, p.identifier))
                        for p in item.bl_rna.properties
                        if p.identifier != "rna_type"
                    }
                    for item in attr.data
                ],
            ]
            for attr in mesh.attributes
        },
    }
    return sha256(
        json.dumps(state, sort_keys=True, default=oracle_property, allow_nan=False).encode()
    ).hexdigest()


def capture_inventory(
    source_sha256: str, expected_parents: Mapping[str, str | None] = LINK_PARENTS
) -> dict[str, object]:
    import bpy

    from scripts.verify.native_scene_oracle import mesh_geometry, portable_native_state, relations

    scene = bpy.context.scene
    roles = {name: scene.objects[name] for name in expected_parents}
    parents = {name: obj.parent.name if obj.parent else None for name, obj in roles.items()}
    require_link_parents(parents, expected_parents)
    if any(obj.type != "MESH" for obj in roles.values()):
        raise ValueError("all capillary links must be meshes")
    mesh_name, disk_mesh = component_meshes(
        {name: obj.data.name for name, obj in roles.items() if name not in REPEAT_ROLES}
    )
    mesh_users = sorted(
        obj.name for obj in scene.objects if obj.type == "MESH" and obj.data.name == mesh_name
    )
    static = portable_native_state(source_sha256)
    objects = as_mapping(static["objects"])
    if objects is None:
        raise ValueError("scene observer did not return object states")
    static["objects"] = {
        name: state for name, state in objects.items() if name not in expected_parents
    }
    rows = {
        name: {
            "relations": {key: value for key, value in relations(obj).items() if key != "data"},
            "geometry": mesh_geometry(obj),
            **({"repeat_mesh_state": repeat_mesh_state(obj)} if name in REPEAT_ROLES else {}),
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
    samples = {
        str(frame): sample for frame, sample in iter_motion_samples(FRAMES, expected_parents)
    }
    return {
        "source_sha256": source_sha256,
        "mesh": mesh_name,
        "mesh_users": mesh_users,
        "disk_mesh": disk_mesh,
        "disk_mesh_users": sorted(
            obj.name for obj in scene.objects if obj.type == "MESH" and obj.data.name == disk_mesh
        ),
        "roles": rows,
        "non_target": static,
        "samples": samples,
    }


def iter_motion_samples(
    frames: Iterable[float], expected_parents: Mapping[str, str | None] = LINK_PARENTS
) -> Iterator[tuple[float, dict[str, object]]]:
    import bpy

    scene = bpy.context.scene
    roles = {name: scene.objects[name] for name in expected_parents}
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
