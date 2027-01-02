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
The surface a **PR**'s change drives for verification (ui, cli, library, backend), inferred at plan time.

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
The approved scope, acceptance criteria, dependencies, and delivery decisions for a run. It lists the PRs in landing order and their dependency graph.
_Avoid_: spec, design doc

**Run**:
The execution of one plan: its dependency graph, PR checks, independent verdicts, and landing, recorded in the progress log. A run's artifacts (plan, briefs, reports, shots, decisions) live in its effort tree; the spec's parent is that tree.

**Progress log**:
The run's append-only execution record at `.scratch/<spec>/progress.md`, one line per state a resume needs. `show-me-your-work` owns its format and resume rule.
_Avoid_: changelog

**PR**:
One change with its own verification evidence. Lands under the chosen Autopilot playbook.
_Avoid_: branch, changeset

**Owner**:
The agent responsible for one PR's implementation and handoff. Independent reviewers or the swarm verify it. The owner is the sole writer of that PR's branch.

**Lane**:
One final-gate verification scenario, one per changed sub-feature plus the regression journey. There is no fixed count.
_Avoid_: gates lane, ten lanes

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

**Store**:
The repo-local artifact root for all stack activity in one repository: its `.scratch/` directory, with each effort under `.scratch/<effort>/`. The local stand-in for Cursor's injected per-agent store.

**Vendor manifest**:
The list of upstream-origin (pstack) paths in this repo and the base SHA they came from; the sync script diffs upstream@old→new per path and reports drift for human resolution.

**Operator**:
The human the run serves: lands PRs, answers escalations, holds stand-down authority.
_Avoid_: user

### Vocabulary seam

Where planning and execution meet.

- A plan divides a spec into **PRs**, one change each, with a dependency graph. **Work tickets** track the work independently of the PR list.
- A **decision ticket** has no execution counterpart; it is resolved before any plan exists.
- The **ticket frontier** lists available decisions. A **PR** starts when its dependencies have passed their checks.

### Distribution

**Harness**:
One agent runtime the pack targets: kimi-code, Claude Code, Codex, pi-coding-agent, or Cursor.

**Port**:
The per-harness equivalent of a harness-specific mechanism (a role→model table, a trail-audit reader). A mechanism is kimi-native until its ports exist.

**Harness profile**:
One file per harness (`references/harnesses/<harness>.md`) holding that harness's machinery facts and capability list. Each native plugin's adapter, or `scripts/resolve-harness` on a plain clone or Codex, selects the active profile and supplies `harness`, `profile-root`, and `profile`. The pointer is absolute in hook, extension, and resolver deliveries. Static prompt artifacts (Kimi, Cursor) cannot know the install path at authoring time, so they send `profile-root=plugin` (the installed plugin root) with a relative `profile` such as `references/harnesses/<harness>.md`; resolve the pair to one absolute path before reading, and pass that absolute path to a child. No setup step copies a profile, and there is no shared `references/harness.md`.
