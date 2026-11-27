"""Replay the static half-pitch offset experiment on the four frozen native solids."""

import gzip
import hashlib
import json
from pathlib import Path

import manifold3d as md
import numpy as np

HERE = Path(__file__).resolve().parent


def solid(surface):
    vertices = np.asarray(surface["vertices"])
    faces = np.asarray(surface["faces"], dtype=np.uint64)
    mesh = md.Manifold(md.Mesh64(vertices, faces))
    if mesh.volume() < 0:
        mesh = md.Manifold(md.Mesh64(vertices, faces[:, ::-1].copy()))
    assert mesh.status() == md.Error.NoError and mesh.volume() > 0
    return mesh


def main():
    review = HERE.parents[3] / "models/ec78-r7-component-index/contact-review"
    prior = json.loads((review / "priority-after.json").read_text())
    case = json.loads((HERE / "case.json").read_text())
    source = review / "EC78-r4-雙腕承靠修訂及15對剖面.blend"
    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == prior["candidate_sha256"]
        == case["source_sha256"]
    )
    shapes = {}
    for filename, digest in [
        ("surfaces.json.gz", case["surfaces_sha256"]),
        ("tooth-seats.json.gz", "5d92e82cb52fa64af0515f60b3f883534249896cf62f62671e4e3149347d1e76"),
    ]:
        content = (HERE / filename).read_bytes()
        assert hashlib.sha256(content).hexdigest() == digest
        shapes.update(json.loads(gzip.decompress(content)))
    rows = []
    for end, outward in [("DST", 1), ("TRI", -1)]:
        wrist_id, seat_id = prior[end]["teeth"]["ids"]
        wrist, seat = solid(shapes[wrist_id]), solid(shapes[seat_id])
        y, z = case["M5_axis_yz_mm"][wrist_id]
        for angle in [-7.5, 7.5]:
            offset = seat.translate([0, -y, -z]).rotate([angle, 0, 0]).translate([0, y, z])
            for lift in [0, 0.6, 1.19, 1.20, 1.21]:
                displaced = offset.translate([outward * lift, 0, 0])
                volume = (wrist ^ displaced).volume()
                rows.append([end, angle, lift, volume])
                if lift < 1.2:
                    assert volume > 1e-3
                else:
                    assert abs(volume) < 1e-5
    receipt = dict(
        candidate_sha256=prior["candidate_sha256"],
        surface_sha256=prior["surface_sha256"],
        columns=["end", "local_phase_deg", "lift_mm", "intersection_mm3"],
        rows=rows,
    )
    (HERE / "half-tooth-control.json").write_text(
        json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
