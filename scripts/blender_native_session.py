"""Isolate a verified native scene without replacing the operator's active file.

Internal Blender execution primitive, not a public script/path interface. The
application owns the source snapshot, output directory, recipe and Blender lease.
"""

from __future__ import annotations

import hashlib
import os
import re
import tempfile
import uuid
from collections.abc import Mapping
from contextlib import AbstractContextManager
from pathlib import Path
from types import MappingProxyType, TracebackType
from typing import Literal

import bpy

from scripts.blender_native_snapshot import NativeSnapshot
from src.core.domain.native_revision import (
    NativeSceneError,
    NativeSceneRestorationError,
    SourceArtifact,
)


def _ids() -> set[bpy.types.ID]:
    return set(bpy.data.user_map())


class NativeSceneSession:
    def __init__(self, source: Path | None, expected: SourceArtifact | None) -> None:
        self._source = None if source is None else source.resolve()
        self._expected = expected
        self._active = False
        self._closed = False
        self._restoration_verified = False
        self._original: set[bpy.types.ID] = set()
        self._names: dict[bpy.types.ID, str] = {}
        self._objects: dict[str, bpy.types.Object] = {}
        self._override: AbstractContextManager[object] | None = None
        self._pending: tuple[Path, Path] | None = None

    @property
    def restoration_verified(self) -> bool:
        """True only after the full original snapshot matched following cleanup."""
        return self._restoration_verified

    @property
    def objects(self) -> Mapping[str, bpy.types.Object]:
        if not self._active:
            raise NativeSceneError("native scene session is not active")
        return MappingProxyType(self._objects)

    @property
    def scene(self) -> bpy.types.Scene:
        if not self._active:
            raise NativeSceneError("native scene session is not active")
        return self._scene

    @classmethod
    def blank(cls) -> NativeSceneSession:
        """A new detached scene; no source selection, original rename, or window override."""
        return cls(None, None)

    def register_created_objects(self) -> None:
        if self._source is not None or not self._active or self._objects:
            raise NativeSceneError("only a fresh blank session may register new objects")
        self._objects = {obj.name: obj for obj in self._scene.objects}
        if not self._objects or any(obj in self._original for obj in self._objects.values()):
            raise NativeSceneError("new scene objects must be nonempty and isolated")
        self._boundaries()

    def _check_source(self) -> None:
        if self._source is None and self._expected is None:
            return
        if self._source is None or self._expected is None:
            raise NativeSceneError("incomplete native source identity")
        if (
            self._source.suffix.lower() != ".blend"
            or type(self._expected.size_bytes) is not int
            or self._expected.size_bytes <= 0
            or not isinstance(self._expected.sha256, str)
            or re.fullmatch(r"[0-9a-f]{64}", self._expected.sha256) is None
        ):
            raise NativeSceneError("invalid native snapshot identity")
        try:
            with self._source.open("rb") as handle:
                before = os.fstat(handle.fileno())
                if before.st_size != self._expected.size_bytes:
                    raise NativeSceneError("native snapshot size mismatch")
                digest = hashlib.file_digest(handle, "sha256").hexdigest()
                after = os.fstat(handle.fileno())
            if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
                after.st_size,
                after.st_mtime_ns,
                after.st_ctime_ns,
            ) or digest != self._expected.sha256:
                raise NativeSceneError("native snapshot fingerprint mismatch")
        except OSError as exc:
            raise NativeSceneError("native snapshot is unavailable") from exc

    def _snapshot(self) -> str:
        return NativeSnapshot(self._original, self._names, self._window).capture()

    def __enter__(self) -> NativeSceneSession:
        if self._active or self._closed:
            raise NativeSceneError("native scene sessions cannot be reused")
        self._check_source()
        if bpy.data.filepath and Path(bpy.data.filepath).resolve() == self._source:
            raise NativeSceneError("native input must be a separate verified snapshot")
        self._original = _ids()
        if any(item.library for item in self._original):
            raise NativeSceneError("original linked data cannot be safely namespaced")
        if any(obj.mode != "OBJECT" for obj in bpy.data.objects):
            raise NativeSceneError("native revision requires original objects in object mode")
        self._names = {item: item.name for item in self._original}
        self._window = bpy.context.window
        self._layer = bpy.context.view_layer
        self._window_scene = self._window.scene if self._window else None
        self._window_layer = self._window.view_layer if self._window else None
        self._layer.update()
        self._before = self._snapshot()
        try:
            if self._source is None:
                self._scene = bpy.data.scenes.new("Model workflow " + uuid.uuid4().hex)
                self._objects = {}
                self._active = True
                return self
            prefix = "__native_" + uuid.uuid4().hex[:16]
            for index, item in enumerate(self._original):
                if item.is_property_readonly("name"):
                    if not isinstance(item, bpy.types.VectorFont) or item.filepath != "<builtin>":
                        raise NativeSceneError("original ID cannot be safely namespaced")
                else:
                    item.name = f"{prefix}_{index:06d}"
            try:
                with bpy.data.libraries.load(str(self._source), link=False) as (source, target):
                    target.scenes = source.scenes
                    source_names = tuple(source.objects)
                    target.objects = list(source_names)
            except (OSError, RuntimeError, ValueError) as exc:
                raise NativeSceneError("native snapshot could not be loaded") from exc
            if len(target.scenes) != 1 or not target.objects or not all(target.objects):
                raise NativeSceneError("native input must contain one complete scene")
            if any(item.library for item in _ids() - self._original):
                raise NativeSceneError("native input contains external linked data")
            self._scene = target.scenes[0]
            self._objects = {obj.name: obj for obj in target.objects}
            if set(self._scene.objects) != set(target.objects):
                raise NativeSceneError("native scene does not contain every source object")
            if len(self._objects) != len(target.objects) or set(self._objects) != set(source_names):
                raise NativeSceneError("native object identities are ambiguous")
            self._override = bpy.context.temp_override(
                scene=self._scene,
                view_layer=self._scene.view_layers[0],
                collection=self._scene.collection,
                layer_collection=self._scene.view_layers[0].layer_collection,
            )
            self._override.__enter__()
            self._active = True
            bpy.context.view_layer.update()
            return self
        except BaseException:
            self._restore()
            raise

    def _boundaries(self) -> None:
        current = _ids()
        if not self._original <= current:
            raise NativeSceneRestorationError("original ID was removed during native revision")
        try:
            expected_objects = set(self._objects.values())
            if not expected_objects <= current or set(self._scene.objects) != expected_objects:
                raise NativeSceneError("native object identity population changed")
            if any(obj.name != name for name, obj in self._objects.items()):
                raise NativeSceneError("native object identity name changed")
        except ReferenceError as exc:
            raise NativeSceneError("native object identity was replaced or removed") from exc
        staged = current - self._original
        for used, users in bpy.data.user_map().items():
            if (used in self._original and users & staged) or (
                used in staged and users & self._original
            ):
                raise NativeSceneError("native revision has a cross-boundary dependency")
        if self._snapshot() != self._before:
            raise NativeSceneRestorationError("original data changed during native revision")

    def write_native(self, output: Path) -> None:
        if not self._active or self._pending is not None:
            raise NativeSceneError("native output requires one active, unsaved session")
        output = output.absolute()
        if output.resolve() == self._source or output.exists() or output.is_symlink():
            raise NativeSceneError("native output must be new and distinct from its source")
        if output.suffix.lower() != ".blend" or not output.parent.is_dir():
            raise NativeSceneError("native output requires an existing job directory")
        self._check_source()
        self._boundaries()
        descriptor, name = tempfile.mkstemp(
            prefix=".native-pending-", suffix=".blend", dir=output.parent
        )
        os.close(descriptor)
        temporary = Path(name)
        try:
            bpy.data.libraries.write(
                str(temporary),
                {self._scene, *self._objects.values()},
                path_remap="NONE",
                compress=True,
            )
            self._pending = temporary, output
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise

    def _restore(self) -> None:
        try:
            if self._override is not None:
                self._override.__exit__(None, None, None)
                self._override = None
            self._active = False
            if self._window is not None:
                if self._window.scene != self._window_scene:
                    self._window.scene = self._window_scene
                if self._window.view_layer != self._window_layer:
                    self._window.view_layer = self._window_layer
            current = _ids()
            missing = self._original - current
            bpy.data.batch_remove(ids=current - self._original)
            for item in self._original & _ids():
                if item.name != self._names[item]:
                    item.name = self._names[item]
            self._layer.update()
            if missing or _ids() != self._original or self._snapshot() != self._before:
                raise NativeSceneRestorationError(
                    "original scene restoration could not be verified"
                )
            self._restoration_verified = True
        except (RuntimeError, ReferenceError, ValueError, AttributeError) as exc:
            raise NativeSceneRestorationError("original scene restoration failed") from exc
        finally:
            self._closed = True

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> Literal[False]:
        try:
            self._restore()
            if kind is None and self._pending is not None:
                self._check_source()
                try:
                    os.link(*self._pending)  # Atomic no-overwrite publication after restoration.
                except OSError as exc:
                    raise NativeSceneError(
                        "native output could not be published exclusively"
                    ) from exc
        finally:
            if self._pending is not None:
                self._pending[0].unlink(missing_ok=True)
        return False
