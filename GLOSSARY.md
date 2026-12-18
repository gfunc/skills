# gfunc-skills

The operator's own stack: the original pstack vendored at upstream content, with the wayfinder → to-spec planning chain integrated and execution through poteto-mode's playbooks. This glossary fixes the planning vocabulary, the execution vocabulary, the code-design vocabulary, and the seam where they meet.

## Language

### Planning

**Map**:
The index of one wayfinding effort: its destination, decisions so far, uncharted fog, and scope boundary.
_Avoid_: roadmap, epic

**Effort**:
One body of work in the store, named by its slug, the kebab-case directory name under `.scratch/`. May carry a map (wayfinder), a spec (to-spec), and runs (poteto-mode executions); a spec-only or standalone-prototype effort has no map. Everything an effort produces lives in its tree, `.scratch/<effort>/`. The wayfinder effort directory, a direct prototype-led spec effort, and the poteto-mode run root are the same tree. A map is linked into it, never merged.
_Avoid_: story folder, run folder

**Decision ticket**:
A ticket whose resolution is a decision; wayfinder's unit of planning, closed by an answer, not by code.
_Avoid_: task

**Work ticket**:
A ticket whose resolution is a finished slice of the build; an optional intermediate artifact between spec and plan, written on request.
_Avoid_: task, story

**Ticket frontier**:
The open, unblocked, unclaimed tickets of a map — the decisions takeable right now. Never shortened to "frontier" (see Seam).

**Surface**:
A unit's execution surface (ui, cli, library, backend), inferred at plan-authoring time; it keys the lane profile the plan's PR section carries.

### Code design

**Module**:
A unit of code with an interface and an implementation, where the interface is everything a caller must know to use it.
_Avoid_: component, service

**Interface**:
The surface a module exposes to its callers: the types, functions and invariants they must know. It is also the test surface.
_Avoid_: API, signature

**Seam**:
A place where behavior can be changed without editing the code that calls it. One adapter is a hypothetical seam; two make it real.
_Avoid_: boundary, layer

**Depth**:
The leverage of a module: how much behavior hides behind how small an interface. A deep module hides more behind less.
_Avoid_: size, complexity

### Prototyping

**Prototype**:
Throwaway code that answers one design question; the question decides its shape, the validated decision folds back into the owning spec or the real code, and the artifact archives out of main. Direct `/prototype` is spec-led by default: it works the question frontier, and the observed answers become the effort's spec.
_Avoid_: mockup, spike, demo

**Variant**:
One of several competing design directions for the same question.
_Avoid_: revision

**Revision**:
A version of a design presented for review. A new revision can combine choices from earlier revisions.
_Avoid_: variant

**Design approval**:
The operator's acceptance of a design choice for a stated scope, such as one feature or an entire product.
_Avoid_: feedback, comment

**Scenario branch**:
One branch file under the prototype skill holding the process for one scenario family — LOGIC, VARIANTS, DESIGN-DOC, REDLINE — selected by the routing table.
_Avoid_: sub-skill, playbook

**Routing table**:
The two-axis discriminator at the router's top: input (design doc, existing page, bare question) × question (logic/behavior, appearance, interaction, polish). An ambiguous cell falls to a default branch with the assumption stated at the top of the artifact.
_Avoid_: decision tree

**Completion gate**:
The four-condition hard gate closing every scenario branch: runnable with one command, verification executed with evidence, capture done into the owning spec or the real code, and an interface a person can operate. Missing any means the prototype is not finished.
_Avoid_: definition of done

### UI review

**UI observation**:
A fact about the current interface or its implementation. A difference between two screens is an observation until the reviewer establishes which rule applies.
_Avoid_: violation

**Verified finding**:
A defect supported by an applicable rule or a direct contradiction, evidence of its effect on a user journey, and a specific correction.
_Avoid_: suggestion, preference

**Design question**:
A choice the operator needs to settle through discussion or a prototype. In a review, the evidence can establish a problem while leaving several valid remedies.
_Avoid_: required fix

**Improvement opportunity**:
An optional change whose expected benefit depends on a preference or further user research.
_Avoid_: verified finding

**Required fix**:
A correction to a verified violation of a mandatory requirement. Whether it blocks a particular delivery depends on how the change affects the user journey.
_Avoid_: optional improvement

**Batch**:
The ordered list of comments a reviewer sends for one revision with one explicit send action. One batch wakes the agent once and gets one answer.
_Avoid_: comment stream, feedback

**Review record**:
The durable record of one review: its identity, source revision, batches, acknowledgment, reply or child revision, and approvals with their scope. The review service owns it; a retry returns the same record.
_Avoid_: thread, session

**Correction round**:
One pass fixing observable prototype defects before the operator reviews the result. At most three by default, and it stops when applicable checks pass.
_Avoid_: polish pass

### Design modeling

**Design guide**:
The reusable design rules for one product, in the product's `DESIGN.md`. Design modeling owns the guide and its validation; the file is version-controlled with the product it governs.
_Avoid_: style guide, token file

**Design map**:
A root record that coordinates several design guides and names which guides govern which products. It exists only when guides need coordination.
_Avoid_: style system, design index

**Design snapshot**:
A disposable, read-only view of the rules several reviewers share. Each value names its source and edit owner, and the snapshot carries the revision it represents.
_Avoid_: export, mirror

### Execution

**Plan**:
The approved scope, acceptance criteria, dependencies, and delivery decisions for a run. It groups units into PRs separately from the order in which the units can start.
_Avoid_: spec, design doc

**Unit**:
The smallest execution work item: one file lane, its own worktree and its own scoped tests, merged only when those tests pass.
_Avoid_: box, task

**Run**:
The execution of one plan: its ready sets, unit gates, final verify, review and landing, recorded in the progress log and the run ledger. A run's artifacts (plan, briefs, reports, shots, decisions) live in its effort tree; the spec's parent is that tree.

**Progress log**:
The run's append-only execution record at `.scratch/<spec>/progress.md`, one line per state a resume needs. `show-me-your-work` owns its format and resume rule.
_Avoid_: ledger, changelog

**PR**:
A group of units in one repository that the operator reviews and lands together or authorizes an owner to land.
_Avoid_: branch, changeset

**Owner**:
The agent responsible for one PR's implementation, verification, and handoff. The owner is the sole writer of that PR's branch.

**Lane**:
One final-gate verification scenario, one per changed sub-feature plus the regression journey. There is no fixed count.
_Avoid_: gates lane, ten lanes

**File lane**:
A disjoint file glob assigned to a unit for parallel execution. Always qualified; bare "lane" is a verification scenario.
_Avoid_: lane

**Drive**:
The act of exercising the running app through its surface driver along one journey, capturing evidence. A final-gate lane is driven; it is not itself a drive.
_Avoid_: lane

**Feature map**:
The verify skill's `features/` directory: the maintained source of user journeys for live verification.
_Avoid_: test suite, wayfinder map

**Feature entry**:
One feature file in a feature map, holding the sub-features, user entry points, driving recipe, and gotchas for one feature.
_Avoid_: map entry, test file

**Journey**:
One user path within a feature entry; a final-gate lane drives one journey under one condition.
_Avoid_: flow, scenario

**Swarm**:
The fan-out of lanes at a PR head whose reports aggregate into a verdict.

**Verdict**:
The swarm's judgment on one patch: clean only when every lane passes, voided by a new head unless the patch itself is unchanged.
_Avoid_: CI green, approval

**Ledger**:
The run's verification record in `run.md`: one row per gate and unit merge, with its evidence.
_Avoid_: progress log

**Standing orders**:
The numbered constraint register — model policy, verification bar, forbidden paths, escalation — pasted verbatim into every plan, spawn, and resume.

**Store**:
The repo-local artifact root for all stack activity in one repository: its `.scratch/` directory, with each effort under `.scratch/<effort>/`. The local stand-in for Cursor's injected per-agent store.

**Vendor manifest**:
The list of upstream-origin (pstack) paths in this repo and the base SHA they came from; the sync script diffs upstream@old→new per path and reports drift for human resolution.

**Operator**:
The human the run serves: lands PRs, answers escalations, holds stand-down authority.
_Avoid_: user

### Vocabulary seam

Where planning and execution meet.

- A plan divides a spec into **units** and groups those units into **PRs** by repository. **Work tickets** track the work independently of PR grouping.
- A **decision ticket** has no execution counterpart; it is resolved before any plan exists.
- The **ticket frontier** lists available decisions. The execution ready set contains units whose prerequisites have passed their checks.
- **Standing orders** and **operator** name the same concept on both sides; the stack keeps its own standing-orders register and pastes it into every plan it emits.
### Distribution

**Harness**:
One agent runtime the pack targets: kimi-code, Claude Code, Codex, pi-coding-agent, or Cursor.

**Port**:
The per-harness equivalent of a harness-specific mechanism (a role→model table, a trail-audit reader). A mechanism is kimi-native until its ports exist.

**Harness profile**:
One file per harness (`references/harnesses/<harness>.md`) holding that harness's machinery facts and capability list. Each native plugin's adapter, or `scripts/resolve-harness` on a plain clone or Codex, selects the active profile and supplies `harness`, `profile-root`, and `profile`. The pointer is absolute in hook, extension, and resolver deliveries. Static prompt artifacts (Kimi, Cursor) cannot know the install path at authoring time, so they send `profile-root=plugin` (the installed plugin root) with a relative `profile` such as `references/harnesses/<harness>.md`; resolve the pair to one absolute path before reading, and pass that absolute path to a child. No setup step copies a profile, and there is no shared `references/harness.md`.
