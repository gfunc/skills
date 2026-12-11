# Harness: kimi

Kimi Code CLI: local subagents, CronCreate scheduled prompts, and wire.jsonl trails.

## Subagents

- **Spawn tool and arguments:** `Agent` spawns one child with `description`, `prompt`, `subagent_type`, `model`, and `run_in_background`, which defaults to **false**. `AgentSwarm` runs one prompt template over an item list at one model; the `{{item}}` placeholder varies each brief. In swarm mode (`/swarm on`, or `/swarm <task>` for one turn) `AgentSwarm` is auto-approved; outside it, manual permission mode asks. Cursor-only parameters (`environment`, `cloud_base_branch`) are rejected.
- **Todolist:** `TodoList` is the todolist a playbook opens. It is per session and offers `pending`, `in_progress`, `done` — there is no `skip` status. A playbook step not done keeps its item with a `skip: <reason>` prefix on the title and is marked `done`; a routed skill the harness lacks (`deslop`, for example) takes the same `skip:` line. Deleting the item, or marking it `done` without the evidence the step names, is a checklist failure. The list is copied from the playbook before any task todos, and a missing todolist is a skipped step, not a missing capability.
- **Choose foreground when the next step needs the result.** A foreground child returns inline in the spawning turn. Foreground is not serial; independent foreground `Agent` calls in one message run concurrently. Use one message for independent probes, reads, or judges.
- **Choose background only to detach.** A background child returns immediately and completes later. Use it only when the parent has other work and does not need the result now. Never launch a background child and then poll `TaskOutput` or `git status`; see Waiting and notifications.
- **Owner lifetime follows the continuation.** Under a goal, spawn the owners in parallel as foreground children in one message, so the goal's continuation carries them and no status check is needed. Without a goal, spawn owners in the background and let their completion notifications bring the session back. A goal keeps the turn alive and a plain session does not, so the two modes differ rather than being a preference.
- **Parallel spawn:** yes. Independent foreground `Agent` calls in one message run concurrently; `AgentSwarm` fans one template out over its item list. Heterogeneous briefs need separate `Agent` calls.
- **Final-gate lanes:** one subagent per lane. [`skills/poteto-mode/playbooks/multi-phase-plan.md`](../../skills/poteto-mode/playbooks/multi-phase-plan.md) carries the ten-lane verification contract; on Kimi each lane is one foreground `Agent` whose brief names exactly one lane, its evidence path, and its verdict.
- **Spawn bound:** `[subagent] timeout_ms` defaults to 7,200,000 and `KIMI_SUBAGENT_TIMEOUT_MS` overrides it. `0` disables the timeout. A foreground `Agent` that reaches the bound is settled `timed_out` and loses its turn. The plan checker receives the resolved minutes as `--spawn-bound`, or `unlimited` when the value is `0`; it does not read `config.toml`. A foreground Bash timeout moves the command to the background, so a lane's deadline is the harness's own timeout, which kills the process tree.
- **Nested children run in the foreground.** A subagent that spawns its own children passes no background flag. A background child of a subagent is registered under that subagent's task scope, so it does not appear in `/tasks` and the operator loses the progress panel. Foreground siblings in one message still run concurrently.
- **Dependent fan-out stays foreground.** Same-stage independent candidates go out as one foreground parallel fan-out of `Agent` calls in one message. The judge starts only after all candidates finish. Coordinator selection and synthesis follow the judge's return. A selected build starts only after its input exists. Work that consumes a pending candidate or judge verdict is dependent and must not be detached and polled.
- **Fresh child inherits parent context:** no. A child starts from its spawn prompt; the parent passes the profile path, role-prompt path, and inputs explicitly. Agent definitions are Markdown frontmatter (`name`, `description`, `whenToUse`, `override`, `tools`, `disallowedTools`, `subagents`) and cannot set a model.
- **Resume targets a live child only.** `resume` on an ended child (returned, timed out, or lost) conflicts or ends without a final message; an ended child's follow-up is a fresh spawn carrying the original brief, every later directive, and the prior agent's on-disk state.
- **Read-only and authoring seats:** a judge, cross-judge, or research seat runs on the read-only `explore` type; a code or document delegate runs on `coder` or the pack's `poteto-agent`. Where a profile line names "the read-only mode", this is it. The custom `poteto-agent` and `frontend-designer` types sit outside the default child set, so a plain child cannot spawn one.
- **Brief paths:** every spawn brief names `harness=kimi`, the absolute `profile=` path, and the absolute path of the `poteto-mode` `SKILL.md`, with the instruction to read that file in full, including its Principles section, before any work. An omission is a finding the child reports, not a fatal condition: the child resolves the plugin root from its own definition, reads both files itself, and names what the parent left out.

## Waiting and notifications

- A background completion is delivered automatically as a notification; do not poll for it. A foreground result comes inline in the spawning turn.
- `TaskOutput` is a non-blocking snapshot of a task's current state, not a wait.
- `WaitFor` is experimental, gated behind `wait_for`; it suspends the turn with a 90-second cap and consumes the completion notification it waits on.
- Neither result path needs a status loop. If the next step cannot proceed without a result, spawn that child in the foreground.
- **A provider failure is not an answer.** A child whose `resultSummary` opens with a provider banner (`Rate limit`, `no deployments`, `quota`, `503`) finished as a task but never ran as work, and so did a child that ends in `subagent.failed`. Never read that text as the child's result, never count it as a silent dropout, and retry the same seat at most once before substituting the next alias — recording the substitution. Arena's "proceed with N-1" is for a candidate that produced nothing, not for this.
- **A wait on a background child is a mode mistake.** Reaching for `TaskOutput`, `WaitFor`, `TaskList`, or repeated `git status` to learn a child's state means the spawn should have been foreground. If the next step needs the result, spawn that child in the foreground instead of waiting on the background one.

## Progress updates

- `NotifyUser` sends a progress update without ending the turn. Use it for the early approach, phase conclusions, long waits, and blockers.
- It does not ask questions. A subagent's update does not reach the parent, so a child reports in its final message.
- Completion notifications are automatic; progress updates do not replace them.

## Models

- **Main-model configuration:** `~/.kimi-code/config.toml` — top-level `default_model`, `[models."<alias>"]` entries, and provider auth; `-m` or `/model` selects per session; `/provider` imports a provider catalog into `[models]`.
- **Two alias sets, and only one spawns.** *Selectable* means a `[models]` entry whose provider authenticates. *Spawnable* means a key of `[secondary_model.models]`; that table — not `[models]` — is the exact list `Agent`/`AgentSwarm` accept and the list `scripts/check-models` validates. An alias present in `[models]` alone is selectable and still rejected at spawn with `Invalid model … Available models: <pool>`, so a `[models]` entry never establishes spawnability by itself. Alias ids match exactly and are case-sensitive; verify against the serving provider's model listing (for example the gateway's `/v1/models`) rather than normalizing case.
- **Subagent model mechanism:** the `model` parameter on `Agent`/`AgentSwarm`, offered only when `[secondary_model]` is configured. The pool is a `models` table of aliases, an optional `default_model`, and `force = true`, which pins every spawn and removes the parameter. Agent files cannot set a model; a Claude-style `model:` frontmatter field is ignored. The pre-0.42.0 experimental secondary-model flag no longer exists — the configured pool is the only gate.
- **Per-spawn model parameter:** yes, while a pool is configured; without one, subagents inherit the caller's model and the parameter is not offered.
- **Inheritance token:** `primary` — the caller's model and effort. Omitting the parameter inherits the caller's model.
- **Operator binding:** role intent lives in `~/.agents/pstack-models.md`, a skill-read convention that no harness auto-loads and that cannot make a model available. Native binding: `~/.kimi-code/config.toml` (`default_model`, `[secondary_model]`); project `local.toml` carries no model keys.
- **Model smoke:** run `scripts/check-models` before any fan-out that picks seats. It needs no spawn: it reads the pool and exits non-zero on an alias the harness cannot spawn. A bare invocation checks nothing and exits 2. Each flag checks one input: `--all` every alias in `~/.agents/pstack-models.md`, `--brief <path>` a brief's `Model:` lines, `--file <alias>` one alias named directly. To check the operator file, pass `--all`; `--file` takes an alias, not a path. A FAIL on a role this run will not spawn is another workflow's drift: name it and move on. Prove a **newly added** alias routable end to end with one foreground `Agent`, and confirm it against that spawn's `subagent.spawned` wire event, which records the model and effort.

## Transcripts

- **Transcript root:** `~/.kimi-code/sessions/wd_<slug>_<hash>/session_*/agents/*/wire.jsonl` — one trail per agent (`agents/main/`, older sessions `agents/agent-<n>/`). `~/.kimi-code/session_index.jsonl` maps a session to its directory.
- **Relocation variable:** `KIMI_CODE_HOME` relocates the config and session root (default `~/.kimi-code`).

Append-only JSONL, protocol 1.5, first line `metadata`. Correlate across trails by `turnId`, `toolCallId`, `subagentId`, and `taskId`; `subagent.spawned` records the model and effort chosen per spawn.

## Scheduler

- **Scheduler:** CronCreate — a timed job that injects a stored prompt. Jobs persist under the session directory's `cron/`.
- **Who may arm:** the main agent only. `CronCreate`, `CronList`, and `CronDelete` are refused outside the main agent ("Cron tools are only supported by the main agent."), so a subagent's armed tick never exists; tasks live only in the main session.
- **Firing condition:** the session process is alive and the main loop is idle. The scheduler is an in-process poll that is skipped while the main agent's turn is running, so background children do not block ticks, while a foreground child or an active goal keeps the loop running and starves them; a missed due time is not lost.
- **Delivery:** a fire lands as a user message in the main session's context with origin kind `cron_job`, carrying the stored prompt. It opens a new main-agent turn; it is never delivered to a subagent.
- **Coalescing:** missed fires collapse into one delivery whose `coalescedCount` records how many occurrences were missed. `stale="true"` marks a recurring task's final fire at age 7 days, after which the task is deleted. A tick prompt acts once on the latest state — the count is elapsed periods, not a queue — and treats `stale="true"` as re-arm-or-stop: recreate the task if the schedule is still wanted, otherwise stop.
- **Session end:** nothing fires while the CLI is closed, and in-process children die with the CLI. A resumed session gets exactly one coalesced catch-up delivery; a brand-new session starts empty. Agent ids are not reattachable running work; reattach by PR and branch and respawn from the stored brief. Overnight auditing needs the CLI alive — the SIGUSR1 forced-tick and system-cron-driving-`kimi -p` paths exist in code but stay unexercised and are not adopted.
- **Goal interaction:** a tick and a goal compete for the same idle loop and serialize; in the race between the idle check and delivery, a tick can be steered into a live goal turn. Delete an armed tick on pause, completion, or cancel.

## Goal mode

- `/goal <objective>` starts a persistent objective the session pursues across automatically continuing turns. State the finish line and the stop condition; the objective runs up to 4000 characters.
- A goal stops as `complete`, `paused`, or `blocked`. `/goal status`, `pause`, `resume`, `cancel`, `replace`, and `next` manage it.
- Budgets exist for time, turns, and tokens; `/goal status` reports progress. `SetGoalBudget` is the main-agent tool where it is exposed.
- Use `/goal` for autonomous-run predicates. Use CronCreate for timed audit ticks. There is no `/loop`.
- Under a goal, spawn every child in the foreground. Foreground calls in one message still run concurrently. A goal continues the turn as soon as one ends, so a background child leaves the next turn with nothing to do but poll.
- Outside a goal, a background child covers work the parent does not need now. After dispatch, end the turn; the completion notification is the wakeup. `TaskOutput`, `TaskList`, `WaitFor`, and repeated `git status` are not.
- A timed audit tick and a goal are mutually exclusive. The goal is the continuation. Delete an armed tick on pause, completion, or cancel.
- **Operator gates stop continuation.** Before waiting for an Arena direction choice, a degraded-comparison decision, a spec confirmation, or another operator decision, mark the active goal as blocked or paused and delete any armed tick. End the turn. The operator's reply resumes the same effort and, when still wanted, the goal or schedule. A continuation that answers the gate for the operator is a violation, not progress.

## Plan mode

- Plan mode entry varies by build. Do not rely on programmatic entry; handle the active state.
- `ExitPlanMode` presents the plan for approval; a rejection keeps plan mode active.
- While plan mode is active, writes outside the plan file, `TaskStop`, `CronCreate`, and `CronDelete` are blocked.
- Ask all scope questions in the same approval summary as the plan handback, so one approval settles the plan and the open calls together.

## Cost and context

- The wire carries `usage.record` and `token_counting.measured` events; there is no model-visible cost API.
- Switching model or effort invalidates the prompt cache. Each child consumes tokens.
- `/goal` and `SetGoalBudget` bound a long run; goal continuation checkpoints across turns instead of holding one giant turn open.

## Forge

- **Forge CLI:** `gh` by default; `glab` when the remote is GitLab.

## UI Driver

- **UI driver:** Playwright, or `playwright-cli` (`skills/playwright-cli`) when the repo selects it.
- **Static-file pass:** `playwright-cli` refuses `file:` URLs unless `PLAYWRIGHT_MCP_ALLOW_UNRESTRICTED_FILE_ACCESS=1` is set when the browser session starts. Setting it on a later command does not change an existing session. With the opt-in the CLI opens the file; without it, drive the artifact through the installed Playwright library. An HTTP server is a different runtime and does not substitute.

## Store

- **Store path:** `.scratch/<feature-slug>/` in the target repo.

## Optional Runtimes

- **Optional runtimes:** bun (the bundled `scripts/watch-pr`, which no playbook invokes), Playwright (`skills/playwright-cli`), tmux or a PTY for driving CLIs, and any MCP server a workflow names.

None is required by the pack. A missing runtime stops only the step or lane that needs it, with the reason disclosed; harness-neutral work continues. The installer warns when a known optional runtime is absent. bun installs with `curl -fsSL https://bun.sh/install | bash`; a playbook that needs it offers that command and installs only on the operator's consent, with no setup-flow edits. The install lands at `~/.bun/bin/bun`, and PATH gains it only via the `~/.bashrc` lines the installer appends — non-interactive shells do not read `~/.bashrc`, so invoking `bun` by name fails; call `~/.bun/bin/bun` by full path or export `PATH="$HOME/.bun/bin:$PATH"` in the invoking script.

## Capabilities

- **Active harness:** `kimi`
- **Version floor:** Kimi Code 2.3.0; older installs reinstall. 2.3.0 requires qualified plugin skill names; the 2.2 bare-skill-name behavior is dropped.
- **Structured question:** `AskUserQuestion`; with no such tool, ask in chat with numbered options.
- **Skill folders:** project `.kimi-code/skills/` and `.agents/skills/`; user `$KIMI_CODE_HOME/skills/` (default `~/.kimi-code/skills/`) and `~/.agents/skills/`.
- **Skill invocation:** `disable-model-invocation: true` removes a skill from the model listing and makes the Skill tool refuse it, whatever activated the calling skill. A workflow another skill routes to omits the flag. Shared reference reached by file pointer keeps it.
- **HAS:** local subagents with background runs and a per-spawn model parameter when a pool is configured; `AgentSwarm` template fan-out with swarm-mode auto-approval; tower mode (`/tower on`); CronCreate; the wire.jsonl trail format; a plugin manifest (`kimi.plugin.json`) carrying skills, agents, hooks, and commands.
- **LACKS:** per-agent `model:` frontmatter; `deslop`, the cursor-team-kit control skills, and a built-in skill-authoring tool; a built-in PR tool.

## Role mapping

poteto-mode resolves its delegates through this mapping. The chat that receives `/poteto-mode` runs the playbook and owns every spawn. Resolution order: a named plugin agent, then the built-in types, then the main-agent fallback, then sequential/degraded with disclosure.

- **Execution delegate (`poteto-agent`):** the plugin agent from `agents/poteto-agent.md`, registered through `kimi.plugin.json` `agents`. It reads poteto-mode's `SKILL.md` and Principles index in full before any work, so substituting a bare built-in skips that read and drifts. Its `subagents` list is `coder, explore, plan, comment-sicko`, so `/no-comments` can spawn the registered leaf reviewer from this delegate.
- **Routed workflow skills:** `how`, `why`, `interrogate`, `reflect`, and `swarm` set their own agent choice for diverse-model review. Respect what the skill prescribes; do not override it to `poteto-agent`.
- **Read-only seats:** a judge, cross-judge, or research seat runs on `explore`.
- **Frontend designer:** the plugin agent `frontend-designer` from `agents/frontend-designer.md`, which reads `skills/design-craft/SKILL.md` before producing a candidate.
- **Nested spawn:** yes. Every agent, custom included, gets the `Agent` tool and can spawn its own children. The `subagents` field narrows the allowed child types; with no field the default set is `coder, explore, plan`. The check runs before any child starts and the error names the allowed set, for example `Subagent type "plan" is not allowed for this agent. Allowed subagent types: coder, explore.` Custom agents sit outside the default set, so a plain child cannot spawn another custom agent unless its list names that type. No depth number is documented. Tested on Kimi Code 2.10.0.
- **Parallel spawn:** yes; independent foreground `Agent` calls in one message run concurrently, and `AgentSwarm` fans out a template.
- **Continuation:** `/goal` is native; CronCreate is the timed tick. There is no `/loop`. Under a goal, spawn children in the foreground and arm no audit tick.
- **Frontmatter:** `background` no, `is_background` no, `subagents` yes, `tools` yes, `model` ignored (agent files cannot set a model).
- **Fallback:** only when a harness reports no spawn at all. Kimi always has `Agent`, so this fallback is unused; if a future build removes spawning, the main agent runs the playbook step itself in sequence, disclosed in the ledger.

### Role model table

poteto-mode carries one `Model: <role>=<model>` line per role in each brief; the pstack design skills read it before `~/.agents/pstack-models.md`. On Kimi the value must be a `[secondary_model.models]` alias, and the spawn passes it as `Agent`/`AgentSwarm` `model: "<alias>"`. `setup-workspace` owns the model phase and writes the aliases into `[secondary_model.models]`.

| Role line | Meaning |
|---|---|
| `Model: frontend designer=<alias>` | the frontend designer agent — pass as `model` on its spawn |
| `Model: how explorer=<alias>` / `how explainer=<alias>` / `why investigators=<alias>` / `why synthesizer=<alias>` / `architect runners=<alias>` / `arena runners=<alias>` / `arena cross-judge pool=<alias>` / `swarm workers=<alias>` | the pstack skill role lines, consumed by that skill |
| `Model: feature=<alias>` / `bug-fix=<alias>` / `perf-issue=<alias>` / `refactoring=<alias>` / `hillclimb=<alias>` | poteto-mode's code playbook role lines, consumed by that playbook's delegates |
| `Model: hardest tasks=<alias>` / `judgment and prose=<alias>` | poteto-mode's difficulty and prose tiers |

poteto-mode requires the resolved value written into every delegation brief and treats a brief omitting a role line as a finding: stop and name the role. A role with no configured line resolves its documented default, and that value still appears in the brief. `inherit-parent`, `auto`, and `primary` are deliberate choices, not omissions.

**Lane model line.** The plan may name a fast-tier alias for `Model: swarm workers=` only when every lane is one asserted subcommand and the verdict stays with the PR owner. The qualitative lanes (sanitization, state honesty, stale or retry behavior, cross-page agreement) keep a stronger alias and an owner-read verdict.

**Per-harness limit.** A configured `[secondary_model]` pool is required before any per-role line can be honored; without one the `model` parameter is not offered and every spawn inherits the caller's model. `force = true` removes the parameter and pins every spawn to `default_model`, so it is reserved for single-model runs and cannot express a per-role table. An alias missing from `[secondary_model.models]` stops that spawn with the available aliases named; do not silently fall back. Confirm each alias against the spawn's `subagent.spawned` wire event.
