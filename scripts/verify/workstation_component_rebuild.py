"""Build or independently verify the first EC78 capillary-link candidate."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping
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


def main() -> None:
    import bpy

    from scripts.verify.native_revision_fixture import assert_factory_isolated

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("build", "verify"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    assert_factory_isolated()
    _, expected = selected_review_native(ROOT)
    loaded = Path(bpy.data.filepath)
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
