## Hand instances (spec → plan → execute)

Any tendon-driven hand is one registered instance in `src/core/domain/hand_instances.py`;
`docs/hand-framework/README.md` is the tree to read before touching a generator, contract or
package. Domain computes, `src/core/planning/` turns numbers into named plans, `scripts/hand_*.py`
executes plans only (a literal scan enforces it). Contracts are generated
(`scripts/verify/build_hand_contracts.py <slug>`) and committed. Publishing is: Lane B on the
renders first, then `scripts/publish_print_package.py --package <slug>` on the machine that ran
the contracts, a README mirroring `models/hand-v3/README.md` with its guard tests, and the
`regenerated_package_matches_shipped.py` differential wired into `--real`. Before trusting any
exact-count rule on a new part, run `scripts/verify/build_determinism_probe.py --instance <slug>`.

