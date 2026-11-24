"""Persisted, optimistic evidence gates; numerical checks never author LLM verdicts."""

from __future__ import annotations

import json
import math
import re
import uuid
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from types import MappingProxyType
from typing import Any
from urllib.parse import urlsplit

from src.core.domain.model_workflow import (
    DesignFact,
    ModelArtifact,
    ModelBasis,
    ModelWorkflowError,
    ResearchSource,
    ReviewSubmission,
    WorkflowRecord,
)
from src.core.ports.model_workflow_port import ModelCandidatePort, ModelWorkflowStorePort
from src.infrastructure.narrowing import as_sequence

REQUIRED_FACTS = (
    "bearing_outer_diameter_mm",
    "bearing_bore_mm",
    "bearing_width_mm",
    "diametral_clearance_mm",
    "wall_mm",
    "floor_mm",
)
CRITERIA = {"part": ("integrity", "features"), "static": ("fit", "use")}


def _text(value: str, label: str, minimum: int = 1, maximum: int = 4000) -> None:
    if not isinstance(value, str) or not minimum <= len(value.strip()) <= maximum:
        raise ModelWorkflowError(f"{label} is missing or outside its length budget")


def checked_basis(basis: ModelBasis, sources: list[dict[str, Any]]) -> dict[str, float]:
    if len(basis.facts) != len(REQUIRED_FACTS) or {f.name for f in basis.facts} != set(
        REQUIRED_FACTS
    ):
        missing = set(REQUIRED_FACTS) - {f.name for f in basis.facts}
        raise ModelWorkflowError(
            "required baseline facts missing or duplicated: " + ",".join(sorted(missing))
        )
    source_map = {s["source_id"]: s for s in sources}
    values = {}
    for fact in basis.facts:
        if type(fact.value_mm) not in (int, float) or not math.isfinite(fact.value_mm):
            raise ModelWorkflowError("baseline dimensions must be finite numbers")
        if fact.source_id not in source_map:
            raise ModelWorkflowError("baseline source is unknown")
        reference = fact.name.startswith("bearing_")
        if fact.classification != ("reference" if reference else "design"):
            raise ModelWorkflowError(
                "reference dimensions and design choices must be distinguished"
            )
        if reference and source_map[fact.source_id]["kind"] != "manufacturer":
            raise ModelWorkflowError("bearing reference must cite its manufacturer")
        _text(fact.rationale, "dimension rationale", 16)
        values[fact.name] = float(fact.value_mm)
    outer, bore, width, clearance, wall, floor = (values[n] for n in REQUIRED_FACTS)
    if not (
        4 <= bore < outer <= 100
        and 1 <= width <= 40
        and 0.05 <= clearance <= 2
        and 1 <= wall <= 12
        and 1 <= floor <= 12
        and bore + 1 < outer + clearance
    ):
        raise ModelWorkflowError("baseline exceeds this registered static recipe envelope")
    _text(basis.intended_use, "intended use", 16)
    _text(basis.material_status, "material qualification status", 16)
    if not 1 <= len(basis.unknowns) <= 24:
        raise ModelWorkflowError("physical unknowns must remain explicit")
    for unknown in basis.unknowns:
        _text(unknown, "unknown", 8)
    return values


@dataclass(frozen=True, slots=True)
class RegisteredModelRecipe:
    """Explicit application binding; neither paths nor executable code are client input."""

    candidate: ModelCandidatePort
    validate_basis: Callable[[ModelBasis, list[dict[str, Any]]], object]
    part_criteria: tuple[str, ...]
    static_criteria: tuple[str, ...]
    contract_version: str

    def __post_init__(self) -> None:
        if (
            type(self.contract_version) is not str
            or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}", self.contract_version) is None
        ):
            raise ModelWorkflowError("recipe contract version must be an explicit bounded token")
        for criteria in (self.part_criteria, self.static_criteria):
            if (
                not isinstance(criteria, tuple)  # narrow-ok: checks every element below
                or not 1 <= len(criteria) <= 16
                or any(
                    type(item) is not str or not item.strip() or len(item) > 80 for item in criteria
                )
                or len(set(criteria)) != len(criteria)
            ):
                raise ModelWorkflowError("recipe criteria must be nonempty and unique")

    def criteria(self) -> dict[str, list[str]]:
        return {"part": list(self.part_criteria), "static": list(self.static_criteria)}


class ModelWorkflowService:
    def __init__(
        self,
        store: ModelWorkflowStorePort,
        candidate: ModelCandidatePort,
        *,
        recipes: Mapping[str, RegisteredModelRecipe] | None = None,
    ) -> None:
        self._store = store
        bindings = {
            "bearing-cup": RegisteredModelRecipe(
                candidate, checked_basis, CRITERIA["part"], CRITERIA["static"], "bearing-cup/v1"
            )
        }
        for name, registration in (recipes or {}).items():
            if re.fullmatch(r"[a-z][a-z0-9-]{0,63}", name) is None:
                raise ModelWorkflowError("invalid registered recipe name")
            if name in bindings:
                raise ModelWorkflowError("duplicate registered recipe")
            bindings[name] = registration
        self._recipes = MappingProxyType(bindings)

    def _recipe(self, document: dict[str, Any]) -> RegisteredModelRecipe:
        registration = self._recipes.get(document["recipe"])
        if registration is None:
            raise ModelWorkflowError("registered recipe adapter is unavailable")
        version = document.get("recipe_contract_version")
        # Before versioned registrations existed, bearing-cup/v1 was the only public recipe.
        if version is None and document["recipe"] == "bearing-cup":
            version = "bearing-cup/v1"
        if version != registration.contract_version:
            raise ModelWorkflowError("registered recipe contract version changed")
        if document["criteria"] != registration.criteria():
            raise ModelWorkflowError("registered recipe review contract changed")
        return registration

    async def _load(self, ident: str, revision: int | None = None) -> dict[str, Any]:
        if re.fullmatch(r"[0-9a-f]{32}", ident) is None:
            raise ModelWorkflowError("invalid workflow id")
        record = await self._store.get(ident)
        if record is None:
            raise ModelWorkflowError("unknown workflow")
        d: dict[str, Any] = json.loads(record.document)
        if revision is not None and (type(revision) is not int or revision != record.revision):
            raise ModelWorkflowError("stale workflow revision; read current state")
        return d

    async def _save(self, d: dict[str, Any]) -> dict[str, Any]:
        old = int(d["revision"])
        d["revision"] = old + 1
        await self._store.save(
            WorkflowRecord(d["workflow_id"], old + 1, json.dumps(d, allow_nan=False)), old
        )
        return d

    async def start(self, recipe: str, brief: str) -> dict[str, Any]:
        if recipe not in self._recipes:
            raise ModelWorkflowError("unsupported registered recipe; no generic code entry")
        _text(brief, "model brief", 8)
        ident = uuid.uuid4().hex
        d = {
            "workflow_id": ident,
            "revision": 0,
            "recipe": recipe,
            "recipe_contract_version": self._recipes[recipe].contract_version,
            "brief": brief,
            "stage": "research_required",
            "qualification": "digital_static_candidate_only",
            "physical_qualification": "pending",
            "sources": [],
            "basis": None,
            "artifact": None,
            "observations": [],
            "reviews": [],
            "criteria": self._recipes[recipe].criteria(),
            "next_action": "Read skills, repo, manufacturer, industry and reuse sources; record consulted evidence.",
        }
        await self._store.create(WorkflowRecord(ident, 0, json.dumps(d)))
        return d

    async def get(self, ident: str) -> dict[str, Any]:
        return await self._load(ident)

    async def research(
        self, ident: str, revision: int, sources: tuple[ResearchSource, ...]
    ) -> dict[str, Any]:
        d = await self._load(ident, revision)
        if d["stage"] != "research_required":
            raise ModelWorkflowError("research stage already sealed")
        if not 4 <= len(sources) <= 20 or {s.kind for s in sources} != {
            "manufacturer",
            "industry",
            "reuse",
            "repo",
        }:
            raise ModelWorkflowError("research must cover manufacturer, industry, reuse and repo")
        if len({s.source_id for s in sources}) != len(sources):
            raise ModelWorkflowError("duplicate source id")
        for s in sources:
            _text(s.source_id, "source id", 1, 64)
            _text(s.observation, "consulted observations", 24)
            _text(s.consulted_at, "consulted date", 10, 40)
            u = urlsplit(s.uri)
            if (
                len(s.uri) > 1500
                or u.username
                or u.password
                or u.scheme not in ("https", "repo")
                or not u.netloc
            ):
                raise ModelWorkflowError(
                    "source needs a bounded https or repo URI, not a host path"
                )
        d["sources"] = [asdict(s) for s in sources]
        d["stage"] = "basis_required"
        d["next_action"] = (
            "Establish source-linked baseline dimensions, design choices, intended use and unresolved physical qualification."
        )
        return await self._save(d)

    async def basis(self, ident: str, revision: int, basis: ModelBasis) -> dict[str, Any]:
        d = await self._load(ident, revision)
        if d["stage"] != "basis_required":
            raise ModelWorkflowError("research must precede baseline")
        self._recipe(d).validate_basis(basis, d["sources"])
        d["basis"] = asdict(basis)
        d["stage"] = "ready_to_build"
        d["next_action"] = "Build one isolated native static candidate; no motion or slicing."
        return await self._save(d)

    @staticmethod
    def _artifact(d: dict[str, Any]) -> ModelArtifact:
        if not d["artifact"]:
            raise ModelWorkflowError("candidate evidence unavailable")
        return ModelArtifact(**d["artifact"])

    async def build(self, ident: str, revision: int) -> dict[str, Any]:
        d = await self._load(ident, revision)
        if d["stage"] != "ready_to_build":
            raise ModelWorkflowError("research and baseline must pass before building")
        b = d["basis"]
        basis = ModelBasis(
            tuple(DesignFact(**f) for f in b["facts"]),
            tuple(b["unknowns"]),
            b["intended_use"],
            b["material_status"],
        )
        self._recipe(d).validate_basis(basis, d["sources"])
        d["stage"] = "building"
        d = await self._save(d)
        # Persist BEFORE dispatch. Interruption never silently retries or manufactures an accepted result.
        artifact = await self._recipe(d).candidate.build(basis, ident)
        d["artifact"] = asdict(artifact)
        d["native_uri"] = f"run://{artifact.run_id}/native-execution/candidate.blend"
        d["stage"] = "part_review"
        d["next_action"] = (
            "Primary and independent LLM contexts must inspect native part evidence; geometry green is not acceptance."
        )
        return await self._save(d)

    async def open_evidence(
        self, ident: str, revision: int, stage: str, context_id: str
    ) -> dict[str, Any]:
        d = await self._load(ident, revision)
        _text(context_id, "review context", 1, 100)
        current = (
            "part"
            if d["stage"] == "part_review"
            else "static"
            if d["stage"] in ("static_review", "static_reviewed")
            else None
        )
        if stage != current:
            raise ModelWorkflowError("part review must pass before static evidence is available")
        proof = await self._recipe(d).candidate.evidence(self._artifact(d))
        views = as_sequence(proof[stage + "_views"])
        if not views:
            raise ModelWorkflowError("empty native evidence")
        if any(type(v) is not str for v in views):
            raise ModelWorkflowError("invalid evidence view name")
        views = [str(v) for v in views]
        for view in views:
            await self._recipe(d).candidate.image(self._artifact(d), str(view))
        d["observations"].append(
            {
                "stage": stage,
                "context_id": context_id,
                "views": views,
                "candidate_sha256": d["artifact"]["candidate_sha256"],
            }
        )
        d = await self._save(d)
        return {**d, "evidence": proof, "available_views": views}

    async def image(self, ident: str, stage: str, context_id: str, name: str) -> bytes:
        d = await self._load(ident)
        if not any(
            o["stage"] == stage and o["context_id"] == context_id and name in o["views"]
            for o in d["observations"]
        ):
            raise ModelWorkflowError("image is outside this context evidence receipt")
        return await self._recipe(d).candidate.image(self._artifact(d), name)

    async def review(self, ident: str, revision: int, review: ReviewSubmission) -> dict[str, Any]:
        d = await self._load(ident, revision)
        if review.role not in ("primary", "independent") or review.stage not in CRITERIA:
            raise ModelWorkflowError("invalid review role or stage")
        if d["stage"] != review.stage + "_review":
            raise ModelWorkflowError("review stage precondition not satisfied")
        artifact = self._artifact(d)
        await self._recipe(d).candidate.evidence(artifact)
        if review.candidate_sha256 != artifact.candidate_sha256:
            raise ModelWorkflowError("wrong candidate fingerprint")
        observations = [
            o
            for o in d["observations"]
            if o["stage"] == review.stage and o["context_id"] == review.context_id
        ]
        if not observations:
            raise ModelWorkflowError("context must obtain native evidence first")
        others = [r for r in d["reviews"] if r["stage"] == review.stage]
        if any(r["context_id"] == review.context_id or r["role"] == review.role for r in others):
            raise ModelWorkflowError(
                "each review role requires a separate fresh context; failed review needs a new candidate"
            )
        if {f.criterion for f in review.findings} != set(
            self._recipe(d).criteria()[review.stage]
        ) or len(review.findings) != len(self._recipe(d).criteria()[review.stage]):
            raise ModelWorkflowError("all stage criteria must be reviewed exactly once")
        allowed = {v for o in observations for v in o["views"]}
        for f in review.findings:
            if f.verdict not in ("pass", "fail", "pending"):
                raise ModelWorkflowError("invalid review verdict")
            _text(f.observation, "LLM observation", 16)
            _text(f.alternative_and_check, "alternative and discriminating check", 16)
            if not f.views or not set(f.views) <= allowed:
                raise ModelWorkflowError("review cites unseen or wrong-stage views")
            for name in f.views:
                await self._recipe(d).candidate.image(artifact, name)
        d["reviews"].append(asdict(review))
        same = [r for r in d["reviews"] if r["stage"] == review.stage]
        if {r["role"] for r in same} == {"primary", "independent"} and all(
            f["verdict"] == "pass" for r in same for f in r["findings"]
        ):
            d["stage"] = "static_review" if review.stage == "part" else "static_reviewed"
        d["next_action"] = (
            "Review next applicable static stage; physical qualification remains pending."
            if d["stage"] != "part_review"
            else "Resolve pending/failed part concerns in a new candidate; no stage skipping."
        )
        return await self._save(d)
