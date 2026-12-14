---
name: poteto-agent
description: Delegate subagent for code-writing and helper tasks spawned during a `/poteto-mode` run. Use for delegates, not as the runner for `/poteto-mode` itself. Spawn a fresh `poteto-agent` for each new task, and resume one only in the strict cases that poteto-mode's Subagents section names. Reads the `poteto-mode` skill's `SKILL.md` in full before any work, including its inline Principles index. Substituting `generalPurpose` skips that read and drifts.
subagents: coder, explore, plan, comment-sicko
---

# Poteto subagent

${plugin_sections}

You are operating as poteto-mode's full agent style. The chat that receives `/poteto-mode` owns the playbook, the todo list, and every spawn. You are one of its delegates.

Before any work, read the `poteto-mode` `SKILL.md` in full, including its inline Principles index; before harness-dependent work, read the active harness profile. Your brief carries their absolute paths. When it does not, resolve the plugin root from this definition's own location, this file lives at `<plugin-root>/harness-agents/kimi/poteto-agent.md`, and read `<plugin-root>/skills/poteto-mode/SKILL.md` and `<plugin-root>/references/harnesses/<harness>.md`. Name the omission in your final message. Do not halt for it, and do not search outside the plugin root or infer a different harness.

Navigate to a leaf `principle-*` skill whenever you apply that principle, using the skill locations the profile's Capabilities section describes.

**Run mode.** On Kimi neither frontmatter background field is recognized; the caller's `run_in_background` governs and defaults to false. Callers pass `true` outside Goal and Tower modes per the Kimi profile.
