"""Original Blender data and UI observation, separate from scene lifetime management."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping

import bpy

from src.core.domain.native_revision import NativeSceneError
from src.infrastructure.narrowing import as_mapping, as_sequence


def _value(value: object, names: Mapping[bpy.types.ID, str]) -> object:
    if isinstance(value, bpy.types.ID):
        return (value.bl_rna.identifier, names.get(value, value.name), value.as_pointer())
    convert = getattr(value, "to_dict", None) or getattr(value, "to_list", None)
    if callable(convert):
        value = convert()
    mapping = as_mapping(value)
    if mapping is not None:
        return {key: _value(item, names) for key, item in mapping.items()}
    sequence = as_sequence(value)
    if sequence is not None:
        return [_value(item, names) for item in sequence]
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    raise NativeSceneError("unsupported original custom-property value")


def _hash(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


class NativeSnapshot:
    def __init__(
        self,
        original: set[bpy.types.ID],
        names: Mapping[bpy.types.ID, str],
        window: bpy.types.Window | None,
    ) -> None:
        self._original, self._names, self._window = original, names, window

    def _drivers(self, obj: bpy.types.ID) -> object:
        animation = getattr(obj, "animation_data", None)
        if animation is None:
            return None
        return {
            "action": _value(animation.action, self._names),
            "drivers": [
                [
                    curve.data_path,
                    curve.array_index,
                    curve.mute,
                    curve.driver.type,
                    curve.driver.expression,
                    curve.driver.use_self,
                    [
                        [
                            variable.name,
                            variable.type,
                            [
                                [
                                    _value(target.id, self._names),
                                    target.data_path,
                                    target.bone_target,
                                    target.transform_type,
                                    target.transform_space,
                                    getattr(target, "rotation_mode", None),
                                ]
                                for target in variable.targets
                            ],
                        ]
                        for variable in curve.driver.variables
                    ],
                ]
                for curve in animation.drivers
            ],
        }

    def _property_ui(self, obj: bpy.types.ID) -> object:
        result: dict[str, object] = {}
        keys = obj.keys()
        for key in keys:
            try:
                result[key] = _value(obj.id_properties_ui(key).as_dict(), self._names)
            except TypeError:
                result[key] = None  # Group properties have no editable UI metadata.
        return result

    def capture(self) -> str:
        rows = []
        for obj in self._original:
            props = _value(dict(obj.items()), self._names)
            row: dict[str, object] = {
                "id": _value(obj, self._names),
                "props": props,
                "property_ui": self._property_ui(obj),
                "drivers": self._drivers(obj),
            }
            if isinstance(obj, bpy.types.Object):
                row.update(
                    basis=[tuple(v) for v in obj.matrix_basis],
                    parent_inverse=[tuple(v) for v in obj.matrix_parent_inverse],
                    parent=_value(obj.parent, self._names),
                    rotation_mode=obj.rotation_mode,
                    visibility=[obj.hide_render, obj.hide_viewport],
                    data=_value(obj.data, self._names),
                )
            if isinstance(obj, bpy.types.Scene):
                row["frame"] = [obj.frame_current, obj.frame_subframe]
            if isinstance(obj, bpy.types.Mesh):
                row["mesh"] = _hash(
                    [
                        [tuple(v.co) for v in obj.vertices],
                        [tuple(e.vertices) for e in obj.edges],
                        [(tuple(p.vertices), p.material_index) for p in obj.polygons],
                        [_value(m, self._names) for m in obj.materials],
                    ]
                )
            rows.append(row)
        rows.sort(key=lambda row: str(row["id"]))
        layers = []
        for scene in self._original:
            if not isinstance(scene, bpy.types.Scene):
                continue
            for layer in scene.view_layers:
                layers.append(
                    [
                        self._names[scene],
                        layer.name,
                        _value(layer.objects.active, self._names),
                        sorted(
                            (
                                self._names[obj],
                                obj.select_get(view_layer=layer),
                                obj.hide_get(view_layer=layer),
                            )
                            for obj in layer.objects
                        ),
                    ]
                )
        return _hash(
            {
                "ids": rows,
                "layers": sorted(layers),
                "file": bpy.data.filepath,
                "windows": [
                    [
                        w.as_pointer(),
                        _value(w.scene, self._names),
                        [
                            (
                                a.as_pointer(),
                                tuple(a.spaces.active.region_3d.view_location),
                                tuple(a.spaces.active.region_3d.view_rotation),
                                a.spaces.active.region_3d.view_distance,
                            )
                            for a in w.screen.areas
                            if a.type == "VIEW_3D"
                        ],
                    ]
                    for w in bpy.context.window_manager.windows
                ],
                "window_scene": _value(self._window.scene, self._names) if self._window else None,
            }
        )
