"""One continuous base with through-bores and integral annular reaction pads, in mm."""

from __future__ import annotations

import math

Point = tuple[float, float, float]


def support_mesh(
    centres: tuple[tuple[float, float], ...],
    bounds: tuple[float, float, float, float],
    inner: float,
    outer: float,
    base: float,
    rise: float,
) -> dict[str, object]:
    """Build rectangular cells sharing basal edges. Only exterior edges get walls."""
    if not centres or not all(
        math.isfinite(v)
        for v in (*bounds, inner, outer, base, rise, *(v for xy in centres for v in xy))
    ):
        raise ValueError("finite footprint and pad centres required")
    if not (0 < inner < outer and base > 0 and rise > 0):
        raise ValueError("invalid pad profile")
    xmin, xmax, ymin, ymax = bounds
    ordered = sorted(centres)
    cuts = [
        xmin,
        *((a[0] + b[0]) / 2 for a, b in zip(ordered[:-1], ordered[1:], strict=True)),
        xmax,
    ]
    vertices: dict[Point, int] = {}
    faces: list[tuple[int, int, int]] = []

    def quad(a: Point, b: Point, c: Point, d: Point) -> None:
        i, j, k, last = (vertices.setdefault(p, len(vertices)) for p in (a, b, c, d))
        faces.extend(((i, j, k), (i, k, last)))

    for cell, (cx, cy) in enumerate(ordered):
        left, right = cuts[cell : cell + 2]
        if min(cx - left, right - cx, cy - ymin, ymax - cy) <= outer:
            raise ValueError("pad exceeds available support cell")
        # Identical edge samples on both sides of a cell boundary are essential.
        sides = 32
        xs = [left + (right - left) * i / sides for i in range(sides)] + [right]
        ys = [ymin + (ymax - ymin) * i / sides for i in range(sides)] + [ymax]
        border = (
            [(x, ymin) for x in xs[:-1]]
            + [(right, y) for y in ys[:-1]]
            + [(x, ymax) for x in xs[:0:-1]]
            + [(left, y) for y in ys[:0:-1]]
        )
        profiles = []
        for x, y in border:
            distance = math.hypot(x - cx, y - cy)
            ux, uy = (x - cx) / distance, (y - cy) / distance
            profiles.append(
                (
                    (x, y, 0.0),
                    (x, y, base),
                    (cx + outer * ux, cy + outer * uy, base),
                    (cx + outer * ux, cy + outer * uy, base + rise),
                    (cx + inner * ux, cy + inner * uy, base + rise),
                    (cx + inner * ux, cy + inner * uy, 0.0),
                )
            )
        for i, profile in enumerate(profiles):
            adjacent = profiles[(i + 1) % len(profiles)]
            for j in range(len(profile)):
                if j == 0 and (
                    (i // sides == 1 and cell < len(ordered) - 1) or (i // sides == 3 and cell > 0)
                ):
                    continue
                following = (j + 1) % len(profile)
                quad(profile[j], adjacent[j], adjacent[following], profile[following])
    return {"vertices": list(vertices), "faces": faces}
