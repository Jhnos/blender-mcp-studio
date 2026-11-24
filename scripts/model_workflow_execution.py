"""Closed static bearing-cup recipe and evidence capture inside the existing Blender runtime."""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import bpy
from mathutils import Vector

from scripts.blender_native_session import NativeSceneSession
from scripts.insert_support_native import build_support
from scripts.verify.native_scene_oracle import mesh_surface_mm, original_state
from src.adapters.artifacts.native_execution import NativeExecutionJournal


def _lathe(
    name: str, contour: list[tuple[float, float]], scene: bpy.types.Scene
) -> bpy.types.Object:
    n = 96
    vertices = [
        (
            r * math.cos(2 * math.pi * j / n) / 1000,
            r * math.sin(2 * math.pi * j / n) / 1000,
            z / 1000,
        )
        for r, z in contour
        for j in range(n)
    ]
    faces = []
    for i in range(len(contour)):
        for j in range(n):
            a = i * n + j
            b = i * n + (j + 1) % n
            c = ((i + 1) % len(contour)) * n + (j + 1) % n
            d = ((i + 1) % len(contour)) * n + j
            faces.extend([(a, b, c), (a, c, d)])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    # Analytic winding choice, not a repair of an imported surface.
    volume = sum(
        Vector(vertices[a]).dot(Vector(vertices[b]).cross(Vector(vertices[c]))) for a, b, c in faces
    )
    if volume < 0:
        mesh.clear_geometry()
        mesh.from_pydata(vertices, [], [tuple(reversed(f)) for f in faces])
        mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    return obj


def _asset(path: Path) -> dict[str, object]:
    return {
        "path": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "size_bytes": path.stat().st_size,
    }


def _cup(
    sc: bpy.types.Scene, prefix: str, values: dict[str, float]
) -> tuple[bpy.types.Object, bpy.types.Object]:
    outer = values["bearing_outer_diameter_mm"]
    bore = values["bearing_bore_mm"]
    width = values["bearing_width_mm"]
    clear = values["diametral_clearance_mm"]
    wall = values["wall_mm"]
    floor = values["floor_mm"]
    cavity = (outer + clear) / 2
    radius = cavity + wall
    hole = bore / 2 + 0.5
    height = floor + width
    holder = _lathe(
        prefix + "holder",
        [
            (hole, 0),
            (radius, 0),
            (radius, height),
            (cavity, height),
            (cavity, floor),
            (hole, floor),
        ],
        sc,
    )
    bearing = _lathe(
        prefix + "bearing_reference",
        [(bore / 2, floor), (outer / 2, floor), (outer / 2, height), (bore / 2, height)],
        sc,
    )
    holder.color = (0.9, 0.45, 0.12, 1)
    bearing.color = (0.6, 0.67, 0.73, 1)
    holder["role"] = "holder"
    bearing["role"] = "bearing_reference_envelope_not_internal_bearing_geometry"
    return holder, bearing


def execute(
    directory: str, values: dict[str, Any], source_sha256: str, program_sha256: str
) -> None:
    folder = Path(directory)
    journal = NativeExecutionJournal(folder)
    identity = journal.mark_started(program_sha256, source_sha256)
    before = original_state()
    restored = False
    terminal = None
    try:
        token = str(identity["nonce"])[:12]
        prefix = "MW_" + token + "_"
        is_support = "native_path" in values
        roles = ("insert_support", "workpiece") if is_support else ("holder", "bearing_reference")
        with NativeSceneSession.blank() as build:
            sc = build.scene
            sc.unit_settings.system = "METRIC"
            sc.unit_settings.length_unit = "MILLIMETERS"
            holder, bearing = (build_support if is_support else _cup)(sc, prefix, values)
            points = [v.co for obj in (holder, bearing) for v in obj.data.vertices]
            lower = Vector(tuple(min(p[i] for p in points) for i in range(3)))
            upper = Vector(tuple(max(p[i] for p in points) for i in range(3)))
            target = (upper + lower) * 0.5
            extent = max(upper - lower)
            data = bpy.data.cameras.new(prefix + "native_camera")
            camera = bpy.data.objects.new(prefix + "native_camera", data)
            sc.collection.objects.link(camera)
            sc.camera = camera
            data.type = "ORTHO"
            data.ortho_scale = extent * 1.55
            eye = Vector((1, -1, 0.8)).normalized()
            camera.location = target + eye
            camera.rotation_euler = (-eye).to_track_quat("-Z", "Y").to_euler()
            data.clip_start = 0.000001
            data.clip_end = 10
            sc.view_layers[0].update()
            build.register_created_objects()
            build.write_native(folder / "candidate.blend")
        # Reload the saved candidate before numerical observation and all image capture.
        with NativeSceneSession.blank() as read:
            sc = read.scene
            with bpy.data.libraries.load(str(folder / "candidate.blend"), link=False) as (_, load):
                load.objects = [prefix + role for role in roles]
            holder, bearing = load.objects
            for obj in load.objects:
                sc.collection.objects.link(obj)
            sc.view_layers[0].update()
            surfaces = {
                role: dict(
                    mesh_surface_mm(obj), matrix_world=[list(row) for row in obj.matrix_world]
                )
                for role, obj in zip(roles, (holder, bearing), strict=True)
            }
            cd = bpy.data.cameras.new(prefix + "evidence_camera")
            cam = bpy.data.objects.new(prefix + "evidence_camera", cd)
            sc.collection.objects.link(cam)
            sc.camera = cam
            cd.type = "ORTHO"
            cd.clip_start = 0.000001
            cd.clip_end = 10
            sc.render.engine = "BLENDER_WORKBENCH"
            sc.render.resolution_x = 900
            sc.render.resolution_y = 900
            sc.render.resolution_percentage = 100
            sc.render.image_settings.file_format = "PNG"
            sh = sc.display.shading
            sh.color_type = "OBJECT"
            sh.light = "STUDIO"
            sh.show_shadows = False
            sh.show_cavity = True
            sh.show_backface_culling = False
            views = {}
            (folder / "views").mkdir()
            directions = {
                "front": (0, -1, 0.12),
                "back": (0, 1, 0.12),
                "right": (1, 0, 0.12),
                "left": (-1, 0, 0.12),
                "top": (0.1, 0, 1),
                "bottom": (0.1, 0, -1),
                "oblique": (1, -1, 0.8),
                "reverse": (-1, 1, 0.8),
            }
            for stage in ["part", "static"]:
                bearing.hide_render = stage == "part"
                for name, direction in directions.items():
                    eye = Vector(direction).normalized()
                    cam.location = target + eye
                    cam.rotation_euler = (-eye).to_track_quat("-Z", "Y").to_euler()
                    cd.ortho_scale = extent * 1.55
                    sc.view_layers[0].update()
                    name = stage + "-" + name
                    p = folder / "views" / (name + ".png")
                    sc.render.filepath = str(p)
                    bpy.ops.render.render(write_still=True, scene=sc.name)
                    views[name] = {
                        "path": "views/" + p.name,
                        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                        "eye": list(eye),
                        "target_m": list(target),
                        "ortho_scale_m": cd.ortho_scale,
                        "hidden": [roles[1]] if stage == "part" else [],
                        "frame": sc.frame_current,
                        "projection": "orthographic",
                        "shadows": False,
                        "cavity": True,
                        "culling": False,
                    }
        restored = before == original_state()
        if not restored:
            raise RuntimeError("original Blender state changed")
        evidence = {
            "candidate_sha256": _asset(folder / "candidate.blend")["sha256"],
            "surfaces": surfaces,
            "views": views,
            "state_before": before,
            "state_after": original_state(),
            "restored": restored,
            "scope": "new isolated native geometry; no motion, slicing, external Blender, window or working-scene changes",
            "part_views": [n for n in views if n.startswith("part-")],
            "static_views": [n for n in views if n.startswith("static-")],
            "objects": list(roles),
            "reference": values["reference"] if is_support else "external bearing envelope only",
        }
        (folder / "changed-surfaces.json").write_text(json.dumps(evidence, allow_nan=False))
        terminal = {
            **identity,
            "status": "completed",
            "restored": True,
            "output": _asset(folder / "candidate.blend"),
            "surfaces": _asset(folder / "changed-surfaces.json"),
            "error": None,
        }
    except BaseException as exc:
        restored = before == original_state()
        terminal = {
            **identity,
            "status": "failed",
            "restored": restored,
            "output": None,
            "surfaces": None,
            "error": str(exc)[:1000] or type(exc).__name__,
        }
    finally:
        if terminal is not None:
            journal.publish_terminal(terminal)
