# Wire audit

[`scripts/wire-audit`](../../scripts/wire-audit) reads Kimi `wire.jsonl` trails
(protocol 1.5) and reports polling, parent product edits, background work or
cron jobs under an active goal, nested background work under a main-agent
goal, empty wires, and provider failures. It reads one agent's wire, or every
agent wire in a session. It is read-only and prints counts. It never sends
anything or writes anywhere.

```bash
scripts/wire-audit ~/.kimi-code/sessions/<session>/agents/main/wire.jsonl
scripts/wire-audit --session ~/.kimi-code/sessions/<session>
scripts/wire-audit <wire> --json
scripts/wire-audit <wire> --fail-on poll
scripts/wire-audit --session <session> --fail-on nested-background
scripts/wire-audit --self-test
```

## Checks

**poll.** A *poll-shaped* Bash call matches `git status`, `git log`, or a
timed `sleep <number>` anywhere in the command, so the match is a substring
and a quoted echo of the text matches too. A Bash call that reads a background
task's `output.log` or checks its process also matches. `TaskOutput`,
`TaskList`, and `WaitFor` are poll-shaped tool calls in every wire. A nested
parent also waits for its child's completion notification instead of checking
on the task. Bash process and status checks are poll-shaped in every wire.
A *candidate* is a poll-shaped call made while at least one background child or
background Bash task is live. A child is live from `subagent.spawned` with
`runInBackground: true` until its end event. A Bash task is live from
`task.started` until `task.terminated` when its `parentToolCallId` belongs to
a Bash call with `run_in_background: true`. Overlapping children are handled
and a foreground child or Bash task never opens a window. A *finding* is a run
of two or more consecutive candidates in the same agent's tool-call stream.
Any other tool call ends a run. Child spawn and end events do not. Isolated
single polls are counted but are not findings.

**parent-authoring.** Every parent `Edit`/`Write` whose target is a product
file. Product means any path except one under `.scratch/` (the run's plan,
ledger, and store) or under `.kimi-code/` (harness session artifacts,
including plan-mode plan files), matched on path segments for absolute and
relative forms. In `--session` mode this check is evaluated for `main` only,
because children author product files by design.

**goal-mode.** A goal is active from `goal.create` until `goal.clear` or a
`goal.update` sets its status to `complete`, `paused`, `blocked`, or
`cancelled`; an `active` status resumes it. A status-less update does not
change that state. A `subagent.spawned` with `runInBackground: true` in that
window is a finding. A `cron.add` in that window is also a finding. The goal
is the continuation, so a background child or a timed tick turns the next turn
into a poll.

**nested-background.** In session mode, a `subagent.spawned` is a finding
when `runInBackground: true`, its `callerAgentId` is present and not `main`,
and its timestamp falls within an active-goal interval from the main wire.
Outside those intervals, the direct parent owns the nested task and waits for
its completion notification. A record without `callerAgentId` or a timestamp
cannot be correlated and reports zero. Single-wire input cannot prove
main-goal state.
`--fail-on nested-background` without `--session` exits 2.

## Session mode

`--session <dir>` scans `<dir>/agents/*/wire.jsonl`, audits the main wire
first, and uses its goal transitions to build active-goal intervals for the
child audits. Text mode prints the nested findings, one row per agent with any
check non-zero, and a clean-agent count. JSON mode keys the per-agent reports
under `agents` and repeats the nested findings at the top level.
`parent-authoring` is evaluated for `main` only here. A session directory with
no `agents/` directory, or no agent wires, exits 2. Nested-background
enforcement also exits 2 when the session has no main wire.

## Exit codes

- `0` no findings selected by `--fail-on` (default `none`)
- `1` findings present for the selected check
- `2` usage or input error, including a malformed wire line

`--fail-on` accepts `poll`, `parent-authoring`, `goal-mode`,
`nested-background`, `no-work`, `seat-failure`, or `none`.

## Limits (v2)

Counts span the whole wire. There is no plan-gate inference, so a
post-approval slice is out of scope, and there are no context metrics. The
single-wire input is one agent's trail. Use `--session` for the whole tree and
for nested-background enforcement. File order is authoritative within each
wire. Cross-wire nested findings use timestamps only for main-goal interval
correlation. Goal state comes only from `goal.create`, `goal.update`, and
`goal.clear` in the main wire. A main wire with no goal events produces no
intervals. Only `cron.add` is counted, not a cron fire. The pass contract for
the script is `--self-test`, not any historical count. The fixtures cover
nested dispatch inside and outside a main goal, child task polling, and child
Bash polling. The existing unittest discovery runs the same self-test through
`scripts/tests/test_wire_audit.py`.
