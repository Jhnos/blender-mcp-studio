"""Registered source identity is enforced without invoking Blender."""

from dataclasses import replace

import pytest

from src.core.domain.model_workflow import ModelWorkflowError


async def test_registered_source_rechecks_native_and_complete_manifest(tmp_path):
    from src.adapters.artifacts.model_source_catalog import FileModelSourceCatalog
    from src.core.domain.model_source import ModelSourceDefinition

    incoming = tmp_path / "approved"
    incoming.mkdir()
    native = incoming / "candidate.blend"
    native.write_bytes(b"source-fixture-bytes-not-a-native-Blender-qualification")
    catalog = FileModelSourceCatalog(tmp_path / "catalog", approved_roots=(incoming,))
    definition = ModelSourceDefinition(
        "source-a",
        "Static source",
        1,
        (("host", "PART_host"),),
        "datum-a",
        ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0)),
    )
    reference = await catalog.register(native, definition)
    assert reference.source_id == "source-a" and reference.roles == ("host",)
    await catalog.validate(reference)
    with pytest.raises(ModelWorkflowError, match="role"):
        await catalog.validate(replace(reference, roles=("different-host",)))
    with pytest.raises(ModelWorkflowError, match="SHA|fingerprint"):
        await catalog.validate(replace(reference, native_sha256="0" * 64))
    with pytest.raises(ModelWorkflowError, match="datum|pose"):
        await catalog.validate(replace(reference, datum="wrong-datum"))
    with pytest.raises(ModelWorkflowError, match="already|exists"):
        await catalog.register(native, definition)
    (tmp_path / "catalog" / "source-a" / "source.blend").write_bytes(b"changed")
    with pytest.raises(ModelWorkflowError, match="fingerprint|SHA"):
        await catalog.validate(reference)


async def test_registration_rejects_symlink_and_outside_approved_root(tmp_path):
    from src.adapters.artifacts.model_source_catalog import FileModelSourceCatalog
    from src.core.domain.model_source import ModelSourceDefinition

    root = tmp_path / "approved"
    root.mkdir()
    outside = tmp_path / "unapproved.blend"
    outside.write_bytes(b"unapproved")
    alias = root / "alias.blend"
    alias.symlink_to(outside)
    catalog = FileModelSourceCatalog(tmp_path / "catalog", approved_roots=(root,))
    definition = ModelSourceDefinition(
        "source-a",
        "Static source",
        1,
        (("host", "PART_host"),),
        "datum-a",
        ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0)),
    )
    for path in [outside, alias]:
        with pytest.raises(ModelWorkflowError, match="approved|symlink"):
            await catalog.register(path, definition)


@pytest.mark.parametrize(
    "field,value",
    [
        ("source_id", "../escape"),
        ("roles", ()),
        ("roles", ("host", "host")),
        ("frame", True),
        ("units", "metres"),
        ("native_sha256", "not-a-sha"),
    ],
)
def test_source_reference_rejects_ambiguous_identity(field, value):
    from src.core.domain.model_source import ModelSourceReference

    fields = dict(
        source_id="source-a",
        manifest_sha256="a" * 64,
        native_sha256="b" * 64,
        scene="Static source",
        frame=1,
        roles=("host",),
        datum="datum-a",
        units="mm",
    )
    fields[field] = value
    with pytest.raises(ModelWorkflowError):
        ModelSourceReference(**fields)


async def test_registration_rejects_symlinked_approved_root(tmp_path):
    from src.adapters.artifacts.model_source_catalog import FileModelSourceCatalog
    from src.core.domain.model_source import ModelSourceDefinition

    real = tmp_path / "outside-approved"
    real.mkdir()
    (real / "source.blend").write_bytes(b"source fixture only")
    alias = tmp_path / "approved"
    alias.symlink_to(real, target_is_directory=True)
    catalog = FileModelSourceCatalog(tmp_path / "catalog", approved_roots=(alias,))
    definition = ModelSourceDefinition(
        "source-a",
        "Static source",
        1,
        (("host", "PART_host"),),
        "datum-a",
        ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0)),
    )
    with pytest.raises(ModelWorkflowError, match="symlink"):
        await catalog.register(alias / "source.blend", definition)


@pytest.mark.parametrize(
    "matrix",
    [
        ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, -1.0, 0.0), (0.0, 0.0, 0.0, 1.0)),
        ((2.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0)),
        (
            (1.0, 0.0, 0.0, float("nan")),
            (0.0, 1.0, 0.0, 0.0),
            (0.0, 0.0, 1.0, 0.0),
            (0.0, 0.0, 0.0, 1.0),
        ),
        ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (1.0, 0.0, 0.0, 1.0)),
    ],
)
def test_datum_rejects_mirror_scale_nonfinite_or_projective_coordinates(matrix):
    from src.core.domain.model_source import ModelSourceDefinition

    with pytest.raises(ModelWorkflowError, match="datum"):
        ModelSourceDefinition("source-a", "Static", 1, (("host", "PART_host"),), "datum-a", matrix)


async def test_registration_cli_uses_configured_roots_and_never_claims_model_acceptance(
    tmp_path, monkeypatch
):
    import json
    from dataclasses import asdict
    from types import SimpleNamespace

    from scripts import register_model_source as cli
    from src.core.domain.model_source import ModelSourceDefinition

    incoming = tmp_path / "input"
    incoming.mkdir()
    native = incoming / "source.blend"
    native.write_bytes(b"identity-fixture-not-a-native-qualification")
    definition = ModelSourceDefinition(
        "cli-source",
        "Static",
        1,
        (("host", "PART_host"),),
        "datum-a",
        ((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0), (0.0, 0.0, 0.0, 1.0)),
    )
    definition_file = tmp_path / "definition.json"
    definition_file.write_text(json.dumps(asdict(definition)))
    monkeypatch.setattr(
        cli,
        "load_tools_config",
        lambda: SimpleNamespace(
            design_runs_dir=tmp_path / "runs",
            artifact_roots=(incoming,),
        ),
    )
    result = await cli.register(native, definition_file)
    assert result["native_source"]["source_id"] == "cli-source"
    assert result["qualification"] == "file_identity_only_not_native_geometry_or_design_acceptance"
    assert (
        tmp_path / "runs/model-sources/cli-source/source.blend"
    ).read_bytes() == native.read_bytes()
    with pytest.raises(ModelWorkflowError, match="already"):
        await cli.register(native, definition_file)


async def test_manifest_metadata_change_does_not_inherit_old_reference(tmp_path):
    import json

    from src.adapters.artifacts.model_source_catalog import FileModelSourceCatalog
    from src.core.domain.model_source import ModelSourceDefinition

    native = tmp_path / "input.blend"
    native.write_bytes(b"unit-source-identity-only")
    catalog = FileModelSourceCatalog(tmp_path / "catalog", approved_roots=(tmp_path,))
    ref = await catalog.register(
        native,
        ModelSourceDefinition(
            "source-a",
            "Static",
            1,
            (("host", "PART_host"),),
            "datum-a",
            (
                (1.0, 0.0, 0.0, 0.0),
                (0.0, 1.0, 0.0, 0.0),
                (0.0, 0.0, 1.0, 0.0),
                (0.0, 0.0, 0.0, 1.0),
            ),
        ),
    )
    path = tmp_path / "catalog/source-a/manifest.json"
    value = json.loads(path.read_text())
    value["definition"]["world_from_datum_m"][0][3] = 0.001
    path.write_text(json.dumps(value))
    with pytest.raises(ModelWorkflowError, match="manifest fingerprint"):
        await catalog.validate(ref)
