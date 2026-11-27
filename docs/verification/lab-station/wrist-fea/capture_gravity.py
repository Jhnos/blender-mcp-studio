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
            direction = rotation.T @ np.array([0.0, 0.0, -1.0])
            rows = []
            members = [base] + [o for o in base.children_recursive if o.get("position_id")]
            for obj in sorted(members, key=lambda item: item["position_id"]):
                transform = np.linalg.inv(world) @ np.array(obj.matrix_world)
                mesh = obj.data
                mesh.calc_loop_triangles()
                vertices = np.array([list(v.co) for v in mesh.vertices])
                vertices = (vertices @ transform[:3, :3].T + transform[:3, 3]) * 1000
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
                edges = np.sort(faces[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1)
                _, counts = np.unique(edges, axis=0, return_counts=True)
                load_rows.append(
                    [
                        wrist,
                        obj["position_id"],
                        obj["name_zh"],
                        int(np.count_nonzero(counts != 2)),
                        *[round(x, 4) for x in rows[-1]["moment_about_C_Nmm_per_N"]],
                        *[round(x, 4) for x in rows[-1]["moment_about_M5_Nmm_per_N"]],
                    ]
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

    with (HERE / "load-arms.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "wrist",
                "position",
                "name",
                "edges_without_two_faces",
                "Cx_mm",
                "Cy_mm",
                "Cz_mm",
                "M5x_mm",
                "M5y_mm",
                "M5z_mm",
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
