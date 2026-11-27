"""Re-read the frozen assembly in the existing Blender socket, preserving the active scene."""

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def sample_teeth(base, seat, axis, handedness, wrist_ray):
    """Compare two static opposing profiles after angular reindexing at the saved pose."""
    import numpy as np
    from mathutils.bvhtree import BVHTree

    samples = 2304
    angles = np.arange(samples) * (2 * np.pi / samples)
    radii = (4.3, 6.0, 7.8)
    profiles = []
    for obj, ray in ((base, wrist_ray), (seat, -wrist_ray)):
        transform = np.linalg.inv(np.asarray(base.matrix_world, dtype=float)) @ np.array(
            obj.matrix_world
        )
        mesh = obj.data
        mesh.calc_loop_triangles()
        coords = np.array([v.co[:] for v in mesh.vertices])
        verts = 1000 * (coords @ transform[:3, :3].T + transform[:3, 3])
        tree = BVHTree.FromPolygons(
            verts.tolist(), [t.vertices[:] for t in mesh.loop_triangles], all_triangles=True
        )
        rings = []
        for radius in radii:
            values = []
            for angle in angles:
                origin = (
                    -100 * ray,
                    axis[0] + radius * np.cos(angle),
                    axis[1] + radius * np.sin(angle),
                )
                hit = tree.ray_cast(origin, (ray, 0, 0), 200)[0]
                assert hit is not None, (obj.name, radius, angle)
                values.append(hit.x)
            rings.append(values)
        profiles.append(np.array(rings))
    wrist, socket = profiles
    rows = []
    for index in range(-96, 97):
        shift = handedness * index
        gap = wrist_ray * (wrist - np.roll(socket, shift, axis=1))
        rows.append([index * 360 / samples, *np.maximum(0, -gap.min(axis=1)).tolist()])
    lifts = np.asarray(rows)[:, 1:]
    assert np.max(lifts[[0, 96, 192]]) < 0.001
    assert np.min(lifts[[48, 144]]) > 0.1
    return dict(
        wrist=base["position_id"],
        seat=seat["position_id"],
        rays_per_ring=samples,
        radii_mm=radii,
        wrist_profile_height_mm=np.ptp(wrist, axis=1).tolist(),
        seat_profile_height_mm=np.ptp(socket, axis=1).tolist(),
        columns=["RH_phase_deg", *[f"min_lift_at_r{r}_mm" for r in radii]],
        rows=rows,
    )


def measure_m5(bolt, nut, knob_mesh, direction):
    """Measure the three shaft/head stations and both nut ends in direction of insertion."""
    import numpy as np

    bolt_x = direction * bolt[:, 0]
    nut_x = direction * nut[:, 0]
    # This nominal bolt consists of a flat head, its bearing plane and the threaded-end envelope.
    stations = np.unique(np.round(bolt_x, 3))
    assert len(stations) == 3, "M5 topology changed: inspect the bearing plane"
    top, bearing, tip = [float(np.mean(bolt_x[np.abs(bolt_x - x) < 0.001])) for x in stations]
    head = bolt[np.abs(bolt_x - top) < 0.001, 1:]
    assert len(head) == 6
    relative = head - head.mean(axis=0)
    hexagon = relative[np.argsort(np.arctan2(relative[:, 1], relative[:, 0]))]
    edges = np.roll(hexagon, -1, axis=0) - hexagon
    normals = np.column_stack((-edges[:, 1], edges[:, 0])) / np.linalg.norm(edges, axis=1)[:, None]
    across_flats = np.ptp(hexagon @ normals.T, axis=0)
    from mathutils.bvhtree import BVHTree

    knob_tree = BVHTree.FromPolygons(*knob_mesh, all_triangles=True)
    gaps = []
    angles = np.arange(360) * (np.pi / 180)
    radial = np.column_stack((np.cos(angles), np.sin(angles)))
    for depth in [0.05, 1.75, 3.45]:
        origin = ((bearing - depth) * direction, *head.mean(axis=0))
        radii = []
        for y, z in radial:
            hit = knob_tree.ray_cast(origin, (0, y, z), 30)
            assert hit[0] is not None, ("open socket section", depth)
            radii.append(hit[3])
        # Ideal sharp SW8 hexagon, flat normal directions inherited from the native head.
        aligned = 4.0 / np.max(radial @ normals.T, axis=1)
        rotated = 4.0 / np.max(np.roll(radial, 30, axis=0) @ normals.T, axis=1)
        gaps.append(
            dict(
                distance_from_head_bearing_mm=depth,
                aligned_min_radial_gap_mm=float(np.min(radii - aligned)),
                rotated_30_min_radial_gap_mm=float(np.min(radii - rotated)),
            )
        )
    assert all(g["aligned_min_radial_gap_mm"] > 0 > g["rotated_30_min_radial_gap_mm"] for g in gaps)
    entry, exit_face = float(nut_x.min()), float(nut_x.max())
    assert top < bearing < entry < exit_face < tip
    reach = entry - bearing
    scenarios = []
    for length in (20, 25, 28, 30):
        for thickness in (4.0, 4.7):
            penetration = length - reach
            scenarios.append(
                dict(
                    underhead_length_mm=length,
                    nut_height_mm=thickness,
                    tip_from_entry_mm=penetration,
                    axial_overlap_mm=max(0.0, min(thickness, penetration)),
                    tip_from_outer_face_mm=penetration - thickness,
                )
            )
    return dict(
        ideal_sw8_socket_samples=gaps,
        head_across_flats_range_mm=[float(across_flats.min()), float(across_flats.max())],
        underhead_length_mm=tip - bearing,
        head_height_mm=bearing - top,
        bearing_to_nut_entry_mm=reach,
        nut_height_mm=exit_face - entry,
        tip_beyond_nut_mm=tip - exit_face,
        scenarios=scenarios,
    )


def release_keys(bolt, knob, seat, nut, stack):
    """Read authored controls without evaluating another scene frame."""
    import numpy as np

    controls = []
    strokes = []
    for obj in (bolt, knob, seat):
        constraint = obj.constraints["離杯調腕路徑"]
        assert constraint.type == "COPY_TRANSFORMS" and not constraint.mute
        ctrl = constraint.target.parent
        anim = ctrl.animation_data
        (layer,) = anim.action.layers
        (strip,) = layer.strips
        curves = strip.channelbag(anim.action_slot).fcurves
        for index in (1, 2):
            cross_axis = curves.find("location", index=index)
            assert all(abs(point.co.y) < 1e-8 for point in cross_axis.keyframe_points)
        curve = curves.find("location", index=0)
        keys = np.array([tuple(key.co) for key in curve.keyframe_points])
        displacement = (keys[:, 1] - keys[0, 1]) * 1000
        first_full = int(np.argmax(abs(displacement)))
        owner_anim = obj.animation_data
        (owner_layer,) = owner_anim.action.layers
        (owner_strip,) = owner_layer.strips
        influence = owner_strip.channelbag(owner_anim.action_slot).fcurves.find(
            constraint.path_from_id("influence")
        )
        peak_influence = influence.evaluate(float(keys[first_full, 0]))
        assert abs(peak_influence - 1) < 1e-6
        strokes.append(np.column_stack((keys[:, 0], displacement)))
        controls.append(
            dict(
                position=obj["position_id"],
                control=ctrl.name,
                channels=sorted({fc.data_path for fc in curves}),
                first_key=int(keys[0, 0]),
                first_maximum_key=int(keys[first_full, 0]),
                peak_constraint_influence=peak_influence,
                signed_travel_mm=float(displacement[first_full]),
                keys=len(keys),
            )
        )
    assert all(np.allclose(strokes[0], other, rtol=0, atol=1e-5) for other in strokes[1:])
    assert nut.parent == bolt.parent and not nut.constraints and not nut.animation_data
    travel = abs(controls[0]["signed_travel_mm"])
    reach = stack["bearing_to_nut_entry_mm"] + travel
    overlap = min(stack["nut_height_mm"], max(0, stack["underhead_length_mm"] - reach))
    return dict(
        controls=controls,
        fixed_nut=nut["position_id"],
        travel_mm=travel,
        overlap_at_commanded_travel_mm=overlap,
        tip_from_nut_exit_mm=stack["underhead_length_mm"] - reach - stack["nut_height_mm"],
        overlap_25mm_bolt_mm=min(stack["nut_height_mm"], max(0, 25 - reach)),
    )


def capture():
    import bpy
    import numpy as np

    from scripts.verify.native_scene_oracle import original_state

    case = json.loads((HERE / "case.json").read_text())
    source = (
        ROOT / "models/ec78-r7-component-index/contact-review/EC78-r4-雙腕承靠修訂及15對剖面.blend"
    )
    assert hashlib.sha256(source.read_bytes()).hexdigest() == case["source_sha256"]
    initial_ids = set(bpy.data.user_map())
    state = original_state()
    assemblies = {}
    load_rows = []
    m5_stacks = {}
    cartridge_bounds = {}
    tooth_profiles = {}
    cartridge_ids = {"EC78-DST-044": "EC78-DST-045", "EC78-TRI-036": "EC78-TRI-043"}
    try:
        with bpy.data.libraries.load(str(source)) as (_, data):
            data.scenes = ["Scene"]
        scene = data.scenes[0]
        scene.view_layers[0].update()
        assert scene.frame_current == case["frame"]
        objects = {o.get("position_id"): o for o in scene.objects if o.get("position_id")}
        for wrist, axis in case["M5_axis_yz_mm"].items():
            base = objects[wrist]
            world = np.array(base.matrix_world)
            u, _, vt = np.linalg.svd(world[:3, :3])
            rotation = u @ vt
            assert np.allclose(rotation.T @ rotation, np.eye(3), atol=1e-6), "basis"
            handedness = int(np.sign(np.linalg.det(rotation)))
            direction = rotation.T @ np.array([0.0, 0.0, -1.0])
            gravity_world = np.array([0.0, 0.0, -1.0])
            seat_id, ray = {
                "EC78-DST-044": ("EC78-DST-046", -1),
                "EC78-TRI-036": ("EC78-TRI-044", 1),
            }[wrist]
            tooth_profiles[wrist] = sample_teeth(base, objects[seat_id], axis, handedness, ray)
            cartridge = objects[cartridge_ids[wrist]]
            payload = {cartridge, *cartridge.children_recursive}
            assert payload.issubset(set(base.children_recursive))
            bolt_id, nut_id = {
                "EC78-DST-044": ("EC78-DST-020", "EC78-DST-022"),
                "EC78-TRI-036": ("EC78-TRI-012", "EC78-TRI-014"),
            }[wrist]
            knob_id = {"EC78-DST-044": "EC78-DST-021", "EC78-TRI-036": "EC78-TRI-013"}[wrist]
            fasteners = {}
            bounds = []
            rows = []
            members = [base] + [o for o in base.children_recursive if o.get("position_id")]
            for obj in sorted(members, key=lambda item: item["position_id"]):
                transform = np.linalg.inv(world) @ np.array(obj.matrix_world)
                mesh = obj.data
                mesh.calc_loop_triangles()
                local = np.array([list(v.co) for v in mesh.vertices])
                vertices = (local @ transform[:3, :3].T + transform[:3, 3]) * 1000
                if obj["position_id"] in (bolt_id, nut_id):
                    fasteners[obj["position_id"]] = vertices
                if obj in payload:
                    # Axial torque is linear in position; extrema over each triangle lie at vertices.
                    arm = (vertices[:, 1] - axis[0]) * direction[2] - (
                        vertices[:, 2] - axis[1]
                    ) * direction[1]
                    arm *= handedness
                    obj_world = np.asarray(obj.matrix_world, dtype=float)
                    global_points = 1000 * (local @ obj_world[:3, :3].T + obj_world[:3, 3])
                    pivot = world[:3, :3] @ [0, *axis] + 1000 * world[:3, 3]
                    world_arm = np.cross(global_points - pivot, gravity_world) @ rotation[:, 0]
                    error = float(np.max(np.abs(arm - world_arm)))
                    assert error < 0.0001, (obj.name, error)
                    indices = [int(np.argmin(arm)), int(np.argmax(arm))]
                    bounds.append(
                        dict(
                            position=obj["position_id"],
                            vertices=len(vertices),
                            arm_range_mm=arm[indices].tolist(),
                            max_world_check_error_mm=error,
                            extreme_vertices=indices,
                            extreme_xyz_mm=vertices[indices].tolist(),
                        )
                    )
                faces = np.array([list(t.vertices) for t in mesh.loop_triangles])
                if obj["position_id"] == knob_id:
                    fasteners[knob_id] = (vertices.tolist(), faces.tolist())
                a, b, c = vertices[faces].transpose(1, 0, 2)
                volumes = np.einsum("ij,ij->i", a, np.cross(b, c)) / 6
                center = volumes @ ((a + b + c) / 4) / volumes.sum()
                assert np.isfinite(center).all(), obj.name
                rows.append(
                    dict(
                        position=obj["position_id"],
                        name=obj["name_zh"],
                        parent=obj.parent.get("position_id", obj.parent.name),
                        volume_cm3=float(abs(volumes.sum()) / 1000),
                        centroid_mm=center.tolist(),
                        moment_about_C_Nmm_per_N=np.cross(center, direction).tolist(),
                        moment_about_M5_Nmm_per_N=np.cross(center - [0, *axis], direction).tolist(),
                    )
                )
                for key, origin in [
                    ("moment_about_C_Nmm_per_N", np.zeros(3)),
                    ("moment_about_M5_Nmm_per_N", np.array([0, *axis])),
                ]:
                    offset = world[:3, :3] @ (center - origin)
                    right_hand = np.cross(offset, gravity_world) @ rotation
                    assert np.allclose(
                        right_hand, handedness * np.array(rows[-1][key]), atol=1e-4, rtol=0
                    )
                edges = np.sort(faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
                _, counts = np.unique(edges, axis=0, return_counts=True)
                load_rows.append(
                    [
                        wrist,
                        obj["position_id"],
                        obj["name_zh"],
                        int(np.count_nonzero(counts != 2)),
                        handedness,
                        *[round(handedness * x, 4) for x in rows[-1]["moment_about_C_Nmm_per_N"]],
                        *[round(handedness * x, 4) for x in rows[-1]["moment_about_M5_Nmm_per_N"]],
                    ]
                )
            m5_stacks[wrist] = dict(
                bolt=bolt_id,
                nut=nut_id,
                knob=knob_id,
                **measure_m5(fasteners[bolt_id], fasteners[nut_id], fasteners[knob_id], ray),
            )
            m5_stacks[wrist]["authored_release"] = release_keys(
                objects[bolt_id],
                objects[knob_id],
                objects[seat_id],
                objects[nut_id],
                m5_stacks[wrist],
            )
            assert len(bounds) == len(payload)
            cartridge_bounds[wrist] = dict(
                cartridge=cartridge["position_id"],
                local_basis_sign=handedness,
                positive_axis_world=rotation[:, 0].tolist(),
                parts=bounds,
                arm_range_mm=[
                    min(item["arm_range_mm"][0] for item in bounds),
                    max(item["arm_range_mm"][1] for item in bounds),
                ],
            )
            assemblies[wrist] = dict(
                world_to_local_rotation=rotation.T.tolist(),
                local_world_down=direction.tolist(),
                angle_to_reference_deg=float(np.degrees(np.arccos(-direction[2]))),
                rows=rows,
            )
    finally:
        bpy.data.batch_remove(set(bpy.data.user_map()) - initial_ids)
    assert original_state() == state, "working scene changed"
    record = dict(source_sha256=case["source_sha256"], frame=case["frame"], assemblies=assemblies)
    (HERE / "gravity-inventory.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )

    hardware = dict(source_sha256=case["source_sha256"], frame=case["frame"], wrists=m5_stacks)
    (HERE / "m5-length.json").write_text(json.dumps(hardware, indent=2, allow_nan=False) + "\n")
    tooth_record = dict(
        source_sha256=case["source_sha256"], frame=case["frame"], wrists=tooth_profiles
    )
    (HERE / "tooth-profiles.json").write_text(json.dumps(tooth_record, allow_nan=False) + "\n")

    envelope = dict(
        source_sha256=case["source_sha256"], frame=case["frame"], cartridges=cartridge_bounds
    )
    (HERE / "cartridge-torque.json").write_text(
        json.dumps(envelope, indent=2, allow_nan=False) + "\n"
    )

    with (HERE / "load-arms.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "wrist",
                "position",
                "name",
                "edges_without_two_faces",
                "local_basis_sign",
                "RH_Cx_mm",
                "RH_Cy_mm",
                "RH_Cz_mm",
                "RH_M5x_mm",
                "RH_M5y_mm",
                "RH_M5z_mm",
            ]
        )
        writer.writerows(load_rows)


if __name__ == "__main__":
    from dotenv import dotenv_values

    from scripts.verify.generated_artifact_verify_real import BlenderSocketOracle

    env = dotenv_values(ROOT / ".env")
    path = str(Path(__file__).resolve())
    command = (
        f"import runpy, sys\nif {str(ROOT)!r} not in sys.path: sys.path.insert(0, {str(ROOT)!r})\n"
        f"runpy.run_path({path!r})['capture']()\nprint('gravity capture complete')"
    )
    reply = BlenderSocketOracle(
        env.get("BLENDER_HOST", "localhost"), int(env.get("BLENDER_PORT", 9876)), 300
    ).execute(command)
    if "gravity capture complete" not in str(reply):
        raise RuntimeError(reply)
