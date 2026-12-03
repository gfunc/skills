---
name: arena
description: "Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for /arena, 'arena this', 'throw it in the arena', or when one attempt at a non-trivial artifact would lock in the wrong shape."
---

# Arena

Open a todolist with one entry per phase (Frame, Fan out, Cross-judge, Pick, Graft, Verify) before launching anything.

**Harness profile.** Read the active profile before harness-dependent work; `profile` is absolute, or relative to `profile-root` (`plugin` means the installed plugin root), and a parent passes its child the resolved absolute path; stop the affected action if the profile is unavailable.

## Phase A: Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate is producing.
2. Derive the rubric, 3-6 concrete gradeable criteria for what success looks like on *this* task. It is the picker's tool in Phase D. Candidates only see the task.
3. Pick the runners. If the caller's brief carries a `Model: arena runners=<model>` or `Model: arena cross-judge pool=<model>` line, use that line's value for its seat before reading `~/.agents/pstack-models.md`; otherwise read the file's line, then the default stated here. A brief line does not make a model available: still apply the availability and family checks below, and on a value the profile cannot express, record the substitution and disclose it. With no brief line, use the `arena runners` line in `~/.agents/pstack-models.md`. Read the profile's Models section for the native binding, availability gate, subagent mechanism, and inheritance token. If the file or that line is missing, default to one each on `claude-opus-5-5-xhigh` and `grok-4.7-xhigh-fast`. An `auto`, `inherit-parent`, or profile inheritance-token entry in this line or the cross-judge line means the parent model, so omit `model` for it. If a configured entry is not established as available, run that seat on its family's default and say so. Families go by prefix: `claude-*`, and `grok-*` with `cursor-grok-*` and `composer-*`. A refused `composer-*` entry runs on `grok-4.7-xhigh-fast`. With no family match, use `claude-opus-5-5-xhigh`. If no family default is established as available, stop that seat and say why. Spawn more runners when the arena covers multiple design directions. Use the same model N times when the work is generation-bound rather than judgment-sensitive. Pick each subagent's reasoning level and fast or standard speed for the job, per the Subagents section of the profile.
4. Give each candidate its own output location (a git worktree where possible, otherwise `.scratch/arena-<slug>/candidate-<n>/` under the target repo's artifact root), per the **principle-separate-before-serializing-shared-state** skill.
5. Record the actual model and family used for every seat after each substitution. An unknown model ID remains distinct and disclosed instead of being normalized to the Claude default to make a judge eligible. Judge independence is evaluated against the actual candidate models, not the aliases originally requested.

## Phase B: Fan out

Spawn all N subagents in one message using the tool and arguments the profile's Subagents section names, each with the task, the path to the shared grounding, its own output path, the active `harness=`/`profile=` paths, and instructions to produce the artifact and a short rationale naming the alternatives it considered and what it rejected. Where parallel spawn is unsupported, run them sequentially and disclose the reduced independence in the reply and trail.

Distinguish a dropout from a failed seat. A candidate that ran and produced no artifact is a **dropout**. Proceed with N-1 and note it. A seat killed at the harness's spawn wall-clock bound is a dropout with a partial artifact: spawn a fresh replacement that adopts the seat's output location, brief it with the original scope plus the predecessor's partial state, and tell it not to trust the predecessor's completion claims. A second bound-death on the same task means the framing is wrong: reframe the artifact scope or the seat family instead of substituting again. Pre-size the spawn bound (the profile's Subagents section names it) when candidates build large single-file artifacts. A **provider-failed seat** never ran as work. Its result has a provider banner such as rate limit, quota, no deployments, or 503, or it ends as the profile's failed-seat record. Follow the active profile's retry and substitution rule and record the outcome instead of continuing with N-1.

Before judging, count the **viable** candidates that ran to completion on independently authored artifacts. The requested comparison is intact only with two or more. With fewer, disclose a **degraded** run and stop before Phase C and any selected build. The operator decides whether to replace the seat, rerun, accept a degraded comparison, or abandon it. A candidate cannot judge itself, and a judge from a model family that authored any viable candidate is not independent.

## Phase C: Cross-judge

After all Phase B candidates complete, choose one model from the `arena cross-judge pool` line in `~/.agents/pstack-models.md`, unless the caller's brief carries a `Model: arena cross-judge pool=<model>` line, which wins first. If the file or that line is missing, choose from `claude-opus-5-5-xhigh`, `grok-4.7-xhigh-fast`, or `gpt-6.1-sol`. An `auto`, `inherit-parent`, or profile inheritance-token entry is the parent model, so it never judges. Prefer a different model family from the parent's. Require a family that authored none of the viable candidates. Every later judging round, including a re-judge after a revision, spawns a fresh seat under the same rule. If the pool cannot supply one, stop and disclose it. Spawn one fresh judge subagent on the chosen model in the profile's read-only mode where it has one; if the job needs external context, use a mode that keeps MCP access. It sees the rubric and the candidates by path label, scores each criterion, and recommends a base with rationale. It starts only after the candidates finish.

## Phase D: Pick a base

Phase D finishes only after the judge returns. Read every candidate end to end before picking. Score each against the rubric criterion by criterion, not on holistic feel, and compare your scoring with the judge's verdict. Agreement on the base confirms the pick. Disagreement means one of you is biased or the rubric was ambiguous. Read both rationales before deciding.

Pick the base a future maintainer can extend most easily without breaking invariants. When two feel tied, prefer the cleaner boundary or smaller API, per the Laziness Protocol.

Write the synthesis note's decision core before Phase E starts. Name the base and why, the judge's verdict, and each planned graft with its source candidate. Append verification results later.

## Phase E: Graft

Phase E waits for the Phase D record: the synthesis note's decision core (base, verdict, planned grafts) must exist before grafting starts.

Walk each losing candidate once more for what is worth porting into the base, usually one or two things per candidate, not most of it. Fold each graft in by hand, per the **principle-redesign-from-first-principles** skill, so the result stays coherent under one mental model. Don't paste mechanically. Downstream selected builds built from this arena's output wait for the same record plus Phase F's verification result.

If the candidates converge on one shape, that is strong agreement. Note it and ship the consensus shape. No graft is needed. If they wildly diverge, Phase A was under-specified. Reframe and re-run rather than averaging the divergence.

## Phase F: Verify

Verify the synthesized artifact like any other output, per the **principle-prove-it-works** skill. If verification finds a problem the arena missed, either Phase A was wrong (re-frame and re-run) or a candidate caught it and you missed the graft (go back to Phase E). Don't paper over it.

## Outputs

One synthesized artifact, with a short synthesis note alongside naming the base and why, the cross-judge's verdict, each graft with its source candidate, what was rejected and why, any convergence or dropouts, provider-failed seats with their retry or substitution, and the verification result (appended after Phase F).
