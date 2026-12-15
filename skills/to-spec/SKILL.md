---
name: to-spec
description: "Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed."
disable-model-invocation: true
---

This skill takes the current conversation context and codebase understanding and produces a spec. Do NOT interview the user; just synthesize what you already know.

The issue tracker is resolved per repo: a repo may commit `docs/issue-tracker.md` saying which tracker it uses. Absent that file, use this stack's default, `references/trackers/local-markdown.md` (the GitHub and GitLab variants live beside it). That path is relative to the stack root, two directories up from this skill file, so when running from anywhere else resolve the stack root from this file's location first. This stack has no triage labels; the Blueprint review packet plus the operator's plan confirmation is the handoff to execution.

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

Check with the user that these seams match their expectations.

3. Before writing, deepen the spec without widening it. Name what a top professional in the field would do here that the user did not ask for, the raw material they would start from instead of digested summaries, the specific methods and tools they would use, and what other than you or the user would show the result is right. Put settled answers in Implementation Decisions and Testing Decisions. Record unresolved gaps under Further Notes as open questions for the user, and note choices an experiment can settle as prototype questions. Leave product or preference choices to the user. Write the spec using the template below. Confirm the finished spec with the user — this is the chain's first human gate — then publish it to the project issue tracker. When an existing matching effort tree is named or found, publish into it instead of minting a new one.

4. Publish the spec and stop. The next manual step is `/poteto-mode` with the spec path or issue URL. For a small bounded change, `/poteto-mode` uses its matching implementation playbook. For a multi-phase, cross-cutting, multi-repository, unattended, or design-unclear spec, `/poteto-mode` selects the Blueprint playbook automatically, or the operator can say `blueprint this spec`. Blueprint runs `figure-it-out` Phase A and Phase B, settles architecture with `architect` or `arena` when needed, writes the design doc and technical solution doc, uses `multi-phase-plan` to write the implementation plan, and stops for operator approval. Do not implement or auto-continue into `multi-phase-plan` from this skill.

<spec-template>

## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A LONG, numbered list of user stories. Each user story should be in the format of:

1. As an <actor>, I want a <feature>, so that <benefit>

<user-story-example>
1. As a mobile bank customer, I want to see balance on my accounts, so that I can make better informed decisions about my spending
</user-story-example>

This list of user stories should be extremely extensive and cover all aspects of the feature.

## Implementation Decisions

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Testing Decisions

A list of testing decisions that were made. Include:

- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this spec.

## Further Notes

Any further notes about the feature.

</spec-template>

## Harness

This skill is harness-neutral apart from spawning. "Invoke a skill" means your harness's skill-invocation mechanism; exploration subagents are your harness's subagent tool, run locally in their own worktrees where cloud agents don't exist. Before spawning, read the active profile's Subagents section; the adapter line or `scripts/resolve-harness` supplies `harness=<name>`, `profile-root`, and `profile` (`profile-root` is an absolute pack root or `plugin`, and `profile` is absolute or relative to it; resolve them to one absolute path), and a missing or mismatched profile stops that spawn.
