# Product audit

This reference owns the read-only audit of one existing product journey. [Design modeling](../../design-modeling/SKILL.md) owns the product's rules. [Frontend craft](../../design-craft/references/frontend-craft.md) owns rendered accessibility checks. [REDLINE](../../prototype/REDLINE.md) still compares rendered alternatives.

## Keep the audit read-only

Audit only the requested journey. Use the matching effort when one exists. Record the source revision, route, audience, observations, rule citations, traces, captures, and report in that effort.

Write only audit records in the effort during the review. Leave product source and design guides unchanged. The audit never edits product source and never writes a second plan.

## Trace the journey

1. Start with the running product. Drive the requested journey before judging a candidate finding.
2. Trace the route through the components, variants, themes, and resolved values that the journey uses.
3. Read the governing guides and accepted decisions. Look for accepted exceptions and counterexamples before applying a rule.
4. Check the rendered states and viewports that the journey uses. Include keyboard, pointer, and other relevant inputs.
5. Apply the checks that fit the journey. Use [frontend craft](../../design-craft/references/frontend-craft.md) for accessibility, [motion performance](../../design-craft/references/motion-performance.md) for animation delay, and [metadata](../../design-craft/references/metadata.md) for page metadata and sharing previews.

Keep the complete evidence with the effort. The conversation can summarize it, but the stored evidence must support every reported claim.

## Apply the evidence gate

A verified finding needs all of this evidence.

- An applicable rule or a direct contradiction. Cite the source and its scope.
- Evidence of the effect on the journey. State the viewport, input, and state when they matter.
- A specific correction. Name the owner, component, variant, or token that should change when the evidence identifies it.

Source evidence can establish where a value came from. A claim about rendered behavior needs a drive of the running product. A discoverability claim needs evidence from representative users. Label every other claim as a hypothesis.

Try to falsify each candidate against the traced path, accepted exceptions, and counterexamples. Remove a candidate when its rule does not apply or its evidence does not establish the effect. Record an open design question when the evidence supports several valid corrections.

Group symptoms that have one cause into one finding. List every affected instance in that finding.

## Report the audit

Use these sections in the conversation and the stored report.

1. **Observations.** Record facts about the current product without calling them defects.
2. **Verified findings.** Group findings by cause. For each finding, give the rule or contradiction, journey impact, correction, evidence, and every affected instance.
3. **Open design questions.** Report every unresolved choice and the evidence that bears on it.
4. **Improvement opportunities.** Rank candidates by user impact, reach, confidence, and correction cost. Present at most three.
5. **Evidence index.** Link the traces, captures, measurements, source citations, and user evidence kept in the effort.

Report every verified mandatory violation and every open design question. No limit applies to those sections. Keep optional candidates outside the shortlist in the complete evidence.

A review can return zero findings. State `No verified findings.` when no candidate meets the evidence gate. Do not invent optional work for a clean page.

## Hand accepted changes to the existing spec

The operator chooses optional work and settles competing remedies. Record each accepted change in the effort with these fields.

- The journey and the problem.
- The evidence and the governing choice.
- The correction.
- The components and tokens to reuse.
- The behavior to preserve.
- The observable acceptance criteria.

The operator then invokes `/to-spec` to review and confirm the update to the existing spec in the same effort. The audit does not invoke `/to-spec`, create another plan, or start implementation.

## Credits

The audit method adapts `improve-ui` from `ibelick/skills` at the pinned revision. The guidance is paraphrased, and no upstream text is reproduced. The upstream study is vendored at [`improve-ui.upstream.md`](../../design-craft/references/vendor/ibelick/improve-ui.upstream.md), with its revision and hash in [`PROVENANCE.md`](../../design-craft/references/vendor/PROVENANCE.md).
