"""Replay the N/mm/MPa reference-material wrist and beam experiments."""

import argparse
import gzip
import hashlib
import json
from itertools import pairwise
from pathlib import Path

import manifold3d as md
import numpy as np
import tetgen
from skfem import Basis, ElementTetP1, ElementVector, MeshTet, asm, condense, solve
from skfem.models.elasticity import lame_parameters, linear_elasticity

HERE = Path(__file__).resolve().parent
CASE = json.loads((HERE / "case.json").read_text())
LAM, MU = lame_parameters(CASE["E_reference_MPa"], CASE["poisson_reference"])


def solve_case(mesh, fixed, loaded, band, field_path=None, direction=(0.0, 0.0, -1.0)):
    basis = Basis(mesh, ElementVector(ElementTetP1()))
    stiffness = asm(linear_elasticity(LAM, MU), basis)
    corners = mesh.p[:, mesh.facets[:, loaded]]
    areas = (
        np.linalg.norm(
            np.cross((corners[:, 1] - corners[:, 0]).T, (corners[:, 2] - corners[:, 0]).T), axis=1
        )
        / 2
    )
    force = np.zeros(basis.N)
    resultant = abs(CASE["load_N"]) * np.asarray(direction)
    assert np.isclose(np.linalg.norm(direction), 1.0)
    for axis, component in enumerate(resultant):
        for nodes in mesh.facets[:, loaded]:
            np.add.at(force, basis.nodal_dofs[axis, nodes], component * areas / (3 * areas.sum()))
    assert np.allclose(force[basis.nodal_dofs].sum(axis=1), resultant)
    constrained = basis.get_dofs(facets=fixed).all()
    u = solve(*condense(stiffness, force, D=constrained))
    residual = stiffness @ u - force
    reaction = np.zeros(basis.N)
    reaction[constrained] = residual[constrained]
    imbalance = np.sum((reaction + force)[basis.nodal_dofs], axis=1)
    assert np.isfinite(u).all() and np.linalg.norm(imbalance) < CASE["force_balance_N"], (
        imbalance,
        np.isfinite(u).all(),
    )
    moment_error = np.cross(mesh.p.T, (reaction + force)[basis.nodal_dofs].T).sum(axis=0)
    assert np.linalg.norm(moment_error) < CASE["moment_balance_Nmm"]
    grad = basis.interpolate(u).grad[..., 0]
    strain = (grad + grad.swapaxes(0, 1)) / 2
    stress = 2 * MU * strain + LAM * np.eye(3)[:, :, None] * np.trace(strain, axis1=0, axis2=1)
    dev = stress - np.eye(3)[:, :, None] * np.trace(stress, axis1=0, axis2=1) / 3
    vm = np.sqrt(1.5 * (dev**2).sum(axis=(0, 1)))
    volumes = basis.dx.sum(axis=1)
    if field_path is not None:
        exterior = mesh.boundary_facets()
        owners = mesh.f2t[0, exterior]
        np.savez_compressed(
            field_path,
            points=mesh.p.T,
            faces=mesh.facets[:, exterior].T,
            boundary_element_von_mises_MPa=vm[owners],
        )
    order = np.argsort(vm[band])
    cdf = np.cumsum(volumes[band][order])
    p95 = vm[band][order][np.searchsorted(cdf, 0.95 * cdf[-1])]
    return dict(
        tets=mesh.nelements,
        nodes=int(mesh.nvertices),
        volume_mm3=float(volumes.sum()),
        supported_faces=len(fixed),
        loaded_faces=len(loaded),
        load_area_mm2=float(areas.sum()),
        load_point_displacement_mm=float(force @ u / CASE["load_N"]),
        band_volume_mm3=float(cdf[-1]),
        band_von_mises_p95_MPa=float(p95),
        force_residual_N=imbalance.tolist(),
        moment_residual_Nmm=moment_error.tolist(),
    )


def beam():
    # A slender cantilever with uniformly distributed end shear.
    mesh = MeshTet.init_tensor(
        np.linspace(0, 50, 241), np.linspace(-2, 2, 13), np.linspace(-1, 1, 11)
    )
    row = solve_case(
        mesh,
        mesh.facets_satisfying(lambda x: x[0] == 0),
        mesh.facets_satisfying(lambda x: x[0] == 50),
        np.ones(mesh.nelements, dtype=bool),
    )
    inertia = 4 * 2**3 / 12
    exact = CASE["load_N"] * 50**3 / (3 * CASE["E_reference_MPa"] * inertia)
    error = abs(row["load_point_displacement_mm"] / exact - 1)
    assert error < CASE["benchmark_tip_relative_error_max"], (row, exact, error)
    return dict(**row, beam_theory_mm=exact, relative_error=error)


def wrist(surface, yz, max_volume, field_path=None, direction=(0.0, 0.0, -1.0)):
    solid = md.Manifold(
        md.Mesh64(np.asarray(surface["vertices"]), np.asarray(surface["faces"], dtype=np.uint64))
    )
    assert solid.status() == md.Error.NoError
    clean = solid.simplify(0.001).to_mesh64()
    mesher = tetgen.TetGen(
        np.array(clean.vert_properties[:, :3]), np.array(clean.tri_verts, dtype="i4")
    )
    p, t, *_ = mesher.tetrahedralize(switches=f"p179.99/179.99q4Qa{max_volume}S50000")
    mesh = MeshTet(p.T, t.T)
    boundary = mesh.boundary_facets()
    vertices = mesh.p[:, mesh.facets[:, boundary]]

    def bore(axis):
        radii = np.linalg.norm(vertices[1:] - np.asarray(axis)[:, None, None], axis=0)
        return np.max(np.abs(radii - 2.7), axis=0) < 0.01

    supports = [boundary[bore(axis)] for axis in [(0, 0), (0, 32)]]
    radial = vertices[1:].mean(axis=1) - np.asarray(yz)[:, None]
    load = boundary[bore(yz) & (np.asarray(direction)[1:] @ radial > 0.0)]
    assert min(map(len, [load, *supports])) > 0
    y = mesh.p[1, mesh.t].mean(axis=0)
    band = (y > yz[0] * 0.45) & (y < yz[0] * 0.55)
    row = solve_case(mesh, np.concatenate(supports), load, band, field_path, direction)
    a, b, c = np.asarray(surface["vertices"])[surface["faces"]].transpose(1, 0, 2)
    native_volume = abs(np.sum(a * np.cross(b, c)) / 6)
    assert abs(row["volume_mm3"] / native_volume - 1) < 1e-6, (row, native_volume)
    row["source_volume_relative_error"] = abs(row["volume_mm3"] / native_volume - 1)
    return row


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("output", type=Path)
    cli.add_argument("--fields", type=Path, help="Directory for the finest boundary stress fields")
    cli.add_argument(
        "--world-down",
        action="store_true",
        help="Orient the M5 force and loaded half-bore with first-frame world gravity",
    )
    args = cli.parse_args()
    if args.fields:
        args.fields.mkdir(parents=True, exist_ok=True)
    source = (
        HERE.parents[3]
        / "models/ec78-r7-component-index/contact-review/EC78-r4-雙腕承靠修訂及15對剖面.blend"
    )
    assert hashlib.sha256(source.read_bytes()).hexdigest() == CASE["source_sha256"]
    inputs = HERE / "surfaces.json.gz"
    assert hashlib.sha256(inputs.read_bytes()).hexdigest() == CASE["surfaces_sha256"]
    surfaces = json.loads(gzip.decompress(inputs.read_bytes()))
    report = {
        "case_sha256": hashlib.sha256((HERE / "case.json").read_bytes()).hexdigest(),
        "surface_sha256": hashlib.sha256(inputs.read_bytes()).hexdigest(),
        "beam": beam(),
    }
    if args.world_down:
        inventory = HERE / "gravity-inventory.json"
        gravity = json.loads(inventory.read_bytes())
        assert (
            gravity["source_sha256"] == CASE["source_sha256"] and gravity["frame"] == CASE["frame"]
        )
        report["gravity_inventory_sha256"] = hashlib.sha256(inventory.read_bytes()).hexdigest()
    for name, yz in CASE["M5_axis_yz_mm"].items():
        field = args.fields / f"{name}.npz" if args.fields else None
        limits = CASE["max_tet_volume_mm3"]
        direction = (
            gravity["assemblies"][name]["local_world_down"] if args.world_down else (0.0, 0.0, -1.0)
        )
        if args.world_down:
            rotation = np.asarray(gravity["assemblies"][name]["world_to_local_rotation"])
            assert np.allclose(rotation.T @ rotation, np.eye(3), atol=1e-6)
            assert np.allclose(direction, -rotation[:, 2], atol=1e-7)
        result = [
            wrist(surfaces[name], yz, v, field if v == limits[-1] else None, direction)
            for v in limits
        ]
        print(name, result, flush=True)
        changes = {}
        for metric, threshold in [
            ("load_point_displacement_mm", "successive_displacement_relative_change_max"),
            ("band_von_mises_p95_MPa", "successive_band_stress_relative_change_max"),
        ]:
            relative = [abs(a[metric] / b[metric] - 1) for a, b in pairwise(result)]
            changes[metric] = dict(
                relative=relative, passes=all(x < CASE[threshold] for x in relative[-2:])
            )
        assert all(a["tets"] < b["tets"] for a, b in pairwise(result))
        report[name] = dict(meshes=result, changes=changes)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    failed = [
        f"{role}: {metric}"
        for role in CASE["M5_axis_yz_mm"]
        for metric, history in report[role]["changes"].items()
        if not history["passes"]
    ]
    if failed:
        raise SystemExit("Mesh convergence pending: " + ", ".join(failed))
