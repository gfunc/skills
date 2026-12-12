### Multi-phase or multi-PR plan

**You own the plan, not the code. The plan is a checklist an owner runs box by box and the operator audits from the evidence.** The plan is the deliverable. Do not implement.

1. When the change is one or two files with an obvious approach, skip the plan. Say so and stop.
2. Settle open questions by prototype before you write, per `playbooks/prototype.md`. Ask the operator only about a product or preference call that no run can settle.
3. **Write the plan file.** Record scope, acceptance criteria, verification policy, concurrency limits, and merge authority. List the units that can run together, their build prerequisites, and the files each may touch. Use ticket IDs for tracking. Record PR IDs, PR grouping, target branches, and landing order separately from the build graph. For [Autopilot-stack](autopilot-stack.md), name the checked inputs that release each dependent unit. For one integration PR per repository, name the owner who composes and verifies its units. Give each PR a section with checkboxes for dependencies, files, observable results, and verification (the **principle-sequence-verifiable-units** skill).
4. Tests alone are not sufficient verification. A PR is verified only when its unit, live, and perf boxes are all checked. Each live box drives the real surface with a concrete scenario and a pass predicate. The perf box names the metric, the probe, the trunk baseline measured first, and the number that fails. A PR that changes an interaction waits for the operator's review before merge.
5. Hand back the plan path and stop. Execution starts on the operator's explicit go.

**Reply:** the plan path, the PR ids with their dependencies and the review-gated set, and what stays unproven.
