from __future__ import annotations

from dataclasses import replace

import pytest

from src.core.domain.model_workflow import (
    DesignFact,
    ModelArtifact,
    ModelBasis,
    ModelWorkflowError,
    ResearchSource,
    ReviewFinding,
    ReviewSubmission,
)
from src.core.use_cases.model_workflow import ModelWorkflowService


class Store:
    def __init__(self):
        self.rows = {}

    async def create(self, record):
        self.rows[record.workflow_id] = record

    async def get(self, ident):
        return self.rows.get(ident)

    async def save(self, record, expected_revision):
        if self.rows[record.workflow_id].revision != expected_revision:
            raise ModelWorkflowError("stale workflow revision")
        self.rows[record.workflow_id] = record


class Candidate:
    def __init__(self):
        self.builds = 0
        self.tampered = False

    async def build(self, basis, workflow_id):
        self.builds += 1
        return ModelArtifact("a" * 32, "b" * 64, "c" * 64)

    async def evidence(self, artifact):
        if self.tampered:
            raise ModelWorkflowError("candidate fingerprint changed")
        return {
            "candidate_sha256": artifact.candidate_sha256,
            "part_views": ["part-front", "part-back"],
            "static_views": ["static-front"],
            "objects": ["holder", "bearing"],
            "metrics": {"numeric_checks": "pass"},
        }

    async def image(self, artifact, name):
        return b"PNG"


def sources():
    return tuple(
        ResearchSource(
            k,
            k,
            "https://example.org/" + k if k != "repo" else "repo://scripts",
            "2026-11-22",
            "Reference read and limits recorded here.",
        )
        for k in ["manufacturer", "industry", "reuse", "repo"]
    )


def basis():
    values = [
        ("bearing_outer_diameter_mm", 22, "reference"),
        ("bearing_bore_mm", 8, "reference"),
        ("bearing_width_mm", 7, "reference"),
        ("diametral_clearance_mm", 0.4, "design"),
        ("wall_mm", 3, "design"),
        ("floor_mm", 3, "design"),
    ]
    return ModelBasis(
        tuple(
            DesignFact(
                n, v, "manufacturer", c, "Named nominal reference or declared design choice."
            )
            for n, v, c in values
        ),
        ("Actual load and printed fit pending.",),
        "Digital static inspection cradle, no load rating.",
        "Material is unqualified.",
    )


async def prepared():
    port = Candidate()
    service = ModelWorkflowService(Store(), port)
    state = await service.start("bearing-cup", "608 reference inspection cradle")
    state = await service.research(state["workflow_id"], state["revision"], sources())
    state = await service.basis(state["workflow_id"], state["revision"], basis())
    return service, port, state


async def test_build_before_research_is_blocked_without_touching_blender():
    p = Candidate()
    s = ModelWorkflowService(Store(), p)
    w = await s.start("bearing-cup", "New inspection cradle")
    with pytest.raises(ModelWorkflowError, match="research"):
        await s.build(w["workflow_id"], w["revision"])
    assert p.builds == 0


async def test_missing_baseline_dimension_and_stale_revision_are_rejected():
    s, p, w = await prepared()
    with pytest.raises(ModelWorkflowError, match="revision"):
        await s.build(w["workflow_id"], 0)
    s2 = ModelWorkflowService(Store(), p)
    x = await s2.start("bearing-cup", "No dimension source")
    x = await s2.research(x["workflow_id"], x["revision"], sources())
    with pytest.raises(ModelWorkflowError, match="bearing_width"):
        await s2.basis(x["workflow_id"], x["revision"], replace(basis(), facts=basis().facts[:2]))
    assert p.builds == 0


async def test_scripts_green_cannot_skip_llm_or_show_static_evidence():
    s, p, w = await prepared()
    w = await s.build(w["workflow_id"], w["revision"])
    assert w["stage"] == "part_review"
    with pytest.raises(ModelWorkflowError, match="part"):
        await s.open_evidence(w["workflow_id"], w["revision"], "static", "reviewer-a")
    assert w["qualification"] == "digital_static_candidate_only"


def review(w, stage, context, role, verdict="pass"):
    crits = ["integrity", "features"] if stage == "part" else ["fit", "use"]
    view = "part-front" if stage == "part" else "static-front"
    return ReviewSubmission(
        stage,
        context,
        role,
        "b" * 64,
        tuple(
            ReviewFinding(
                c,
                verdict,
                "Observed whole native shape and interfaces.",
                "Alternative inspected; measurement only supports its scope.",
                (view,),
            )
            for c in crits
        ),
    )


async def submit(s, w, stage, context, role, verdict="pass"):
    w = await s.open_evidence(w["workflow_id"], w["revision"], stage, context)
    return await s.review(w["workflow_id"], w["revision"], review(w, stage, context, role, verdict))


async def test_two_contexts_and_real_observation_receipts_required_then_static_only():
    s, p, w = await prepared()
    w = await s.build(w["workflow_id"], w["revision"])
    with pytest.raises(ModelWorkflowError, match="evidence"):
        await s.review(w["workflow_id"], w["revision"], review(w, "part", "a", "primary"))
    w = await submit(s, w, "part", "a", "primary")
    assert w["stage"] == "part_review"
    with pytest.raises(ModelWorkflowError, match="context"):
        await s.review(w["workflow_id"], w["revision"], review(w, "part", "a", "independent"))
    w = await submit(s, w, "part", "b", "independent")
    assert w["stage"] == "static_review"
    w = await submit(s, w, "static", "c", "primary")
    w = await submit(s, w, "static", "d", "independent")
    assert w["stage"] == "static_reviewed"
    assert w["physical_qualification"] == "pending"
    assert p.builds == 1


async def test_failed_review_never_advances_and_tampering_blocks_followup():
    s, p, w = await prepared()
    w = await s.build(w["workflow_id"], w["revision"])
    w = await submit(s, w, "part", "a", "primary", "pending")
    w = await submit(s, w, "part", "b", "independent")
    assert w["stage"] == "part_review"
    p.tampered = True
    with pytest.raises(ModelWorkflowError, match="fingerprint"):
        await s.open_evidence(w["workflow_id"], w["revision"], "part", "c")


async def test_changed_image_after_observation_blocks_review():
    s, port, w = await prepared()
    w = await s.build(w["workflow_id"], w["revision"])
    w = await s.open_evidence(w["workflow_id"], w["revision"], "part", "a")

    async def corrupted_image(artifact, name):
        raise ModelWorkflowError("evidence image fingerprint changed")

    port.image = corrupted_image
    with pytest.raises(ModelWorkflowError, match="image fingerprint"):
        await s.review(w["workflow_id"], w["revision"], review(w, "part", "a", "primary"))


async def test_explicit_registered_recipe_uses_its_own_baseline_and_candidate():
    """Given another declared recipe, never validate/build it as a bearing cup."""
    from src.core.use_cases import model_workflow as module

    cup, nest = Candidate(), Candidate()
    checks = []

    def validate(model_basis, source_rows):
        checks.append((model_basis, source_rows))
        if {f.name for f in model_basis.facts} != {"support_pitch_mm"}:
            raise ModelWorkflowError("support_pitch_mm is required")

    registration = module.RegisteredModelRecipe(
        nest,
        validate,
        ("integrity", "support_faces", "relief"),
        ("fit", "use", "orientation"),
        contract_version="nest/v1",
    )
    service = ModelWorkflowService(Store(), cup, recipes={"insert-support-nest": registration})
    state = await service.start("insert-support-nest", "Source-bound support nest concept")
    assert state["criteria"]["part"] == ["integrity", "support_faces", "relief"]
    state = await service.research(state["workflow_id"], state["revision"], sources())
    with pytest.raises(ModelWorkflowError, match="support_pitch_mm"):
        await service.basis(state["workflow_id"], state["revision"], basis())
    support_basis = replace(
        basis(),
        facts=(
            DesignFact(
                "support_pitch_mm",
                21,
                "repo",
                "reference",
                "Pitch read from the selected native source.",
            ),
        ),
    )
    state = await service.basis(state["workflow_id"], state["revision"], support_basis)
    state = await service.build(state["workflow_id"], state["revision"])
    assert cup.builds == 0 and nest.builds == 1
    assert len(checks) == 3  # invalid baseline, valid baseline, recheck before dispatch
    assert state["stage"] == "part_review"
    assert state["physical_qualification"] == "pending"


async def test_unregistered_recipe_still_cannot_use_the_default_candidate():
    port = Candidate()
    service = ModelWorkflowService(Store(), port)
    with pytest.raises(ModelWorkflowError, match="unsupported"):
        await service.start("insert-support-nest", "No registered native adapter is present")
    assert port.builds == 0


async def test_recipe_specific_three_item_review_blocks_incomplete_and_pending():
    from src.core.use_cases.model_workflow import RegisteredModelRecipe

    cup, nest = Candidate(), Candidate()
    registration = RegisteredModelRecipe(
        nest,
        lambda b, s: None,
        ("integrity", "support", "relief"),
        ("fit", "use", "tool"),
        contract_version="nest/v1",
    )
    service = ModelWorkflowService(Store(), cup, recipes={"insert-support-nest": registration})
    state = await service.start("insert-support-nest", "Three explicit review obligations")
    state = await service.research(state["workflow_id"], state["revision"], sources())
    state = await service.basis(state["workflow_id"], state["revision"], basis())
    state = await service.build(state["workflow_id"], state["revision"])
    for context, role in [("primary-nest", "primary"), ("independent-nest", "independent")]:
        state = await service.open_evidence(
            state["workflow_id"], state["revision"], "part", context
        )
        findings = tuple(
            ReviewFinding(
                c,
                "pass",
                "Native part was actually observed.",
                "Check opposing view and the support interface.",
                ("part-front",),
            )
            for c in registration.part_criteria
        )
        submission = ReviewSubmission("part", context, role, "b" * 64, findings)
        with pytest.raises(ModelWorkflowError, match="criteria"):
            await service.review(
                state["workflow_id"], state["revision"], replace(submission, findings=findings[:2])
            )
        if role == "independent":
            submission = replace(
                submission, findings=(*findings[:2], replace(findings[2], verdict="pending"))
            )
        state = await service.review(state["workflow_id"], state["revision"], submission)
    assert state["stage"] == "part_review"
    assert cup.builds == 0 and nest.builds == 1


@pytest.mark.parametrize(
    "part,static",
    [
        ((), ("fit",)),
        (("integrity", "integrity"), ("fit",)),
        (("",), ("fit",)),
        (("integrity",), ()),
    ],
)
def test_recipe_registration_rejects_vacuous_or_ambiguous_criteria(part, static):
    from src.core.use_cases.model_workflow import RegisteredModelRecipe

    with pytest.raises(ModelWorkflowError, match="criteria"):
        ModelWorkflowService(
            Store(),
            Candidate(),
            recipes={
                "insert-support-nest": RegisteredModelRecipe(
                    Candidate(), lambda b, s: None, part, static, contract_version="nest/v1"
                )
            },
        )


async def test_recipe_contract_version_survives_restart_and_blocks_replacement():
    from src.core.use_cases.model_workflow import RegisteredModelRecipe

    store, cup, original, replacement = Store(), Candidate(), Candidate(), Candidate()
    contract = RegisteredModelRecipe(
        original, lambda b, s: None, ("integrity",), ("fit",), contract_version="nest/v1"
    )
    service = ModelWorkflowService(store, cup, recipes={"insert-support-nest": contract})
    state = await service.start("insert-support-nest", "Persisted adapter contract identity")
    state = await service.research(state["workflow_id"], state["revision"], sources())
    state = await service.basis(state["workflow_id"], state["revision"], basis())
    changed = ModelWorkflowService(
        store,
        cup,
        recipes={
            "insert-support-nest": replace(
                contract, candidate=replacement, contract_version="nest/v2"
            )
        },
    )
    with pytest.raises(ModelWorkflowError, match="contract.*changed"):
        await changed.build(state["workflow_id"], state["revision"])
    assert replacement.builds == 0 and original.builds == 0
    assert (await changed.get(state["workflow_id"]))["stage"] == "ready_to_build"
    same = ModelWorkflowService(store, cup, recipes={"insert-support-nest": contract})
    state = await same.build(state["workflow_id"], state["revision"])
    assert state["stage"] == "part_review" and original.builds == 1


@pytest.mark.parametrize("change", ["removed", "criteria"])
async def test_restarted_recipe_contract_fails_before_dispatch(change):
    from src.core.use_cases.model_workflow import RegisteredModelRecipe

    store, cup, nest = Store(), Candidate(), Candidate()
    registration = RegisteredModelRecipe(
        nest, lambda b, s: None, ("integrity",), ("fit",), "nest/v1"
    )
    service = ModelWorkflowService(store, cup, recipes={"insert-support-nest": registration})
    state = await service.start(
        "insert-support-nest", "Restart must not change the declared recipe"
    )
    state = await service.research(state["workflow_id"], state["revision"], sources())
    state = await service.basis(state["workflow_id"], state["revision"], basis())
    recipes = (
        {}
        if change == "removed"
        else {"insert-support-nest": replace(registration, part_criteria=("integrity", "support"))}
    )
    restarted = ModelWorkflowService(store, cup, recipes=recipes)
    with pytest.raises(ModelWorkflowError, match="unavailable|contract changed"):
        await restarted.build(state["workflow_id"], state["revision"])
    assert nest.builds == cup.builds == 0


async def test_historical_bearing_cup_without_version_remains_compatible():
    import json

    service, port, state = await prepared()
    record = service._store.rows[state["workflow_id"]]
    historical = json.loads(record.document)
    del historical["recipe_contract_version"]
    service._store.rows[state["workflow_id"]] = replace(record, document=json.dumps(historical))
    state = await service.build(state["workflow_id"], state["revision"])
    assert state["stage"] == "part_review" and port.builds == 1


@pytest.mark.parametrize("operation", ["evidence", "image", "review"])
async def test_changed_registration_version_blocks_old_evidence_and_review(operation):
    from src.core.use_cases.model_workflow import RegisteredModelRecipe

    store, cup, original = Store(), Candidate(), Candidate()
    registration = RegisteredModelRecipe(
        original, lambda b, s: None, ("integrity", "features"), ("fit", "use"), "nest/v1"
    )
    service = ModelWorkflowService(store, cup, recipes={"insert-support-nest": registration})
    state = await service.start("insert-support-nest", "Version-bound observations and evidence")
    state = await service.research(state["workflow_id"], state["revision"], sources())
    state = await service.basis(state["workflow_id"], state["revision"], basis())
    state = await service.build(state["workflow_id"], state["revision"])
    state = await service.open_evidence(state["workflow_id"], state["revision"], "part", "first")
    restarted = ModelWorkflowService(
        store,
        cup,
        recipes={"insert-support-nest": replace(registration, contract_version="nest/v2")},
    )
    with pytest.raises(ModelWorkflowError, match="contract version changed"):
        if operation == "evidence":
            await restarted.open_evidence(state["workflow_id"], state["revision"], "part", "second")
        elif operation == "image":
            await restarted.image(state["workflow_id"], "part", "first", "part-front")
        else:
            await restarted.review(
                state["workflow_id"], state["revision"], review(state, "part", "first", "primary")
            )


async def test_complete_recipe_specific_reviews_reach_digital_static_only():
    from src.core.use_cases.model_workflow import RegisteredModelRecipe

    cup, nest = Candidate(), Candidate()
    registration = RegisteredModelRecipe(
        nest,
        lambda b, s: None,
        ("integrity", "support", "relief"),
        ("fit", "tool", "orientation"),
        "nest/v1",
    )
    service = ModelWorkflowService(Store(), cup, recipes={"insert-support-nest": registration})
    state = await service.start(
        "insert-support-nest", "Complete three-item review positive control"
    )
    state = await service.research(state["workflow_id"], state["revision"], sources())
    state = await service.basis(state["workflow_id"], state["revision"], basis())
    state = await service.build(state["workflow_id"], state["revision"])
    for stage, criteria in registration.criteria().items():
        for role in ["primary", "independent"]:
            context = stage + "-" + role
            state = await service.open_evidence(
                state["workflow_id"], state["revision"], stage, context
            )
            findings = tuple(
                ReviewFinding(
                    c,
                    "pass",
                    "Declared observation for this software fixture.",
                    "Fixture checks transport and stage behavior only.",
                    (("part-front" if stage == "part" else "static-front"),),
                )
                for c in criteria
            )
            submission = ReviewSubmission(stage, context, role, "b" * 64, findings)
            state = await service.review(state["workflow_id"], state["revision"], submission)
    assert state["stage"] == "static_reviewed"
    assert state["qualification"] == "digital_static_candidate_only"
    assert state["physical_qualification"] == "pending"
    assert nest.builds == 1 and cup.builds == 0


async def test_source_bound_recipe_rechecks_native_identity_before_dispatch(tmp_path):
    from src.adapters.artifacts.model_source_catalog import FileModelSourceCatalog
    from src.core.domain.model_source import ModelSourceDefinition
    from src.core.use_cases.model_workflow import RegisteredModelRecipe

    root = tmp_path / "approved"
    root.mkdir()
    native = root / "source.blend"
    native.write_bytes(b"unit-fixture-only-not-qualified-Blender-data")
    catalog = FileModelSourceCatalog(tmp_path / "catalog", approved_roots=(root,))
    reference = await catalog.register(
        native,
        ModelSourceDefinition(
            "source-a",
            "Static source",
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
    cup, nest = Candidate(), Candidate()
    registration = RegisteredModelRecipe(
        nest,
        lambda b, s: None,
        ("integrity",),
        ("fit",),
        "source-nest/v1",
        source_catalog=catalog,
    )
    store = Store()
    service = ModelWorkflowService(store, cup, recipes={"source-nest": registration})
    state = await service.start("source-nest", "Source-bound workflow positive control")
    state = await service.research(state["workflow_id"], state["revision"], sources())
    with pytest.raises(ModelWorkflowError, match="source"):
        await service.basis(state["workflow_id"], state["revision"], basis())
    model_basis = replace(basis(), native_source=reference)
    with pytest.raises(ModelWorkflowError, match="pose|datum"):
        await service.basis(
            state["workflow_id"],
            state["revision"],
            replace(model_basis, native_source=replace(reference, frame=2)),
        )
    state = await service.basis(state["workflow_id"], state["revision"], model_basis)
    published = tmp_path / "catalog" / "source-a" / "source.blend"
    published.write_bytes(b"wrong revision")
    with pytest.raises(ModelWorkflowError, match="fingerprint|SHA"):
        await service.build(state["workflow_id"], state["revision"])
    assert nest.builds == cup.builds == 0
    assert (await service.get(state["workflow_id"]))["stage"] == "ready_to_build"
    published.write_bytes(native.read_bytes())
    received = []
    original_build = nest.build

    async def capture(model_basis, workflow_id):
        received.append(model_basis.native_source)
        return await original_build(model_basis, workflow_id)

    nest.build = capture
    restarted = ModelWorkflowService(store, cup, recipes={"source-nest": registration})
    state = await restarted.build(state["workflow_id"], state["revision"])
    assert state["stage"] == "part_review" and received == [reference]


async def test_recipe_without_source_capability_rejects_unused_source_reference():
    from src.core.domain.model_source import ModelSourceReference

    service = ModelWorkflowService(Store(), Candidate())
    state = await service.start("bearing-cup", "Cup cannot ignore a native source binding")
    state = await service.research(state["workflow_id"], state["revision"], sources())
    reference = ModelSourceReference(
        "source-a", "a" * 64, "b" * 64, "Static", 1, ("host",), "datum-a"
    )
    with pytest.raises(ModelWorkflowError, match="source"):
        await service.basis(
            state["workflow_id"], state["revision"], replace(basis(), native_source=reference)
        )
