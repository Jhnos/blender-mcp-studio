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
