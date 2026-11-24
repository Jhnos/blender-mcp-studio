import pytest

from src.verification.mesh_integrity import bounded_sides, require_triangle_surface


@pytest.mark.parametrize("centres", [((-30.5, -20), (-9.5, -20)), ((5, -17),)])
def test_integral_raised_pads_have_open_bores_and_recessed_base(centres):
    from src.core.domain.insert_support_mesh import support_mesh

    surface = support_mesh(centres, (-42, 17, -37, 18), 2.4, 4.7, 5, 8)
    require_triangle_surface(surface)
    for x, y in centres:
        assert bounded_sides(
            surface,
            [(x, y, 2), (x + 3.5, y, 2), (x + 3.5, y, 12.99), (x + 3.5, y, 13.01), (x + 6, y, 7.4)],
        ) == (-1, 1, 1, -1, -1)


def test_plain_support_cannot_pass_as_a_located_workpiece():
    """All four lateral displacement controls must hit material on a located nest."""
    from src.core.domain.insert_support_mesh import support_mesh

    base = support_mesh(
        ((-30.5, -20.0), (-9.5, -20.0)), (-42.0, 16.1, -37.0, -5.0), 2.4, 4.7, 5.0, 8.0
    )
    stop_probes = [
        (-36.6, -20.0, 16.0),
        (10.7, -28.0, 16.0),
        (-28.0, -10.4, 16.0),
        (-28.0, -29.6, 16.0),
    ]
    assert bounded_sides(base, stop_probes) == (-1, -1, -1, -1)


@pytest.mark.parametrize("case", ["interfering", "corrected"])
def test_saved_cartridge_rejects_web_collision_that_point_samples_miss(case, monkeypatch):
    import gzip
    import json
    from pathlib import Path

    from src.adapters.generation.insert_support_candidate import (
        LOCATORS,
        PADS,
        InsertSupportCandidate,
    )
    from src.core.domain.model_workflow import ModelArtifact, ModelWorkflowError

    fixture = (
        Path(__file__).resolve().parents[2] / "fixtures" / "insert_support" / (case + ".json.gz")
    )
    proof = json.loads(gzip.decompress(fixture.read_bytes()))
    candidate = object.__new__(InsertSupportCandidate)
    monkeypatch.setattr(candidate, "_read", lambda artifact: proof)
    locators = list(LOCATORS["cartridge"])
    if case == "interfering":
        locators[1] = (0, -4.0, 1, -17.0)
    values = {
        "reference": proof["reference"],
        "locators": locators,
        "pads": PADS["cartridge"][0],
        "locator_height_mm": 18.0,
    }
    artifact = ModelArtifact("fixture", proof["candidate_sha256"], "fixture")
    if case == "interfering":
        with pytest.raises(ModelWorkflowError, match="above_0.02"):
            candidate._check_geometry(artifact, values)
    else:
        candidate._check_geometry(artifact, values)
