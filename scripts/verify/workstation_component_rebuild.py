"""Build or independently verify EC78 link candidates."""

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
    BOTH_ARM_PARENTS,
    DISK_PARENTS,
    FRAMES,
    LINK_MESH,
    LINK_PARENTS,
    REPEAT_FAMILIES,
    REPEAT_PARENTS,
    REPEAT_ROLES,
    capture_inventory,
    digest,
    iter_motion_samples,
    repeat_mesh_state,
    require_equivalent_mesh_state,
    require_source,
)
from scripts.verify.workstation_wrist_modules import (  # noqa: E402
    WRIST_ASSEMBLY_ROOTS,
    check_wrist_coverage,
    extract_wrists,
    integrate_wrists,
    verify_wrist_modules,
    wrist_members,
)

CANDIDATE_MESH = "EC78_capillary_links_rebuilt"
DISK_MESH = "V89_same_keyed_disk"
CANDIDATE_DISK_MESH = "EC78_keyed_disks_rebuilt"


def _write(path: Path, payload: object) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)


def _reload_mesh(source: str, target: str, module: Path, roles: Iterable[str]) -> None:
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
    rebuilt.name = target
    for name in roles:
        bpy.context.scene.objects[name].data = rebuilt


def rebuild_family(
    inventory: Mapping[str, object],
    family: str,
    output: Path,
    parents: Mapping[str, str | None] = LINK_PARENTS,
) -> None:
    import bpy

    if family != LINK_MESH or inventory["mesh"] != family:
        raise ValueError("unsupported or mismatched link mesh family")
    with_disks = DISK_PARENTS.keys() <= parents.keys()
    if with_disks and inventory.get("disk_mesh") != DISK_MESH:
        raise ValueError("mismatched keyed disk family")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    _, selected_digest = selected_review_native(ROOT)
    require_source(digest(Path(bpy.data.filepath)), selected_digest)
    require_source(str(inventory["source_sha256"]), selected_digest)
    module = output.with_name(output.name.replace("-candidate.blend", "-module.blend"))
    if module == output:
        raise ValueError("expected -candidate.blend output filename")
    _reload_mesh(
        family,
        CANDIDATE_MESH,
        module,
        (name for name in parents if name not in DISK_PARENTS and name not in REPEAT_ROLES),
    )
    if with_disks:
        _reload_mesh(
            DISK_MESH,
            CANDIDATE_DISK_MESH,
            output.with_name("keyed-disk-module.blend"),
            DISK_PARENTS,
        )
    if parents.keys() >= REPEAT_ROLES:
        for family_roles in REPEAT_FAMILIES:
            objects = [bpy.context.scene.objects[name] for name in family_roles]
            require_equivalent_mesh_state({obj.name: repeat_mesh_state(obj) for obj in objects})
            mother = objects[0].data
            for obj in objects[1:]:
                obj.data = mother
    if bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=False) != {"FINISHED"}:
        raise ValueError("candidate save failed")


def verify_candidate(
    expected: Mapping[str, object],
    source_sha256: str,
    parents: Mapping[str, str | None] = LINK_PARENTS,
) -> dict[str, object]:
    observed = capture_inventory(source_sha256, parents)
    require_source(str(expected["source_sha256"]), source_sha256)
    if observed["mesh"] != CANDIDATE_MESH or observed["mesh_users"] != sorted(
        parents.keys() - DISK_PARENTS.keys() - REPEAT_ROLES
    ):
        raise ValueError("rebuilt mesh must be shared by exactly the selected link roles")
    if DISK_PARENTS.keys() <= parents.keys() and (
        observed["disk_mesh"] != CANDIDATE_DISK_MESH
        or observed["disk_mesh_users"] != sorted(DISK_PARENTS)
    ):
        raise ValueError("rebuilt disk mesh must be shared by exactly the four keyed roles")
    if parents.keys() >= REPEAT_ROLES:
        import bpy

        for family in REPEAT_FAMILIES:
            meshes = {bpy.context.scene.objects[name].data.name for name in family}
            if len(meshes) != 1:
                raise ValueError(f"repeated roles must share one mesh: {family[0]}")
    for field in ("roles", "non_target", "samples"):
        if json.dumps(observed[field], sort_keys=True) != json.dumps(
            expected[field], sort_keys=True
        ):
            raise ValueError(f"reopened candidate differs in {field}")
    return {
        "source_sha256": source_sha256,
        "roles": sorted(parents),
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


def _motion_fingerprints(
    start: int, end: int, parents: Mapping[str, str | None]
) -> Iterator[tuple[float, str]]:
    for frame, sample in iter_motion_samples(
        (index / 2 for index in range(2 * start, 2 * end + 1)), parents
    ):
        encoded = json.dumps(sample, sort_keys=True, allow_nan=False).encode()
        yield frame, sha256(encoded).hexdigest()


def _run_timeline(
    mode: str, directory: Path, loaded: Path, source_sha256: str, parents: Mapping[str, str | None]
) -> None:
    import bpy

    start, end = bpy.context.scene.frame_start, bpy.context.scene.frame_end
    baseline = directory / "timeline-baseline.jsonl"
    if mode == "timeline-baseline":
        require_source(digest(loaded), source_sha256)
        with baseline.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps({"source_sha256": source_sha256, "range": [start, end]}) + "\n")
            for row in _motion_fingerprints(start, end, parents):
                stream.write(json.dumps(row) + "\n")
        return

    receipt = json.loads((directory / "reopen.json").read_bytes())
    candidate_sha = digest(loaded)
    require_source(receipt["source_sha256"], source_sha256)
    if receipt["roles"] != sorted(parents):
        raise ValueError("timeline role scope differs from independent reopen receipt")
    if receipt["candidate_sha256"] != candidate_sha:
        raise ValueError("timeline candidate does not match independent reopen receipt")
    with baseline.open(encoding="utf-8") as stream:
        header = json.loads(next(stream))
        require_source(header["source_sha256"], source_sha256)
        if header["range"] != [start, end]:
            raise ValueError("timeline frame coverage differs")
        count = compare_motion(
            ((row[0], row[1]) for row in map(json.loads, stream)),
            _motion_fingerprints(start, end, parents),
        )
    result = {
        "source_sha256": source_sha256,
        "candidate_sha256": candidate_sha,
        "baseline_sha256": digest(baseline),
        "range": [start, end],
        "sample_count": count,
        "step_frames": 0.5,
        "roles": sorted(parents),
        "exact_match": True,
    }
    _write(directory / "timeline-compare.json", result)
    print(json.dumps(result, ensure_ascii=False))


def _run_wrist_timeline(mode: str, directory: Path, loaded: Path, expected: str) -> None:
    roles = {**BOTH_ARM_PARENTS, **DISK_PARENTS, **REPEAT_PARENTS}
    for assembly in WRIST_ASSEMBLY_ROOTS:
        roles.update(dict.fromkeys(wrist_members(assembly)))
    roles["CANDIDATE_EC_lower_clip"] = None
    start, end = 1, 8341
    samples = _motion_fingerprints(start, end, roles)
    baseline = directory / "wrist-baseline.jsonl"
    header = {"formal_sha256": expected, "roles": sorted(roles)}
    if mode == "wrist-baseline":
        require_source(digest(loaded), expected)
        with baseline.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(header) + "\n")
            for row in samples:
                stream.write(json.dumps(row) + "\n")
        return
    if loaded.resolve() != (directory / "EC78-wrist-integrated-candidate.blend").resolve():
        raise ValueError("load the integrated wrist candidate before comparing")
    with baseline.open(encoding="utf-8") as stream:
        if json.loads(next(stream)) != header:
            raise ValueError("wrist baseline source or role scope differs")
        count = compare_motion(((row[0], row[1]) for row in map(json.loads, stream)), samples)
    _write(
        directory / "integrated.json",
        {
            **header,
            "candidate_sha256": digest(loaded),
            "baseline_sha256": digest(baseline),
            "samples": count,
            "four_lines": True,
            "exact_match": True,
        },
    )


def main() -> None:
    import bpy

    from scripts.verify.native_revision_fixture import assert_factory_isolated

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode",
        choices=(
            "build",
            "verify",
            "timeline-baseline",
            "timeline-compare",
            "capture-surfaces",
            "wrist-coverage",
            "wrist-extract",
            "wrist-verify",
            "wrist-integrate",
            "wrist-baseline",
            "wrist-compare",
        ),
    )
    parser.add_argument("directory", type=Path)
    parser.add_argument("--both-arms", action="store_true")
    parser.add_argument("--with-keyed-disks", action="store_true")
    parser.add_argument("--with-repeats", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    assert_factory_isolated()
    parents: Mapping[str, str | None] = BOTH_ARM_PARENTS if args.both_arms else LINK_PARENTS
    stem = "both-arm-link" if args.both_arms else "capillary-link"
    if args.with_keyed_disks:
        if not args.both_arms:
            parser.error("--with-keyed-disks requires --both-arms")
        parents = {**parents, **DISK_PARENTS}
        stem = "both-arm-links-and-disks"
    if args.with_repeats:
        if not args.with_keyed_disks:
            parser.error("--with-repeats requires --with-keyed-disks")
        parents = {**parents, **REPEAT_PARENTS}
        stem = "all-repeatable-components"
    _, expected = selected_review_native(ROOT)
    loaded = Path(bpy.data.filepath)
    if args.mode == "wrist-coverage":
        check_wrist_coverage(args.directory, loaded, expected)
        return
    if args.mode == "wrist-integrate":
        integrate_wrists(args.directory, loaded, expected)
        return
    if args.mode in {"wrist-baseline", "wrist-compare"}:
        _run_wrist_timeline(args.mode, args.directory, loaded, expected)
        return
    if args.mode == "wrist-extract":
        extract_wrists(args.directory, loaded, expected)
        return
    if args.mode == "wrist-verify":
        verify_wrist_modules(args.directory, loaded, expected)
        return
    if args.mode == "capture-surfaces":
        from scripts.verify.native_scene_oracle import mesh_surface_mm

        print(
            "SURFACES:"
            + json.dumps(
                {
                    "sha256": digest(loaded),
                    "surfaces": {
                        name: mesh_surface_mm(bpy.context.scene.objects[name]) for name in parents
                    },
                },
                allow_nan=False,
            )
        )
        return
    if args.mode.startswith("timeline-"):
        _run_timeline(args.mode, args.directory, loaded, expected, parents)
        return
    if args.mode == "build":
        require_source(digest(loaded), expected)
        args.directory.mkdir()
        inventory = capture_inventory(expected, parents)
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
        if args.with_keyed_disks:
            disks = {
                key: value
                for key, value in manifest.items()
                if Path(key).name.startswith("V89_KEYED_DISK__")
            }
            if (
                len(disks) != 4
                or len(set(disks.values())) != 1
                or any(digest(source.parent / path) != sha for path, sha in disks.items())
            ):
                raise ValueError("formal keyed disk STL set differs from selected manifest")
            inventory["formal_disk_stls"] = disks
        _write(args.directory / "inventory.json", inventory)
        rebuild_family(inventory, LINK_MESH, args.directory / f"{stem}-candidate.blend", parents)
    else:
        baseline = json.loads((args.directory / "inventory.json").read_bytes())
        receipt = verify_candidate(baseline, expected, parents)
        receipt["candidate_sha256"] = digest(loaded)
        _write(args.directory / "reopen.json", receipt)
        print(json.dumps(receipt, ensure_ascii=False))


if __name__ == "__main__":
    main()
