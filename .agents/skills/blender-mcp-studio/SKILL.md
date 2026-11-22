---
name: blender-mcp-studio
description: Build and review native models, or develop, diagnose, deploy, or verify this repository's client-neutral Blender MCP Studio across its DDD application layer, Blender adapters, REST/MCP delivery, React WebUI, launchd services, and real-Blender gates. Use for changes involving Blender tools, scene operations, print readiness, exports, Web UI controls, MCP catalog or annotations, addon socket behavior, ports 19504/19505/9876, Tailscale `/blender`, or production service verification.
---

# Blender MCP Studio workflow

Use this skill only inside the Blender MCP Studio repository. Treat `AGENTS.md` as the
binding repository policy and this skill as the task-specific execution path.

## Orient without rescanning

1. Read `docs/tasks/00_INDEX.md`.
2. Read the linked `ACTIVE` or `AWAITING-ACCEPTANCE` task and its hand-off. `WAITING-ON-USER`
   is not in progress; with no open task, the index's resume block is the hand-off.
3. Run `git log --oneline -5` and `git status --short --branch`. Use the index to locate
   the current evidence, and honour its wait state and any explicit user pause.
4. Before debugging, search `docs/LESSONS_LEARNED.md` and project memory feedback
   for the failure class. Apply an existing prevention check first.
5. Open only the architecture or client document named by the task.

Completed implementation plans live in `docs/archive/`; never infer active work from them.

## Every model task

Start with [the shared model-building workflow](../../../docs/engineering/model-building-workflow.md).
Select purpose and task templates; use the [qualified MCP entry](../../../docs/engineering/model-workflow-mcp.md).
Research/baseline precede building; unresolved prerequisites block advancement.
Do not infer qualification from low-level tools or automated green results.
EC78 is an instance: do not inherit its dimensions, material, printer, or acceptance results.

## Preserve the architecture

- Keep domain values immutable and framework-free.
- Put orchestration and validation in application services behind narrow ports.
- Put `bpy`, addon dialect, HTTP, FastMCP, and UI framework knowledge in adapters/delivery.
- Inject the same service instance into REST and MCP through one `AppRuntime`.
- Keep the Blender socket serialized; do not create a second transport owner.
- For visual review, follow [single-runtime evidence capture](../../../docs/engineering/model-review.md#單一-blender-runtime-與共同取證). Reuse the same captures for independent judgement.
- Extend public MCP behavior through curated typed tools. Never publish arbitrary
  `execute_code`, host-name conditionals, or WebUI-only contracts.
- Keep Web command definitions pure and inject callbacks; mutation feedback belongs in the
  operation lifecycle store, not component-local toast state.

## Develop test-first

For each behavior, complete one RED→GREEN→REFACTOR loop before starting the next:

1. Name the observable contract and write one discriminating failing test.
2. Run the smallest test command and confirm it fails for the intended reason.
3. Implement the minimum change without weakening the test.
4. Re-run the focused test, then the nearest contract suite.
5. Refactor only while green.

Useful focused commands:

```bash
$HOME/miniconda3/envs/blender-mcp/bin/python -m pytest <test-path> -q --no-cov
npm --prefix web test -- --run <test-path>
npm --prefix web run lint
npm --prefix web run build
```

## Follow the change path

For a new public Blender capability, normally change these seams in order:

```text
domain value → narrow port → application service → Blender adapter
             → AppRuntime composition → REST/MCP delivery → Web consumer
```

Do not add a delivery-specific shortcut around the service. Add catalog and annotation tests
when MCP changes; add unit conversion and independent-oracle checks when geometry changes.

For a Web-only workflow, keep domain parsing/validation separate from React, route requests
through existing typed actions, and test keyboard, accessibility, stale state, and failure paths.

## Deploy through the SSOT

Production services are LaunchAgents sourced from `deploy/launchd/`. Never edit installed
plists directly and never substitute a detached dev process for production evidence.

Install with `bash deploy/launchd/install.sh all`, then verify the *loaded* state rather
than the plist text — the exact commands live in `AGENTS.md` and `docs/10-runtime-ssot.md`,
which are the SSOT for ports and addresses. This skill deliberately does not repeat them:
a copied command is a command that will drift.

The long-running Web service must load hashed production assets, not `/@vite/client`. Manual
development uses `bash scripts/run_dev.sh`.

## Verify in layers

1. Run focused tests while iterating.
2. Run `scripts/ci.sh` before every commit.
3. Run `scripts/ci.sh --real` for Blender/MCP/geometry changes; a SKIP is not acceptance.
4. For UI or deployment changes, inspect the formal `/blender` page, browser console, served
   asset URLs, and application behavior. A rendered page alone is insufficient evidence.
5. Prefer public REST/MCP for the behavior under test and use the addon socket only as an
   independent oracle in verification scripts.

For project-wide or cross-module decisions, first use [project review](../../../docs/engineering/project-review.md)
and its industry basis; a supplier detail or a local pass cannot qualify the full system.

## Generated mechanical artifacts

For generated mechanical artifacts, reuse the contract-driven workflow in
`docs/verification/generated-artifacts.md` and `scripts/verify/contracts/`. Keep specification,
Blender geometry, presentation, export and evidence assessment separate. Add a model contract
rather than copying the socket/MCP harness. Check world-space collisions and sampled motion;
never infer printability or load capacity from a render. Generated outputs belong in ignored
`tmp/`, not source control. A user-requested release may promote an explicit allowlist into
`models/<revision>/` with the package publisher, checksum manifest and independent STL test;
never unignore `tmp/` wholesale. Obtain independent visual evidence after final geometry changes.

Run whole real-verification processes sequentially: socket serialization does not isolate
selection across a generator, CI fixtures and an MCP readiness call. Measure exported STL
dimensions independently. STL coordinates are mm; importing into a metre-based Blender scene
requires scale 0.001. Keep printed hardware separate from decorative route guides and verify
its own readiness and static clearance; a `ready` mesh report does not certify retention.
For plastic fasteners, use [fastener/tool review](../../../docs/engineering/model-rubric.md#塑膠鎖點埋母與工具):
trace load/clamping/insert/tool paths in the whole machine and distinguish assembly/service states.
After positioning newly copied or hidden verification objects, update the Blender view layer
before reading `matrix_world`, exporting or building world-space BVHs. For retained hardware,
pair zero-overlap neutral checks with displaced stop-contact samples; renders are not evidence.
Keep product/readiness prefixes disjoint from presentation and diagnostic object prefixes;
the contract's expected selection count is the fail-loud guard against namespace pollution.

## Hand instances

For tendon-hand work, follow [the instance workflow](references/hand-instances.md).

## Record what you learned

Capture the reusable failure class, trigger and missing check in
`docs/LESSONS_LEARNED.md`. Attach a discriminating positive and negative control
at the lowest effective layer. Keep raw transcripts and job details with the
run evidence. Apply the placement and archive rules in `docs/KNOWLEDGE.md`.

For EC78 work, start with the active task's hand-off. Follow
`docs/verification/lab-station/15-engineering-playbook.md` for same-source
mechanical verification. Use the current ModelSpec and the artifact hashes to
bind the scene, preview and slice. Physical assembly, load and adhesion require
physical evidence.

## Close the milestone

- Update the task hand-off with verified facts, open failures, and one next step.
- Do the 5S pass in `docs/KNOWLEDGE.md` (budgets, archive by moving, no silent deletes);
  archive accepted task/campaign material.
- Update `VERSION` and `CHANGELOG.md` through the version-management tools.
- Commit without unrelated files, run the checkpoint checker, then push without force.
