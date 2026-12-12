### Autopilot-stack

Run [Autopilot-full](autopilot-full.md) with the exceptions below. The operator lands the PRs. Never merge or arm auto-merge. Name this file in any audit tick the active profile permits.

1. **Stack by dependency.** In place of Autopilot-full step 3, start independent PRs from trunk and target trunk. If B and C need only A, start both owners on A and target A with both PRs. Chain independent PRs within one repository only when the operator explicitly requests it. Review order alone never delays a build.
2. **Separate build inputs from the PR base.** Start each unit as soon as its checked prerequisites and a worker slot are available. For a dependency in another repository, pin the checked artifact and revision. When D needs both B and C, build against a checked combination. If the approved target lacks either change, hold D's PR until that target contains both. Report the missing input and continue independent work.
3. **Keep one writer per branch.** Under Autopilot-full step 2's lease rules, each PR owner rebases and retargets only its own PR. For stacked PRs, rebase onto the parent branch instead of trunk. When a parent moves, the root schedules updates for its descendants in dependency order and verifies each resulting base, head, and diff.
4. **Stop at verified.** This replaces Autopilot-full step 5 and all owner merge instructions. Apply [Shipping's patch-id rule](shipping.md) to each verdict and require green CI on every new head. Report `STACK-READY` per [Opening a PR](opening-a-pr.md) only for verified PRs. After handoff, nobody pushes or retargets without the operator's go.

**Reply:** list each PR with its base, head, verdict, and evidence. Identify any units still waiting for a delivery base.
