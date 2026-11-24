"""Build an insert nest and its registered workpiece in a detached Blender scene."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import bpy
from mathutils import Matrix

from scripts.blender_mesh_primitives import boolean
from src.core.domain.insert_support_mesh import support_mesh


def build_support(
    sc: bpy.types.Scene, prefix: str, values: dict[str, Any]
) -> tuple[bpy.types.Object, bpy.types.Object]:
    path = Path(values["native_path"])
    reference = values["reference"]
    source = values["definition"]
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != reference["native_sha256"]:
            raise ValueError("native source changed before loading")
    (role,) = reference["roles"]
    host_name = dict(source["role_objects"])[role]
    with bpy.data.libraries.load(str(path), link=False) as (available, loaded):
        if reference["scene"] not in available.scenes or host_name not in available.objects:
            raise ValueError("source scene or native object unavailable")
        loaded.scenes = [reference["scene"]]
        loaded.objects = [host_name]
    original = loaded.scenes[0]
    obj = loaded.objects[0]
    if obj not in original.objects.values() or original.frame_current != reference["frame"]:
        raise ValueError("source role or frame does not match the registered pose")
    layer = original.view_layers[0]
    with bpy.context.temp_override(scene=original, view_layer=layer):
        graph = bpy.context.evaluated_depsgraph_get()
        evaluated = obj.evaluated_get(graph)
        matrix = Matrix(source["world_from_datum_m"]).inverted() @ evaluated.matrix_world
        evaluated_mesh = evaluated.to_mesh()
        try:
            local = [matrix @ vertex.co * 1000 for vertex in evaluated_mesh.vertices]
            evaluated_mesh.calc_loop_triangles()
            faces = [tuple(tri.vertices) for tri in evaluated_mesh.loop_triangles]
        finally:
            evaluated.to_mesh_clear()
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != reference["native_sha256"]:
            raise ValueError("native source changed while loading")
    pads = values["pads"]
    plane = values["backing_plane_mm"]
    height = values["base_mm"] + values["rise_mm"]
    margin = values["margin_mm"]
    bounds = (
        min(p.x for p in local) - margin,
        max(p.x for p in local) + margin,
        min(p.z for p in local) - margin,
        max(p.z for p in local) + margin,
    )
    support = support_mesh(
        tuple(map(tuple, pads)),
        bounds,
        values["inner_mm"],
        values["outer_mm"],
        values["base_mm"],
        values["rise_mm"],
    )

    def make(name: str, points: Any, triangles: Any) -> bpy.types.Object:
        data = bpy.data.meshes.new(prefix + name)
        data.from_pydata([(x / 1000, y / 1000, z / 1000) for x, y, z in points], [], triangles)
        data.update()
        part = bpy.data.objects.new(prefix + name, data)
        sc.collection.objects.link(part)
        part["role"] = name
        part["workpiece_source_sha256"] = reference["native_sha256"]
        part["workpiece_role"] = role
        return part

    nest = make("insert_support", support["vertices"], support["faces"])
    # Each integral stop has 0.25 mm nominal play and a 1 mm lead-in.
    # A broad foot intersects the plate below its top; the stops carry lateral force.
    layer = sc.view_layers[0]
    with bpy.context.temp_override(scene=sc, view_layer=layer):
        graph = bpy.context.evaluated_depsgraph_get()
        for i, (axis, face_position, sign, along) in enumerate(values["locators"]):
            top = values["locator_height_mm"]
            points = []
            for level, near, far, half in [
                (4.0, 0.25, 4.75, 2.75),
                (top - 1, 0.25, 3.75, 2.25),
                (top, 1.25, 3.75, 2.0),
            ]:
                normal = sorted((face_position + sign * near, face_position + sign * far))
                tangent = (along - half, along + half)
                (x0, x1), (y0, y1) = (normal, tangent) if axis == 0 else (tangent, normal)
                points.extend([(x0, y0, level), (x1, y0, level), (x1, y1, level), (x0, y1, level)])
            sides = [(0, 3, 2, 1), (8, 9, 10, 11)]
            for start in (0, 4):
                for j in range(4):
                    k = (j + 1) % 4
                    sides.append((start + j, start + k, start + k + 4, start + j + 4))
            tool = make("stop" + str(i), points, sides)
            boolean(nest, tool, "UNION", depsgraph=graph)
    host = make("workpiece", [(p.x, p.z, height + plane - p.y) for p in local], faces)
    nest.color = (0.24, 0.56, 0.84, 1)
    host.color = (0.93, 0.62, 0.18, 1)
    return nest, host
