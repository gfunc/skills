# gfunc-skills

gfunc's agent skill pack combines the original [pstack](https://github.com/cursor/plugins/tree/main/pstack), vendored with manifest-tracked local adaptations, with planning and writing skills from [Matt Pocock](https://github.com/mattpocock/skills). It supports Kimi Code, Claude Code, Codex, Pi, and Cursor through host-specific profiles.

[Latest release](https://github.com/gfunc/skills/releases/latest) · [Setup guide](docs/guide/01-setup.md) · [Full guide](docs/guide/README.md)

## Quick start

If the pack is already loaded, run `/setup-workspace` in the repository you want to work on. It discovers existing configuration and completes only the phases and effects you approve. Kimi uses qualified plugin names, such as `/gfunc-skills:setup-workspace`. Use your host's displayed skill spelling.

For a pinned source checkout without installation:

```bash
git clone --branch v0.3.0 --depth 1 https://github.com/gfunc/skills.git gfunc-skills
cd gfunc-skills
scripts/resolve-harness --harness kimi
```

Checking out a release tag leaves Git in detached HEAD state. That is expected for a pinned copy.

Replace `kimi` with `claude`, `codex`, `pi`, or `cursor` when appropriate. Give the agent the returned profile pointer and your target repository's path. If clone skills are not loaded, ask it to read and follow `<pack-root>/skills/setup-workspace/SKILL.md`. This selects the active host; it does not install the pack.

For a GitHub-tracked Kimi plugin, use the native installation flow:

```text
/plugins install https://github.com/gfunc/skills
/reload
```

Use `/plugins` to inspect available updates. The repository URL follows the latest release, while a release-tag URL stays pinned. The [setup guide](skills/setup-workspace/SKILL.md) explains detection and update behavior and the separate scripted installer. Workspace setup, installation, and model preferences are separate operations.

## Choose a workflow

Three front doors.

- [`/prototype`](skills/prototype/SKILL.md) turns design questions into a spec through throwaway artifacts. Direct invocation is spec-led by default. It researches facts, asks only for missing product decisions, and captures each observed answer in the effort's `spec.md`. Ask for "artifact only, no spec" to keep the previous lightweight behavior. A small prototype creates no map and reuses an existing one. Iterative design work offers live browser review: batched comments on one revision, one combined child compared with its parent, and explicit feature or product approvals (`skills/prototype/references/live-review.md`). [`/poteto-mode`](skills/poteto-mode/SKILL.md) is a later, explicit human invocation; direct `/prototype` does not invoke it.
- [`/poteto-mode`](skills/poteto-mode/SKILL.md) takes a goal and a check, selects a playbook, and runs it. This is the original pstack path, restored to upstream content.
- [`/wayfinder`](skills/wayfinder/SKILL.md) discusses a loose idea with you and maps the decisions, resolved one per session. It also runs a read-only audit of an existing product journey (`skills/wayfinder/references/product-audit.md`). It also works standalone.

Auxiliary doors: [`/writing-for-agents`](skills/writing-for-agents/SKILL.md) guides skills, `AGENTS.md`, `CLAUDE.md`, and context pointers; [`/poteto-help`](skills/poteto-help/SKILL.md) helps you pick a skill or recover a run; [`/handoff`](skills/handoff/SKILL.md) compacts a conversation into a handoff document for a fresh agent.

The planning chain starts with `/wayfinder` discussion, then `/to-spec` synthesizes the agreed spec for your confirmation. `/prototype` reaches the same spec-shaped output from the design side: the question frontier drives throwaway artifacts, and the observed answers become the spec. An accepted design rule at product scope returns to the owning guide through [`design-modeling`](skills/design-modeling/SKILL.md), which also resolves which guide governs a value and validates every guide update. Execution runs through `/poteto-mode`'s playbooks, which carry their own unit graphs, lane timeouts, forge verbs, and review policy. Each harness profile's `Role mapping` section resolves the roles and names the continuation mechanism. Other effects still need their workflow's scoped approvals. Work tickets are an optional artifact, written on request.

### Migrating from 0.2.x

0.3.0 moved the modified `/poteto-mode` behavior, the execution-role orchestration, the plan emitter, and the checked plan format to `/start-dev`. 0.10.0 removed `/start-dev` and its `dev-owner` agent: execution now runs through `/poteto-mode`'s playbooks, and `poteto-agent` is the delegate they spawn. The plan emitter and start-dev's own plan checker went with it, and 0.10.1 follows upstream's removal of the pstack checker.

Contributors should read [`AGENTS.md`](AGENTS.md) for repository-specific writing, upstream, scratch, verification, and release guidance.

## Layout

One flat `skills/` root — every skill a peer:

- pstack's skills (poteto-mode, swarm, show-me-your-work, the principle-*, and the rest), vendored from the official Cursor checkout; harness adapters, the `.scratch` store convention, and the declared local hunks differ, per `vendor-manifest.txt`.
- `skills/wayfinder`, `skills/to-spec` — the planning chain, ported from the mattpocock pack. Wayfinder also runs the read-only existing-product audit; to-spec reuses a matching effort's accepted design decisions instead of repeating the interview.
- `skills/design-modeling` — the product's reusable design rules: governing-guide resolution, ownership and disputed values, and guide validation with PASS, PARTIAL, and FAIL outcomes over the bundled Google format.
- `skills/grilling`, `skills/domain-modeling`, `skills/research` — the discussion skills the chain invokes, absorbed from the mattpocock pack.
- `skills/prototype` — absorbed from the mattpocock pack, then reworked gfunc-side into the scenario router: four branches (LOGIC, VARIANTS, DESIGN-DOC, REDLINE) behind a routing table, one completion gate, an executable redline decision, and the shipped live-review service (`skills/prototype/scripts/review_server.py`, loopback-only, with the review page under `skills/prototype/review/`).
- `skills/improve-codebase-architecture`, `skills/grill-with-docs` — the architecture-scan and docs-writing skills, adapted from the mattpocock pack; the first ships an offline HTML report template.
- [`skills/writing-for-agents`](skills/writing-for-agents/SKILL.md) is Matt Pocock's reference for agent-facing writing, with host-neutral skill mechanics. Root [`AGENTS.md`](AGENTS.md) uses its task-specific context pointers.
- [`skills/playwright-expert`](skills/playwright-expert/SKILL.md) — Playwright E2E test authoring, fixtures, CI, and flake debugging, vendored from Jeffallan (MIT); [`skills/playwright-cli`](skills/playwright-cli/SKILL.md) remains the CLI browser driver.
- [`skills/extract-taste`](skills/extract-taste/SKILL.md) turns visual references into editable design canvases, placed in the effort tree when the work belongs to an effort. The skill comes from [ibelick/skills](https://github.com/ibelick/skills) under the MIT License; its runtime files and license are byte-identical to the pinned upstream revision, and its provenance records the local integration points.
- `references/trackers/` — the tracker-doc indirection: `local-markdown.md` (default), `github.md`, `gitlab.md`.
- `vendor-manifest.txt` + `scripts/sync-upstream` — the drift discipline for the vendored paths: the manifest lists every pstack-origin path and its base SHA; the script diffs upstream@base→HEAD per path and reports what needs a three-way merge.
- `GLOSSARY.md` — the dual vocabulary: planning terms, execution terms, and the seam between them.
- `references/harnesses/` holds one profile per supported harness. The host's adapter or `scripts/resolve-harness` names the active profile without copying it to a separate selection file.
- `references/adapters/` — the thin per-host adapters and the clone/Codex selection contract.
- [`docs/harness/wire-audit.md`](docs/harness/wire-audit.md) — usage for `scripts/wire-audit`, which reads one Kimi wire trail and reports parent polling, parent authoring, and background children or cron adds under a goal.
- [`docs/harness/nesting.md`](docs/harness/nesting.md) — per-harness agent nesting: native spawn, the child-type allowlist, Pi's child-process delegation, the zero-cost allowlist probe, and the dated test results behind each profile's nested-spawn bullet.

`/to-tickets` and `/implement-spec` are retired doors: decomposition and plan authoring live in `/poteto-mode`'s multi-phase-plan playbook.

## Harnesses

Use the [adapter contract](references/adapters/README.md) for supported hosts, native delivery, and clone selection. Each host's profile under `references/harnesses/` owns its version floor, runtime mechanics, and capability limits.

A native adapter or an explicit clone selection supplies the active profile. Skills read that profile before harness-dependent work and pass its absolute path to children. Missing or ambiguous identity stops the affected action. Selection is per session and writes no configuration.

## Set up a workspace

Start repository onboarding with [`/setup-workspace`](skills/setup-workspace/SKILL.md). This local gfunc skill works with a loaded native plugin or a plain clone. It discovers existing configuration, previews scoped changes, and completes the phases you approve. The [setup guide](docs/guide/01-setup.md) covers invocation and permissions.

- Repository wiring preserves custom tracker and agent guidance. `docs/issue-tracker.md` is the canonical tracker document when configuration is needed. Without explicit configuration, local Markdown under `.scratch/` remains the default, even with a Git remote. Setup does not create empty domain documents or write to remote trackers.
- Model preferences belong to `~/.agents/pstack-models.md`. Existing preferences stay unchanged unless you select reconfiguration. The workspace flow owns the model phase: it completes missing model setup itself, previewing and writing the approved role lines, plus the native alias pool a harness needs for per-spawn models (on Kimi, the `[secondary_model.models]` table in `~/.kimi-code/config.toml`, as a separate approved write). It runs the role defaults, budgets, and availability checks. Preferences do not provision native models.
- Installation or update requires a separate explicit request and approval. Reuse an installed plugin or use a clone without installing. The [installer](scripts/install) owns native delivery. A Kimi replacement install refuses a source that resolves to its managed destination before deletion or copying. Use a separate source checkout for an update.
- Verification work is optional. Setup offers generation once when a project-local verification skill is absent, even if a harness exists. It offers maintenance for a usable stale skill. Only accepted work runs the owner's required real journeys and retains evidence. Discovered tests or a harness are not verified execution.

Each run reports workspace, user and harness, and verification results separately in `.scratch/setup-workspace/<run-id>/report.md`, when ignored reporting is available. Declined or blocked optional work stays visible and does not stop unrelated onboarding. Correct reruns leave maintained files unchanged.

Use `/setup-pstack` directly for model preferences only. It neither installs the plugin nor offers verification work. Harness selection follows the [adapter contract](references/adapters/README.md), not another setup configuration file.

## Store convention

`.scratch/` in a consuming repo is the artifact root for all stack activity there: planning artifacts (spec, optional work tickets), execution state (plan, decision trail, agent registry, logs, lane worktrees), and scratch outputs (arena and eval candidates, throwaway prototypes, screenshots, resume notes) live side by side under `.scratch/<feature-slug>/`. Keep `.scratch/` gitignored. This is the local stand-in for Cursor's injected per-agent store.

## Syncing upstream

The pack has two upstream projects.

| Upstream | Checkout | Pin | Version |
|---|---|---|---|
| pstack, sparse from `cursor/plugins` | `~/projects/cursor-plugins` | `d618077` | 0.15.51 |
| Matt Pocock skills | `~/projects/mattpocock/skills` | `49dd158` | 1.3.1 + 46 commits |

`vendor-manifest.txt` inventories the pstack paths only, and its `BASE` line pins the upstream commit they were synced from. Fetch upstream before comparing.

1. Run `scripts/sync-upstream`. It reports, per vendored path, whether upstream moved since `BASE`, whether our copy differs from the upstream it compares against, and which rows need a three-way merge.
2. For each `3-WAY MERGE` row, take upstream's file first, then re-apply the hunk `vendor-manifest.txt` declares for that path. Delete a file upstream deleted, and delete an adaptation whose upstream text is gone, then remove its manifest line.
3. Record every difference from upstream in `vendor-manifest.txt` in the same change. A path that differs with no declared reason is a defect.
4. Advance `BASE` to the upstream commit you synced. At the new `BASE` a retained hunk reads `local modification (intended)` instead of a three-way merge, so the report separates finished work from outstanding work.
5. Verify with `scripts/validate-pack`, the test suites the release gate runs, and `scripts/sync-upstream` printing `No path needs a three-way merge.` The manifest is the record of intent.

Matt Pocock ports are frozen instead of synced. [`references/frozen-skills.tsv`](references/frozen-skills.tsv) pins their source revision and lists the files that must not change. `scripts/frozen_skills.py` fails when one does. Refreshing a port is a deliberate edit to that table and its files, not a sync run.

`skills/writing-for-agents/SKILL.md` also carries its own source revision, from an earlier port than the pack pin.

## Releases

The pack uses Semantic Versioning and tags named `vMAJOR.MINOR.PATCH`. Keep the same version in [`plugin.json`](plugin.json), [`kimi.plugin.json`](kimi.plugin.json), [the Claude manifest](.claude-plugin/plugin.json), and [the Cursor manifest](.cursor-plugin/plugin.json). The private poteto tooling package is versioned separately. During `0.x` development, describe compatibility changes in the release notes.

Use [`scripts/version`](scripts/version) to inspect or change the four manifests together:

```bash
scripts/version read
scripts/version check
scripts/version set 0.3.0 --dry-run
scripts/version set 0.3.0
```

The `set` examples prepare a future version. They do not commit, tag, push, or publish it.

To prepare a release without editing the manifests by hand, run the **Bump pack version** workflow from Actions with the target version. It sets the four manifests on a `release/v<version>` branch and opens a PR. It does not tag or publish. Review and merge it after validation, then tag the verified SHA as below.

To publish a release:

1. Select a version, update it with `scripts/version set`, and review the manifest, skill, reference, and attribution changes.
2. Commit the candidate and merge it into `main` after the [validation workflow](.github/workflows/validate.yml) passes. It checks the pack and runs the existing five-harness rig on committed source.
3. Create an annotated `vMAJOR.MINOR.PATCH` tag on the verified full SHA and push only that named tag. Published tags remain fixed. Never move or reuse them.
4. The [release Action](.github/workflows/release.yml) checks tag/version agreement, validates the exact source commit, then publishes generated notes with the actual verification limits. A manual run validates only and cannot publish.
5. Read back the published release and remote tag. Confirm the tag resolves to the verified SHA and the four manifests match its version.

For a nonpublishing check of an existing release:

```bash
gh workflow run release.yml --ref main -f tag=v0.3.0
```

A version with a prerelease suffix is published as a prerelease. A stable `0.x` version remains a normal release. Older releases do not replace the latest stable release. Matching published releases remain unchanged on retries.

GitHub Releases hold the release notes and provide tag source archives. Workflow logs stay in artifacts, with `MANUAL` and `SKIPPED` results disclosed as limits. A release does not install the pack into a live harness or change user settings.

## Dependencies

- `node`, for the prototype test suite and the `statechart` scripts.
- Python 3.11 or later, for version and pack checks without additional packages.
- Docker, for the existing five-harness validation rig.
- A forge CLI for execution: `gh` (GitHub) or `glab` (GitLab remotes).
- An existing Playwright harness or the `playwright-cli` skill (`skills/playwright-cli`), detected for UI-surface final-gate lanes.

## Stances

- The official pstack checkout stays unmodified; the vendored copy here keeps upstream content, and the remaining divergence is deliberate and manifest-tracked.
- Ported and absorbed skills keep their upstream names and attribution. The gfunc installer does not overwrite separately installed Matt Pocock skills.
- No triage labels. Type markers route ticket resolution. The plan file plus the operator's plan confirmation is the handoff to execution.
- `skills/setup-workspace/` is local gfunc work, not a pstack-origin path. The vendor manifest keeps its pstack-only scope.

## Validation limits

The existing [harness rig](scripts/validate-harnesses) separates automated assertions from manual gates. Model-backed child-agent behavior and authenticated Cursor delivery need their own evidence. Inventory or mock results do not establish either. Live installs into real harness configuration remain held by the operator.

The [Kimi profile](references/harnesses/kimi.md) defines how agents run. `scripts/validate-pack` checks five required sections, the interactive default in `Goal mode`, and the nested background default in `Subagents`. It checks that the Kimi `poteto-agent` run mode points to both sections. The Kimi rig checks the installed copy for both defaults. These checks cover the text. See the [Kimi nesting probe](docs/harness/nesting.md#results) for runtime observations.

Derived in part from MIT-licensed work by Matt Pocock (the skills pack) and Lauren Tan (pstack). See LICENSE. The frozen Matt Pocock ports, 26 files of which 15 are byte-identical and 11 changed (the 11 changed files sit in eight adapted families holding 24 files, whose other 13 companions are byte-identical), including the 0.3.0 `handoff` port, are listed in [`references/frozen-skills.tsv`](references/frozen-skills.tsv). `scripts/frozen_skills.py` fails when a frozen file changes; `skills/wayfinder/references/product-audit.md` is gfunc-authored and carries a hash there only because the frozen-directory completeness check covers it.
