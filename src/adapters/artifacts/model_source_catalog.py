"""Bounded immutable native-source snapshots; public callers name identities, never paths."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import shutil
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from src.adapters.artifacts.native_source import (
    fingerprint_source_asset,
    read_source_asset,
    source_asset_path,
    unique_native_object,
)
from src.core.domain.model_source import (
    ModelSourceDefinition,
    ModelSourceReference,
    validate_source_id,
)
from src.core.domain.model_workflow import ModelWorkflowError
from src.core.domain.native_revision import NativeSourceError, SourceArtifact
from src.infrastructure.narrowing import as_str_keyed_exact


@dataclass(frozen=True, slots=True)
class RegisteredSource:
    definition: ModelSourceDefinition
    native: SourceArtifact
    manifest_sha256: str


class FileModelSourceCatalog:
    def __init__(
        self,
        directory: Path,
        *,
        approved_roots: tuple[Path, ...],
        native_budget: int = 512 * 1024 * 1024,
    ) -> None:
        self.directory = directory.absolute()
        self._roots = tuple(root.absolute() for root in approved_roots)
        self._budget = native_budget
        if type(native_budget) is not int or native_budget <= 0:
            raise ValueError("source byte budget must be positive")

    def _folder(self, source_id: str) -> Path:
        # Reuse the same portable ID invariant even for adapter-only directory lookup.
        validate_source_id(source_id)
        folder = self.directory / source_id
        if any(p.is_symlink() for p in (folder, *folder.parents)):
            raise ModelWorkflowError("source catalog cannot contain symlinks")
        return folder

    async def register(
        self, native: Path, definition: ModelSourceDefinition
    ) -> ModelSourceReference:
        return await asyncio.to_thread(self._register, native.absolute(), definition)

    def _register(self, native: Path, definition: ModelSourceDefinition) -> ModelSourceReference:
        folder = self._folder(definition.source_id)
        if folder.exists():
            raise ModelWorkflowError("registered source already exists")
        root = next((r for r in self._roots if native.is_relative_to(r)), None)
        if root is None or native.suffix != ".blend":
            raise ModelWorkflowError("native input must be under an approved root")
        if any(p.is_symlink() for p in (root, *root.parents)):
            raise ModelWorkflowError("approved source root cannot contain symlinks")
        stage: Path | None = None
        try:
            path = source_asset_path(root, native.relative_to(root).as_posix())
            captured = fingerprint_source_asset(path, native.name, self._budget)
            payload = read_source_asset(
                root,
                SourceArtifact(
                    native.relative_to(root).as_posix(), captured.sha256, captured.size_bytes
                ),
                self._budget,
            )
            self.directory.mkdir(parents=True, exist_ok=True)
            stage = Path(tempfile.mkdtemp(prefix=".source-", dir=self.directory))
            (stage / "source.blend").write_bytes(payload)
            asset = SourceArtifact("source.blend", captured.sha256, captured.size_bytes)
            manifest = json.dumps(
                {"schema_version": 1, "definition": asdict(definition), "native": asdict(asset)},
                sort_keys=True,
                allow_nan=False,
            ).encode()
            (stage / "manifest.json").write_bytes(manifest)
            # A published directory is nonempty; rename cannot replace a concurrently published source.
            os.rename(stage, folder)
            stage = None
            return ModelSourceReference(
                definition.source_id,
                hashlib.sha256(manifest).hexdigest(),
                asset.sha256,
                definition.scene,
                definition.frame,
                tuple(pair[0] for pair in definition.role_objects),
                definition.datum,
                definition.units,
            )
        except (OSError, ValueError, NativeSourceError) as exc:
            raise ModelWorkflowError("source registration failed: " + str(exc)) from exc
        finally:
            if stage is not None:
                shutil.rmtree(stage)

    async def validate(self, reference: ModelSourceReference) -> None:
        await self.resolve(reference)

    async def resolve(self, reference: ModelSourceReference) -> RegisteredSource:
        return await asyncio.to_thread(self._resolve, reference)

    def _resolve(self, reference: ModelSourceReference) -> RegisteredSource:
        folder = self._folder(reference.source_id)
        try:
            manifest_path = source_asset_path(folder, "manifest.json")
            with manifest_path.open("rb") as handle:
                raw = handle.read(65537)
            if len(raw) > 65536 or hashlib.sha256(raw).hexdigest() != reference.manifest_sha256:
                raise ModelWorkflowError("registered source manifest fingerprint changed")
            value = as_str_keyed_exact(json.loads(raw, object_pairs_hook=unique_native_object))
            if (
                value is None
                or set(value) != {"schema_version", "definition", "native"}
                or type(value["schema_version"]) is not int
                or value["schema_version"] != 1
            ):
                raise ModelWorkflowError("invalid source manifest schema")
            definition = TypeAdapter(ModelSourceDefinition).validate_json(
                json.dumps(value["definition"]), strict=True
            )
            native = TypeAdapter(SourceArtifact).validate_json(
                json.dumps(value["native"]), strict=True
            )
            if native.path != "source.blend" or native.sha256 != reference.native_sha256:
                raise ModelWorkflowError("native source SHA does not match requested fingerprint")
            if (
                definition.source_id,
                definition.scene,
                definition.frame,
                definition.datum,
                definition.units,
            ) != (
                reference.source_id,
                reference.scene,
                reference.frame,
                reference.datum,
                reference.units,
            ):
                raise ModelWorkflowError("registered source pose or datum changed")
            if not set(reference.roles) <= {pair[0] for pair in definition.role_objects}:
                raise ModelWorkflowError("requested source role is not registered")
            read_source_asset(folder, native, self._budget)
            return RegisteredSource(definition, native, reference.manifest_sha256)
        except (OSError, ValueError, ValidationError, NativeSourceError) as exc:
            raise ModelWorkflowError(
                "registered source fingerprint is unavailable: " + str(exc)
            ) from exc

    def native_path(self, reference: ModelSourceReference) -> Path:
        """Adapter-only path; identity is rechecked in the closed native program as well."""
        return source_asset_path(self._folder(reference.source_id), "source.blend")
