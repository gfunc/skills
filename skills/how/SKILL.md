---
name: how
description: "Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should this live\", \"which package owns this\", \"is this the right layer\"). Explains subsystem architecture, runtime flow, onboarding mental models. Use why for motivation."
---

# How

Explore the codebase to answer "how does X work?" questions.

**Harness profile.** Read the active profile before harness-dependent work; `profile` is absolute, or relative to `profile-root` (`plugin` means the installed plugin root), and a parent passes its child the resolved absolute path; stop the affected action if the profile is unavailable.

If the scope is ambiguous, state your interpretation and explore. The user can redirect.

## 1. Explain

Spawn one subagent with the tool and arguments the profile's Subagents section names, in its read-only mode where it has one, that explores and explains in one pass. If the caller's brief carries a `Model: how explorer=<model>` line, use it before reading `~/.agents/pstack-models.md`; otherwise read the file's `how explorer` line, then the default `grok-4.7-xhigh-fast`. A brief line does not make a model available: still apply the availability check, and on a value the profile cannot express, record the substitution and disclose it. Pick the subagent's reasoning level and fast or standard speed for the job, per the Subagents section of the profile. Give it the user's question and this brief:

> You are writing an architectural explanation for a senior engineer. Explore the codebase and write an explanation that a senior engineer unfamiliar with this area could read and walk away with a solid mental model. They should understand the architecture well enough to start working in it confidently. You have read-only access to the codebase.

## 2. Present

Present the subagent's output. Light edits for clarity or context from the conversation are fine. Do not substantially rewrite it.
