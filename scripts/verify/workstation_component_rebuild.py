"""Build or independently verify the first EC78 capillary-link candidate."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable, Iterator, Mapping
from hashlib import sha256
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if __package__ in {None, ""}:
    sys.path.insert(0, str(ROOT))

from scripts.verify.lab_station_render_preflight import selected_review_native  # noqa: E402
from scripts.verify.workstation_component_inventory import (  # noqa: E402
    FRAMES,
    LINK_MESH,
    LINK_PARENTS,
    capture_inventory,
    digest,
    iter_motion_samples,
    require_source,
)

CANDIDATE_MESH = "EC78_capillary_links_rebuilt"


def _write(path: Path, payload: object) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)


def rebuild_family(inventory: Mapping[str, object], family: str, output: Path) -> None:
    import bpy

    if family != LINK_MESH or inventory["mesh"] != family:
        raise ValueError("unsupported or mismatched link mesh family")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    _, selected_digest = selected_review_native(ROOT)
    require_source(digest(Path(bpy.data.filepath)), selected_digest)
    require_source(str(inventory["source_sha256"]), selected_digest)
    mesh = bpy.data.meshes[family]
    module = output.with_name("capillary-link-module.blend")
    if module.exists() or module.is_symlink() or module == output:
        raise FileExistsError(module)
    bpy.data.libraries.write(str(module), {mesh})
    with bpy.data.libraries.load(str(module), link=False) as (available, loaded):
        if available.meshes != [family]:
            raise ValueError("module must contain exactly the source mesh")
        loaded.meshes = [family]
    (rebuilt,) = loaded.meshes
    if rebuilt is None or rebuilt == mesh:
        raise ValueError("module did not produce a new local mesh")
    rebuilt.name = CANDIDATE_MESH
    for name in LINK_PARENTS:
        bpy.context.scene.objects[name].data = rebuilt
    if bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=False) != {"FINISHED"}:
        raise ValueError("candidate save failed")


def verify_candidate(expected: Mapping[str, object], source_sha256: str) -> dict[str, object]:
    observed = capture_inventory(source_sha256)
    require_source(str(expected["source_sha256"]), source_sha256)
    if observed["mesh"] != CANDIDATE_MESH or observed["mesh_users"] != sorted(LINK_PARENTS):
        raise ValueError("rebuilt mesh must be shared by exactly the four capillary roles")
    for field in ("roles", "non_target", "samples"):
        if json.dumps(observed[field], sort_keys=True) != json.dumps(
            expected[field], sort_keys=True
        ):
            raise ValueError(f"reopened candidate differs in {field}")
    return {
        "source_sha256": source_sha256,
        "roles": sorted(LINK_PARENTS),
        "frames": FRAMES,
        "lines_per_frame": 4,
        "link_world_matrix_max_delta": 0,
        "line_world_control_max_delta": 0,
    }


def compare_motion(
    expected: Iterable[tuple[float, object]], observed: Iterable[tuple[float, object]]
) -> int:
    count = 0
    for reference, candidate in zip_longest(expected, observed):
        if reference is None or candidate is None or reference[0] != candidate[0]:
            raise ValueError("timeline frame coverage differs")
        if reference[1] != candidate[1]:
            raise ValueError(f"timeline state differs at frame {reference[0]}")
        count += 1
    if count == 0:
        raise ValueError("timeline coverage is empty")
    return count


def _motion_fingerprints(start: int, end: int) -> Iterator[tuple[float, str]]:
    for frame, sample in iter_motion_samples(index / 2 for index in range(2 * start, 2 * end + 1)):
        encoded = json.dumps(sample, sort_keys=True, allow_nan=False).encode()
        yield frame, sha256(encoded).hexdigest()


def _run_timeline(mode: str, directory: Path, loaded: Path, source_sha256: str) -> None:
    import bpy

    start, end = bpy.context.scene.frame_start, bpy.context.scene.frame_end
    baseline = directory / "timeline-baseline.jsonl"
    if mode == "timeline-baseline":
        require_source(digest(loaded), source_sha256)
        with baseline.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps({"source_sha256": source_sha256, "range": [start, end]}) + "\n")
            for row in _motion_fingerprints(start, end):
                stream.write(json.dumps(row) + "\n")
        return

    receipt = json.loads((directory / "reopen.json").read_bytes())
    candidate_sha = digest(loaded)
    require_source(receipt["source_sha256"], source_sha256)
    if receipt["candidate_sha256"] != candidate_sha:
        raise ValueError("timeline candidate does not match independent reopen receipt")
    with baseline.open(encoding="utf-8") as stream:
        header = json.loads(next(stream))
        require_source(header["source_sha256"], source_sha256)
        if header["range"] != [start, end]:
            raise ValueError("timeline frame coverage differs")
        count = compare_motion(
            ((row[0], row[1]) for row in map(json.loads, stream)), _motion_fingerprints(start, end)
        )
    result = {
        "source_sha256": source_sha256,
        "candidate_sha256": candidate_sha,
        "baseline_sha256": digest(baseline),
        "range": [start, end],
        "sample_count": count,
        "step_frames": 0.5,
        "roles": sorted(LINK_PARENTS),
        "exact_match": True,
    }
    _write(directory / "timeline-compare.json", result)
    print(json.dumps(result, ensure_ascii=False))


def main() -> None:
    import bpy

    from scripts.verify.native_revision_fixture import assert_factory_isolated

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode", choices=("build", "verify", "timeline-baseline", "timeline-compare")
    )
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    assert_factory_isolated()
    _, expected = selected_review_native(ROOT)
    loaded = Path(bpy.data.filepath)
    if args.mode.startswith("timeline-"):
        _run_timeline(args.mode, args.directory, loaded, expected)
        return
    if args.mode == "build":
        require_source(digest(loaded), expected)
        args.directory.mkdir()
        inventory = capture_inventory(expected)
        source, _ = selected_review_native(ROOT)
        manifest = json.loads((source.parent / "SHA256.json").read_bytes())
        parts = {
            key: value
            for key, value in manifest.items()
            if Path(key).name.startswith("V89_LINK150__")
        }
        if (
            len(parts) != 8
            or len(set(parts.values())) != 1
            or any(digest(source.parent / path) != sha for path, sha in parts.items())
        ):
            raise ValueError("formal link STL set differs from selected manifest")
        inventory["formal_family_stls"] = parts
        _write(args.directory / "inventory.json", inventory)
        rebuild_family(inventory, LINK_MESH, args.directory / "capillary-link-candidate.blend")
    else:
        baseline = json.loads((args.directory / "inventory.json").read_bytes())
        receipt = verify_candidate(baseline, expected)
        receipt["candidate_sha256"] = digest(loaded)
        _write(args.directory / "reopen.json", receipt)
        print(json.dumps(receipt, ensure_ascii=False))


if __name__ == "__main__":
    main()
