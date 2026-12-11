---
name: no-comments
description: "Review a diff for comments and workaround code before it ships. Use before any code review or PR, spawning Comment Sicko, fixing accepted findings, and offering encodings for claimed constraints."
---

# No comments

**Harness profile.** Read the active profile before harness-dependent work; `profile` is absolute, or relative to `profile-root` (`plugin` means the installed plugin root), and a parent passes its child the resolved absolute path; stop the affected action if the profile is unavailable.

Spawn Comment Sicko. Act on accepted findings.

Defer to Comment Sicko's fresh perspective.

## Scope

Use the caller's files or diff. Otherwise use the current diff against the base branch, default `main`, including the working tree.

## Steps

1. Spawn Comment Sicko using the tool and arguments the profile's Subagents section names. On Kimi use `subagent_type: "comment-sicko"`, including from a `poteto-agent` whose declared allowlist includes that type. When you are already Comment Sicko, review the scope directly instead of spawning another reviewer. Pass the scope and the active `harness=` and `profile=` paths. Pick each subagent's reasoning level and fast or standard speed for the job, per the Subagents section of the profile. Do not restate its rules. If your harness doesn't have comment-sicko registered as a subagent, or the caller's profile cannot delegate it, spawn a general subagent instead, and make its prompt [`references/comment-sicko.md`](references/comment-sicko.md) verbatim, then the scope and paths. Name the fallback in the reply. If your harness has no subagent tool, run that prompt yourself in a fresh pass over the scope and disclose the reduced independence in the reply.
2. Inspect its report and diff. Reject application-code edits, scope escapes, exception-protected deletions, misstated `MUST KILL` reasons, and flags that treat kept intentional code as guilty. Reshape flags on our-code surprises stay actionable. Do not restore those comments. A keep survives only with proof it is about something we cannot change. Audit missed scoped lint and TypeScript suppressions. Correctness or safety suppressions stay actionable `MUST KILL`s. Restore deletions only with exact exceptions and scoped proof. Before accepting thin `IMPORTANT` or `do not remove` kills or keeps, trace their symbol or run `/why` on it. If a kill is ambiguous, do not restore. If a keep is refuted or still ambiguous, delete it. Revert and rerun one rejected report with the failure named. Reject a second, report it open, and fail `/no-comments`.
3. Fix trivial accepted flags directly by deleting a dead path, dropping a parameter, or using the real API. If any fix needs a shape, run `/architect` once for the accepted set and surrounding code. Stop at the sketch. Architect shapes. Step 4 implements.
4. Implement the smallest root-cause fix in scope. Remove every named workaround. If the root cause is out of scope, land the smallest in-scope fix and report the rest open. The **principle-fix-root-causes** and **principle-redesign-from-first-principles** skills guide intent only. Neither authorizes widening the fence nor fixing instances outside it. Never bolt on symptom guards.
5. Constraint comments say `do not remove`, `do not change wording`, or `talk to X before changing`. Leave keeps about things we cannot change. Offer the cheapest in-scope type, runtime, test, or CI lint. Wait for interactive approval. Unattended and eval require caller pre-approval. If approved, encode then delete. Otherwise delete, report the constraint open, and sketch out-of-scope work.
6. Report the deletion count, restored comments, reruns, architect sketch, fixes, encoding offers, encodings, unenforced constraints, and other open work.
