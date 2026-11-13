"""Extract and verify portable wrist collections from the selected EC78 source."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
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


def integrate_wrists(directory: Path, loaded: Path, expected: str) -> None:
    """Install verified wrist meshes on the existing animated assembly objects."""
    import bpy

    from scripts.verify.workstation_component_inventory import repeat_mesh_state

    base = json.loads((loaded.parent / "timeline-compare.json").read_bytes())
    require_source(base["source_sha256"], expected)
    if base["candidate_sha256"] != digest(loaded) or base["exact_match"] is not True:
        raise ValueError("wrist integration requires the verified base candidate")
    output = directory / "EC78-wrist-integrated-candidate.blend"
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    receipt = json.loads((directory / "module-reopen.json").read_bytes())
    require_source(receipt["formal_sha256"], expected)
    for assembly in WRIST_MOUNTS:
        module = directory / f"{assembly}.blend"
        verified = receipt["assemblies"][assembly]
        if digest(module) != verified["module_sha256"]:
            raise ValueError(f"{assembly}: module fingerprint differs")
        members = wrist_members(assembly, module_only=True)
        if sorted(members) != verified["roles"]:
            raise ValueError(f"{assembly}: verified roles differ from base assembly")
        name = f"EC78_{assembly}_wrist"
        with bpy.data.libraries.load(str(module), link=False) as (_, imported):
            imported.collections = [name]
        (collection,) = imported.collections
        for role, obj in members.items():
            state = repeat_mesh_state(obj)
            mesh = collection.objects[f"{assembly}_{role}"].data
            if len(mesh.materials) != len(obj.data.materials):
                raise ValueError(f"{assembly}: material slots differ for {role}")
            for index, material in enumerate(obj.data.materials):
                mesh.materials[index] = material
            obj.data = mesh
            if repeat_mesh_state(obj) != state:
                raise ValueError(f"{assembly}: installed mesh differs for {role}")
        for obj in list(collection.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(collection)
    if bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=False) != {"FINISHED"}:
        raise ValueError("integrated candidate save failed")


def require_assembly_coverage(expected: Mapping[str, set[str]], observed: set[str]) -> None:
    missing = {
        assembly: sorted(roles - observed)
        for assembly, roles in expected.items()
        if roles - observed
    }
    if missing:
        detail = "; ".join(f"{name}: {', '.join(roles)}" for name, roles in missing.items())
        raise ValueError(f"wrist assembly coverage incomplete: {detail}")


def check_wrist_coverage(directory: Path, loaded: Path, expected: str) -> None:
    require_source(digest(loaded), expected)
    roles = {name: set(wrist_members(name)) for name in WRIST_ASSEMBLY_ROOTS}
    receipt = json.loads((directory / "integrated.json").read_bytes())
    require_source(receipt["formal_sha256"], expected)
    require_assembly_coverage(roles, set(receipt["roles"]))
    (candidate,) = directory.glob("*-integrated-candidate.blend")
    if digest(candidate) != receipt["candidate_sha256"]:
        raise ValueError("wrist coverage receipt candidate fingerprint differs")
    if (
        receipt["exact_match"] is not True
        or receipt["four_lines"] is not True
        or receipt["samples"] != 16681
    ):
        raise ValueError("wrist coverage receipt lacks full motion verification")
    result = {
        "formal_sha256": expected,
        "candidate_sha256": receipt["candidate_sha256"],
        "assemblies": {name: sorted(members) for name, members in roles.items()},
    }
    with (directory / "wrist-coverage.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result))


def reload_component_mesh(source: str, target: str, module: Path, roles: Iterable[str]) -> None:
    import bpy

    mesh = bpy.data.meshes[source]
    if module.exists() or module.is_symlink():
        raise FileExistsError(module)
    bpy.data.libraries.write(str(module), {mesh})
    with bpy.data.libraries.load(str(module), link=False) as (available, loaded):
        if available.meshes != [source]:
            raise ValueError("module must contain exactly the source mesh")
        loaded.meshes = [source]
    (rebuilt,) = loaded.meshes
    if rebuilt is None or rebuilt == mesh:
        raise ValueError("module did not produce a new local mesh")
    if len(rebuilt.materials) != len(mesh.materials):
        raise ValueError("module material slots differ from source")
    for index, material in enumerate(mesh.materials):
        rebuilt.materials[index] = material
    rebuilt.name = target
    for name in roles:
        bpy.context.scene.objects[name].data = rebuilt
