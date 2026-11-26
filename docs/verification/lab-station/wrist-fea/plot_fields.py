"""Display finest-mesh exterior element stresses in the two wrist-local YZ views."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.colors import Normalize

if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("fields", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), constrained_layout=True)
    norm = Normalize(vmin=0, vmax=0.30)
    for ax, role in zip(axes, ("EC78-DST-044", "EC78-TRI-036"), strict=True):
        with np.load(args.fields / f"{role}.npz") as field:
            triangles = field["points"][field["faces"]]
            order = np.argsort(triangles[:, :, 0].mean(axis=1))
            stress = field["boundary_element_von_mises_MPa"][order]
            surface = PolyCollection(
                triangles[order, :, 1:],
                array=stress,
                cmap="magma",
                norm=norm,
                antialiased=False,
                edgecolors="none",
            )
        ax.add_collection(surface)
        ax.set(
            xlim=(-12, 57), ylim=(-10, 44), aspect="equal", title=role, xlabel="Wrist-local y (mm)"
        )
    axes[0].set_ylabel("Wrist-local z (mm)")
    fig.colorbar(surface, ax=axes, extend="max", label="von Mises stress (MPa)")
    fig.suptitle("1 N fixture load | reference material | exterior element stress")
    fig.savefig(args.output, dpi=160)
