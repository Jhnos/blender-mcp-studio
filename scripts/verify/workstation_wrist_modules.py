"""Extract and verify portable wrist collections from the selected EC78 source."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from scripts.verify.workstation_component_inventory import digest, require_source

if TYPE_CHECKING:
    import bpy

WRIST_ASSEMBLY_ROOTS = {
    "DST": ("V87_cap_fixed_socket", "V87_cap_cartridge"),
    "three-probe": ("V87_tri_fixed_socket", "V87_tri_cartridge"),
}
WRIST_MOUNTS = {
    "DST": "TE_capillary_three_point_wrist",
    "three-probe": "TE_pH_temp_three_point_wrist",
}
DST_REFERENCE_ROLES = {
    "REF_Capillary_Offset_Neck",
    "REF_Capillary_Raised_Sleeve",
    "S_capillary_probe_0",
}


def wrist_members(assembly: str, *, module_only: bool = False) -> dict[str, bpy.types.Object]:
    import bpy

    objects = bpy.context.scene.objects
    return {
        member.name: member
        for root in WRIST_ASSEMBLY_ROOTS[assembly]
        for member in (objects[root], *objects[root].children_recursive)
        if member.type == "MESH"
        and not (module_only and assembly == "DST" and member.name in DST_REFERENCE_ROLES)
    }


def extract_wrists(directory: Path, loaded: Path, expected: str) -> None:
    import bpy

    require_source(digest(loaded), expected)
    directory.mkdir()
    scene = bpy.context.scene
    scene.frame_set(1)
    for assembly, mount in WRIST_MOUNTS.items():
        members = wrist_members(assembly, module_only=True)
        inverse = scene.objects[mount].matrix_world.inverted()
        poses = {name: inverse @ obj.matrix_world for name, obj in members.items()}
        collection = bpy.data.collections.new(f"EC78_{assembly}_wrist")
        collection.asset_mark()
        anchor = bpy.data.objects.new(f"{assembly}_wrist_interface", None)
        collection.objects.link(anchor)
        copies = {}
        for name, original in members.items():
            copy = bpy.data.objects.new(f"{assembly}_{name}", original.data)
            collection.objects.link(copy)
            copies[name] = copy
        for name, original in members.items():
            parent = original.parent.name
            copies[name].parent = anchor if parent == mount else copies[parent]
            # Use the captured parent pose so this is independent of traversal order.
            copies[name].matrix_basis = (
                poses[name] if parent == mount else poses[parent].inverted() @ poses[name]
            )
        bpy.data.libraries.write(str(directory / f"{assembly}.blend"), {collection})


def verify_wrist_modules(directory: Path, loaded: Path, expected: str) -> None:
    import bpy

    from scripts.verify.native_scene_oracle import mesh_geometry

    require_source(digest(loaded), expected)
    bpy.context.scene.frame_set(1)
    verified = {}
    for assembly, mount in WRIST_MOUNTS.items():
        members = wrist_members(assembly, module_only=True)
        name = f"EC78_{assembly}_wrist"
        module = directory / f"{assembly}.blend"
        with bpy.data.libraries.load(str(module), link=False) as (available, imported):
            if available.collections != [name]:
                raise ValueError(f"{assembly}: unexpected collection inventory")
            imported.collections = [name]
        (collection,) = imported.collections
        anchor_name = f"{assembly}_wrist_interface"
        objects = collection.objects
        if set(objects.keys()) != {anchor_name, *(f"{assembly}_{role}" for role in members)}:
            raise ValueError(f"{assembly}: unexpected module roles")
        bpy.context.scene.collection.children.link(collection)
        bpy.context.view_layer.update()
        anchor = objects[anchor_name]
        inverse = bpy.context.scene.objects[mount].matrix_world.inverted()
        maximum = 0.0
        for role, original in members.items():
            obj = objects[f"{assembly}_{role}"]
            parent = original.parent.name
            target = anchor if parent == mount else objects[f"{assembly}_{parent}"]
            if obj.parent != target or obj.constraints or obj.animation_data:
                raise ValueError(f"{assembly}: unexpected module dependency for {role}")
            if mesh_geometry(obj) != mesh_geometry(original):
                raise ValueError(f"{assembly}: module mesh differs for {role}")
            pose = inverse @ original.matrix_world
            maximum = max(
                maximum,
                *(
                    abs(a - b)
                    for row, other in zip(pose, obj.matrix_world, strict=True)
                    for a, b in zip(row, other, strict=True)
                ),
            )
        if maximum > 1e-6:
            raise ValueError(f"{assembly}: module pose differs by {maximum}")
        verified[assembly] = {
            "module_sha256": digest(module),
            "roles": sorted(members),
            "max_matrix_delta": maximum,
        }
    with (directory / "module-reopen.json").open("x", encoding="utf-8") as stream:
        json.dump({"formal_sha256": expected, "assemblies": verified}, stream, indent=2)
