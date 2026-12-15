### Blueprint

**You own the design. Produce the review packet. Do not implement.**

1. Read the confirmed spec and its acceptance criteria from `<spec path or issue URL>`, or from the current conversation when it carries the confirmed spec. Do not rewrite the spec.
2. Run `figure-it-out` Phase A and Phase B as the design workflow, stopping before its execution phases. Phase A frames the definition of done, scope, and rigor. Phase B runs the architecture gate before splitting units:
   - Invoke `architect` for shared interfaces or data ownership, cross-module boundaries, cross-repository contracts, migrations, schema or API changes, and expensive-to-reverse decisions.
   - Invoke `arena` inside `architect` for a large or contested design with multiple materially different shapes or high reversal cost.
   - Skip `architect` only for mechanical work with a concrete shape, and record the skip reason.
   - Independent design or preparation work may run in parallel when seams are disjoint. Keep shared contracts and shared files single-owner.
3. Write the design doc in the effort tree beside the plan at `design.md`. Cover problem framing, scope, actors and flows, behavior and UX decisions, alternatives considered, and open questions.
4. Write the technical solution doc in the effort tree beside the plan at `tech-solution.md`. Cover architecture, shared data shapes, types and signatures, module boundaries, migration or compatibility decisions, risks and tradeoffs, and the verification strategy. Include the `architect` and `arena` outcomes and skipped-gate reasons.
5. Run the `multi-phase-plan` playbook (`playbooks/multi-phase-plan.md`) to write the implementation plan from the settled design. Link the design doc and technical solution doc from the plan.
6. Present the design doc, technical solution doc, and implementation plan together as one review packet. Stop and wait for explicit operator approval. Do not implement and do not start `autopilot-stack` or `autopilot-full` before approval.

**Reply:** paths to the design doc, technical solution doc, and implementation plan, the architecture and arena decisions, and the open questions.
