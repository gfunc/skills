### Opening a PR

Invoked at the end of every other playbook.

**Harness profile.** Read the active profile before harness-dependent work; `profile` is absolute, or relative to `profile-root` (`plugin` means the installed plugin root), and a parent passes its child the resolved absolute path; stop the affected action if the profile is unavailable.

Work from a git worktree off trunk, and keep unrelated work out of it. Rebase into small, landable commits. Run the slop-strip skill the profile names over the diff before commit, and `/no-comments` before review.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

Stack follow-ups by base branch. Open PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, `origin pr create --status open` when Origin's CLI resolves the repository, or `glab mr create` on a GitLab remote per `../references/glab-forge.md`. Opening a PR does not start a babysit. Run the **interrogate** skill on a contested design before review. In Autopilot-stack, report `STACK-READY` with the PR's base, head, and verdict instead of merging.
