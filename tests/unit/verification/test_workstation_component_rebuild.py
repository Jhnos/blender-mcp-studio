import pytest

from scripts.verify.workstation_component_inventory import (
    LINK_PARENTS,
    require_link_parents,
    require_source,
)


def test_wrong_release_is_rejected() -> None:
    require_source("r4", "r4")
    with pytest.raises(ValueError, match="source SHA-256"):
        require_source("r2", "r4")


def test_wrong_controller_is_rejected_even_if_all_controllers_exist() -> None:
    require_link_parents(LINK_PARENTS)
    with pytest.raises(ValueError, match="S_capillary_upper.*parent controller"):
        require_link_parents(
            {**LINK_PARENTS, "S_capillary_upper": LINK_PARENTS["S_capillary_upper_follower"]}
        )


def test_timeline_rejects_changed_or_missing_half_frame() -> None:
    from scripts.verify.workstation_component_rebuild import compare_motion

    expected = [(1.0, {"lines": [0]}), (1.5, {"lines": [1]})]
    assert compare_motion(iter(expected), iter(expected)) == 2
    with pytest.raises(ValueError, match="1.5"):
        compare_motion(iter(expected), iter([(1.0, {"lines": [0]}), (1.5, {"lines": [2]})]))
    with pytest.raises(ValueError, match="coverage"):
        compare_motion(iter(expected), iter(expected[:1]))


def test_both_arm_scope_rejects_same_geometry_in_two_datablocks() -> None:
    from scripts.verify.workstation_component_inventory import BOTH_ARM_PARENTS, require_shared_mesh

    assert len(BOTH_ARM_PARENTS) == 8
    bindings = dict.fromkeys(BOTH_ARM_PARENTS, "shared")
    assert require_shared_mesh(bindings) == "shared"
    bindings["S_pH_temp_upper"] = "shared.001"
    with pytest.raises(ValueError, match="share one mesh"):
        require_shared_mesh(bindings)


def test_disk_family_requires_four_roles_and_separate_mother() -> None:
    from scripts.verify.workstation_component_inventory import (
        BOTH_ARM_PARENTS,
        DISK_PARENTS,
        component_meshes,
    )

    roles = dict.fromkeys(BOTH_ARM_PARENTS, "links") | dict.fromkeys(DISK_PARENTS, "disks")
    assert len(DISK_PARENTS) == 4
    assert component_meshes(roles) == ("links", "disks")
    with pytest.raises(ValueError, match="share one mesh"):
        component_meshes({**roles, next(iter(DISK_PARENTS)): "split"})
    with pytest.raises(ValueError, match="separate"):
        component_meshes(dict.fromkeys(roles, "links"))


def test_registered_export_rejects_candidate_drift_before_reusing_canonical_bytes() -> None:
    from scripts.verify.workstation_component_export import require_unchanged_surface

    vertices = [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0]]
    original = {"vertices": vertices, "faces": [[0, 1, 0]]}
    require_unchanged_surface(original, original)
    with pytest.raises(ValueError, match="local surface"):
        require_unchanged_surface(
            original, {**original, "vertices": [[0.0, 0.0, 0.0], [1.000001, 0, 0]]}
        )


def test_remaining_family_refuses_same_geometry_with_different_mesh_attributes() -> None:
    from scripts.verify.workstation_component_inventory import require_equivalent_mesh_state

    require_equivalent_mesh_state({"left": ("geometry", "uv-a"), "right": ("geometry", "uv-a")})
    with pytest.raises(ValueError, match="mesh data differ"):
        require_equivalent_mesh_state({"left": ("geometry", "uv-a"), "right": ("geometry", "uv-b")})


def test_wrist_coverage_rejects_omitted_assembly_with_all_scene_objects_present() -> None:
    from scripts.verify.workstation_wrist_modules import require_assembly_coverage

    expected = {
        "DST": {"socket", "cartridge", "cap"},
        "three-probe": {"tri_socket", "tri_cartridge"},
    }
    rebuilt = set().union(*expected.values())
    require_assembly_coverage(expected, rebuilt)
    with pytest.raises(ValueError, match=r"DST: cap, cartridge, socket"):
        require_assembly_coverage(expected, rebuilt - expected["DST"])


def test_wrist_fit_covers_nested_probe_and_rejects_a_missing_root() -> None:
    from scripts.verify.workstation_wrist_fit import cartridge_roles

    parents = {"cartridge": "wrist", "probe": "cartridge", "neck": "probe", "socket": "wrist"}
    assert cartridge_roles(parents, "cartridge") == ["cartridge", "probe", "neck"]
    with pytest.raises(ValueError, match="missing cartridge root"):
        cartridge_roles(parents, "absent")


def test_wrist_fit_requires_seating_and_the_unreleased_latch_control() -> None:
    from scripts.verify.workstation_wrist_fit import TRAVEL_MM, verify_pair

    cartridge = dict.fromkeys(TRAVEL_MM, 0.0)
    cartridge.update({0.5: 0.12, 1: 0.47, 2: 0.55})
    other = dict.fromkeys(TRAVEL_MM, 0.0)
    roles = ["cartridge", "probe"]
    verify_pair(roles, {"cartridge": cartridge, "probe": other})
    with pytest.raises(ValueError, match="probe"):
        verify_pair(roles, {"cartridge": cartridge})
    with pytest.raises(ValueError, match="0 mm"):
        verify_pair(roles, {"cartridge": cartridge, "probe": {**other, 0: 0.2}})
    with pytest.raises(ValueError, match="stop"):
        verify_pair(roles, {"cartridge": other, "probe": other})
