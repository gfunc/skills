# Harness: codex

Codex CLI: plugin-native through the portable root manifest, subagents as standalone TOML agents, and no built-in scheduler.

## Subagents

- **Spawn tool and arguments:** `spawn_agent`, with multi-agent tools enabled by default. A spawn takes the task prompt and an agent selection; built-ins are `default`, `worker`, and `explorer`. An explicit per-spawn model is documented as the highest-precedence input, but its structured argument schema is unverified on 0.163.0, so pass a model choice through a custom agent TOML or the `[agents]` defaults.
- **Parallel spawn:** yes. Independent `spawn_agent` calls run concurrently under the multi-agent tools.
- **Spawn returns an agent ID before the result.** Keep the ID and the pending playbook step for each agent. See [Waiting and notifications](#waiting-and-notifications) for when to wait for results or return control to the operator.
- **Fresh child inherits parent context:** no. A child starts from its task prompt; the parent passes the profile path, role-prompt path, and inputs explicitly. Children inherit the parent's provider, permissions, MCP servers, and sandbox, and cannot override `model_provider`, `sandbox_mode`, or `mcp_servers`.

Custom agents are standalone TOML files, one per file, at `$CODEX_HOME/agents/*.toml` (user) or `.codex/agents/*.toml` (project), and require `name`, `description`, and `developer_instructions`. The pack does not plugin-package agents; the installer copies `codex-agents/*.toml` into `$CODEX_HOME/agents/`.

- **Spawn bound:** no wall-clock spawn bound is documented for `spawn_agent`. Pass `unlimited` to the plan checker.

## Waiting and notifications

- **Wait when a result blocks the current turn.** Dispatch all ready independent work first. Use `wait_agent` when exposed. Pass the IDs whose results can unblock the next step and use a timeout suited to the work. A timeout leaves the result pending. Use a completion notification or a blocking wait for the next result. Skip short status loops with `list_agents` or shell commands.
- **Hand back an ordinary interactive turn when the result can wait.** Report what is still running and which step is pending. A completion notification can arrive without starting a new parent turn. If the parent stays idle, resume on the operator's next message. Match the result to the recorded agent ID, verify it, and advance the steps it unblocks.

## Models

- **Main-model configuration:** `~/.codex/config.toml` (`model`, `model_provider`, optional `model_catalog_json`); `--model` or `-c model=...` for one run; profiles `~/.codex/<name>.config.toml` via `--profile`.
- **Availability gate:** the model string must be offered by the selected provider, account, and workspace. Custom or gateway providers can supply a catalog through `model_catalog_json` at startup or `model_catalog_url` at the provider level; a profile can override `model_catalog_json`. Project config cannot set `model_provider`.
- **Subagent model mechanism:** `[agents].default_subagent_model` and `default_subagent_reasoning_effort` set the default; a custom agent TOML `model` plus optional `model_reasoning_effort` overrides per agent; an explicit spawn request takes precedence. Otherwise the child inherits the parent's model.
- **Per-spawn model parameter:** partial. The docs describe an explicit spawn request as the highest-precedence input but do not publish the `spawn_agent` schema on 0.163.0; a skill can request a model in prose, not pass a verified structured argument.
- **Inheritance token:** omitted — no `inherit` or `primary` token is documented; an absent model runs on the parent's.
- **Operator binding:** role intent lives in `~/.agents/pstack-models.md`, a skill-read convention that no harness auto-loads and that cannot make a model available. Native binding: `~/.codex/config.toml`, `~/.codex/<name>.config.toml` profiles, and `~/.codex/agents/*.toml`.
- **Model smoke:** run a probe through `spawn_agent` or a custom agent TOML carrying the model; with the per-spawn model schema unverified, record `manual`.

## Transcripts

- **Transcript root:** `$CODEX_HOME/sessions/YYYY/MM/DD/rollout-<timestamp>-<uuid>.jsonl`; sessions are not grouped by project, so filter rollouts by the `cwd` in `session_meta` or resolve a session id through `state_5.sqlite` `threads.rollout_path`.
- **Relocation variable:** `CODEX_HOME` relocates the config and session tree (default `~/.codex`).

Append-only envelope `{timestamp, ordinal, type, payload}`; `ordinal` plus the payload ids are the correlation keys. Record vocabulary (observed 0.163.0): `session_meta` (session id, cwd, CLI version, provider, git metadata — one per file), `turn_context` (turn id, `model`, reasoning effort, approval/sandbox policy), `world_state` (the loaded `AGENTS.md` text — reconstruct which instructions were active), `response_item` (the conversation: `message`, `reasoning`, `function_call` / `function_call_output` — pair a call with its output by position/`call_id` and count tool calls by `function_call.name`), `event_msg` (turn boundaries `task_started`/`task_complete`, per-item `item_completed`, `token_count`), and `token_usage_record`. The `state_5.sqlite` `threads` table also carries cwd, model, and `reasoning_effort`; `thread_history_*.sqlite` is a paged projection with rollout byte offsets, not the source of truth. The on-disk subagent trail layout is unconfirmed; verify it before auditing one. `codex exec --json` is the stable headless event stream for new captures (`item.*` events); `codex exec --ephemeral` writes no rollout. The hook-facing transcript format is explicitly not stable — version-tolerant parsers, same rule as Claude.

## Scheduler

- The CLI has no built-in scheduler. Use a blocking watcher for an event such as CI completion. If the run needs a timed audit, use an external scheduler.

## Goal mode

- `/goal <objective>` is native (`features.goals` is stable and on by default). Use it when the operator asks for goal-driven continuation. Give it a checkable finish condition.
- When only required child results or an external event can unblock the goal, use the blocking wait for that result or event. Ending the turn with an active goal can start another turn before anything changes. If the operator needs the current conversation free while the goal runs, run the goal in a separate Codex session.

## Progress updates

No progress-update tool. The closing reply is the human channel; report at phase boundaries in the reply.

## Plan mode

- Codex has plan mode (`/plan`, or Shift+Tab), entered by the user; it holds the agent read-only until the operator approves the plan. It is experimental and flag-gated, so verify the host exposes it before relying on it.

## Forge

- **Forge CLI:** `gh` by default; `glab` when the remote is GitLab.

## UI Driver

- **UI driver:** Playwright, or `playwright-cli` (`skills/playwright-cli`) when the repo selects it.

## Store

- **Store path:** `.scratch/<feature-slug>/` in the target repo.

## Optional Runtimes

- **Optional runtimes:** bun (the bundled `scripts/watch-pr`, which no playbook invokes), Playwright (`skills/playwright-cli`), tmux or a PTY for driving CLIs, and any MCP server a workflow names.

None is required by the pack. A missing runtime stops only the step or lane that needs it, with the reason disclosed; harness-neutral work continues. The installer warns when a known optional runtime is absent.

## Capabilities

- **Active harness:** `codex`
- **Version floor:** Codex 0.163.0; older installs reinstall.
- **Structured question:** none documented on 0.163.0; ask in chat with numbered options.
- **Skill folders:** project `.agents/skills/` (scanned from the working directory up to the repo root); user `~/.codex/skills/` and `~/.agents/skills/`.
- **HAS:** a plugin system (root portable `plugin.json` with the agent-plugins `$schema`, or `.codex-plugin/plugin.json` as the compatibility fallback; skills listed as `plugin:skill`); plugin hooks via `hooks/hooks.json` with a Claude-compatible event schema; `codex exec` headless mode (`--json`, `--ephemeral`); symlinked skill folders for a skills-only install; multi-agent tools enabled by default; custom agents installed as TOMLs by the installer.
- **LACKS:** plugin-packaged subagents (the installer copies the TOMLs instead); a built-in scheduler (external cron); project-grouped transcripts (filter rollouts by `cwd`); automatic hook trust (non-managed hooks need a per-hash `/hooks` review); a plugin-writable `AGENTS.md` channel — it is operator-owned and the installer must not write it; host-provided slop-strip, control, and skill-authoring skills (use the pack's Harness fallbacks).

## Role mapping

poteto-mode resolves its delegates through this mapping. The chat that receives `/poteto-mode` runs the playbook and owns every spawn. Resolution order: a named custom agent, then the built-in `worker`, then the main-agent fallback, then sequential/degraded with disclosure.

- **Execution delegate (`poteto-agent`):** the custom agent installed from `codex-agents/poteto-agent.toml` into `$CODEX_HOME/agents/`, selected by `name` in a `spawn_agent` request. It reads poteto-mode's `SKILL.md` and Principles index in full before any work. Codex nests: the spawn tool tells the child it can spawn its own subagents. Default depth is undocumented; treat a depth hit as unverified and fall back.
- **Frontend designer:** the custom agent from `codex-agents/frontend-designer.toml`, which reads `skills/design-craft/SKILL.md` before producing a candidate.
- **Routed workflow skills:** `how`, `why`, `interrogate`, `reflect`, and `swarm` set their own agent choice. Respect what the skill prescribes; do not override it to `poteto-agent`.
- **Read-only seats:** a judge, cross-judge, or research seat runs on `explorer`.
- **Nested spawn:** yes; no documented depth limit. `agents.enabled = false` disables the multi-agent tools entirely.
- **Parallel spawn:** yes, bounded by `max_concurrent_threads_per_session`.
- **Continuation:** see [Goal mode](#goal-mode) and [Scheduler](#scheduler).
- **Frontmatter (TOML):** `background` no, `is_background` no, `subagents` no, `tools` no (capabilities come from `features.*`), `model` yes.
- **Fallback:** with multi-agent tools off or at a depth hit, the main agent runs the playbook step itself in sequence, disclosed in the ledger. The installer's TOML copy is a pack convention, not a Codex plugin feature.

### Role model table

poteto-mode carries one `Model: <role>=<model>` line per role in each brief; the pstack design skills read it before `~/.agents/pstack-models.md`. On Codex the value is a provider catalog model string, passed as `spawn_agent` `model`.

| Role line | Meaning |
|---|---|
| `Model: frontend designer=<model>` | the frontend designer agent — pass as `model` on each spawn |
| `Model: feature=<model>` / `bug-fix=<model>` / `perf-issue=<model>` / `refactoring=<model>` / `hillclimb=<model>` | poteto-mode's code playbook role lines, consumed by that playbook's delegates |
| `Model: hardest tasks=<model>` / `judgment and prose=<model>` | poteto-mode's difficulty and prose tiers |
| `Model: how explorer=<model>` / `how explainer=<model>` / `why investigators=<model>` / `why synthesizer=<model>` / `architect runners=<model>` / `arena runners=<model>` / `arena cross-judge pool=<model>` / `swarm workers=<model>` | the pstack skill role lines, consumed by that skill |

**Per-harness limit.** `spawn_agent.model` is exposed only under `[features.multi_agent_v2]` (the `expose_spawn_agent_model_overrides` flag; verify the argument exists on the installed version before passing it), and a custom agent TOML `model` outranks an explicit spawn value, so a role file defeats the brief's line. When the gate is off or the chosen agent TOML pins a different model, fall back to `[agents].default_subagent_model` or the parent's model, record the model the run actually used, and disclose the mismatch in the reply and ledger. No automatic fallback is documented: a model the provider, account, or workspace does not offer stops that spawn.
