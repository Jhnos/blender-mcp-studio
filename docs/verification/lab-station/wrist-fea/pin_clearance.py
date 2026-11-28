"""Bound the first touch for rigid pin translations with the opposite joint faces held fixed."""

import gzip
import hashlib
import json

import numpy as np
from check_half_tooth import HERE, solid


def read_meshes(name, digest):
    archive = (HERE / name).read_bytes()
    assert hashlib.sha256(archive).hexdigest() == digest
    return json.loads(gzip.decompress(archive))


def first_touch(pin, host, direction, shaft_yz):
    # Translation by less than the minimum 3D gap cannot close that gap.
    lower = 0.0
    for _ in range(100):
        probe = pin.translate(lower * direction)
        gap = host.min_gap(probe, 1.0)
        assert gap > 0 and lower < 1.0
        if gap < 0.00001:
            break
        lower += 0.9 * gap
    else:
        raise ValueError("No separated witness close to contact")
    upper = lower + 0.0001
    intersection = host ^ pin.translate(upper * direction)
    volume = intersection.volume()
    assert volume > 1e-12
    points = intersection.to_mesh64().vert_properties[:, :3]
    radii = np.linalg.norm(points[:, 1:] - shaft_yz - upper * direction[1:], axis=1)
    return dict(
        disjoint_at_mm=lower,
        gap_mm=gap,
        overlap_at_mm=upper,
        overlap_mm3=volume,
        overlap_axial_x_mm=[float(points[:, 0].min()), float(points[:, 0].max())],
        overlap_radius_from_shifted_pin_mm=[float(radii.min()), float(radii.max())],
    )


def main():
    review = HERE.parents[3] / "models/ec78-r7-component-index/contact-review"
    case = json.loads((HERE / "case.json").read_bytes())
    prior = json.loads((review / "priority-after.json").read_bytes())
    source = review / "EC78-r4-雙腕承靠修訂及15對剖面.blend"
    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == prior["candidate_sha256"]
        == case["source_sha256"]
    )
    force_file = (HERE / "sliding-results.json").read_bytes()
    forces = json.loads(force_file)
    assert forces["case_sha256"] == hashlib.sha256((HERE / "case.json").read_bytes()).hexdigest()
    shapes = read_meshes("surfaces.json.gz", case["surfaces_sha256"])
    shapes.update(
        read_meshes(
            "pins-and-links.json.gz",
            "001250b567a9404f1d09b01818f09d5010067b8abf6e2d6ab941a0ec9383f34b",
        )
    )
    joints = []
    for end in ("DST", "TRI"):
        for label, metadata in prior[end]["pins"].items():
            arm_id, wrist_id = metadata["arm_wrist"]["ids"]
            pin_id = metadata["pin_head"]["ids"][0]
            arm, wrist, pin = (solid(shapes[k]) for k in (arm_id, wrist_id, pin_id))
            direction = np.array(forces[wrist_id]["meshes"][-1]["bores"][label]["force_N"])
            direction[0] = 0
            direction /= np.linalg.norm(direction)
            shaft_yz = np.array([0.0, 0.0 if label == "C" else 32.0])
            a = first_touch(pin, wrist, direction, shaft_yz)
            b = first_touch(pin, arm, -direction, shaft_yz)
            assert abs((arm ^ wrist).volume()) < 1e-10
            total = [a[k] + b[k] for k in ("disjoint_at_mm", "overlap_at_mm")]
            # Check the assembled translations in the original wrist frame at both witnesses.
            for key, travel in zip(("disjoint_at_mm", "overlap_at_mm"), total, strict=True):
                shifted_arm = arm.translate(travel * direction)
                shifted_pin = pin.translate(a[key] * direction)
                assert abs((shifted_arm ^ wrist).volume()) < 1e-10
                for host in (shifted_arm, wrist):
                    if key == "disjoint_at_mm":
                        assert host.min_gap(shifted_pin, 1.0) > 0
                    else:
                        assert (host ^ shifted_pin).volume() > 1e-12
            joints.append(
                dict(
                    pin=pin_id,
                    wrist=wrist_id,
                    link=arm_id,
                    bore=label,
                    wrist_local_direction=direction.tolist(),
                    pin_to_wrist=a,
                    pin_to_link_reverse=b,
                    link_to_wrist_straight_line_mm=total,
                )
            )
    report = dict(
        source_sha256=case["source_sha256"],
        frame=case["frame"],
        sliding_results_sha256=hashlib.sha256(force_file).hexdigest(),
        joints=joints,
    )
    (HERE / "pin-clearance.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
