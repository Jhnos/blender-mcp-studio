"""Re-read the frozen assembly in the existing Blender socket, preserving the active scene."""

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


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
    cartridge_bounds = {}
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
            cartridge = objects[cartridge_ids[wrist]]
            payload = {cartridge, *cartridge.children_recursive}
            assert payload.issubset(set(base.children_recursive))
            bounds = []
            rows = []
            members = [base] + [o for o in base.children_recursive if o.get("position_id")]
            for obj in sorted(members, key=lambda item: item["position_id"]):
                transform = np.linalg.inv(world) @ np.array(obj.matrix_world)
                mesh = obj.data
                mesh.calc_loop_triangles()
                local = np.array([list(v.co) for v in mesh.vertices])
                vertices = (local @ transform[:3, :3].T + transform[:3, 3]) * 1000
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
