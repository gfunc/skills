# Frontend craft

This reference owns the concrete checks a candidate artifact clears before it is compared, and the method for producing accessibility evidence on a rendered artifact. [`design-principles.md`](design-principles.md) owns the standards and the reasoning behind them. [`design-laws.md`](design-laws.md) owns law anchors. This file owns the checks.

A comparison spends the operator's attention. Clear the floor before you compare.

## Type

Use at most two font families on one page. [`design-principles.md`](design-principles.md) §6.1 owns the type scale, so a candidate that follows the product's own measured scale passes this floor even when the scale carries more steps than a fresh direction would. With no measured scale, hold body text to three sizes. For figures that align in a column, use `font-variant-numeric: tabular-nums` instead of adding a third family.

## When the incumbent already commits to it

The floor applies to what the candidate chooses, not to what the incumbent measured. A candidate reproducing a product's measured tokens keeps those tokens even where they break this floor, and the [design context](design-context.md) record is the reason. Record the breach rather than silently correcting a product decision.

## Motion

Name the properties you transition. `transition: all` animates properties you did not choose, including ones that trigger layout. Animate `transform`, `opacity`, or `clip-path`. Honor `prefers-reduced-motion` with a cross-fade or an instant change, never by deleting the feedback. [`design-principles.md`](design-principles.md) §6.5 owns the timing window.

## Openings

Match the opening to the page's job. A dashboard, a document, or a news page opens into its content. A page whose job is to introduce itself may lead with a hero, and a hero that splits the viewport in half is a template rather than a decision.

## Imagery

Give each image an aspect ratio that matches the container holding it. Use one image per item rather than one image reused across items. Never guess an external image URL. A URL you did not verify is a broken image in the operator's browser, and [REDLINE](../../prototype/REDLINE.md) records it as a finding.

## Accessibility evidence

Standards live in [`design-principles.md`](design-principles.md) §9. This is how you produce evidence for them, through the browser driver the active profile's UI Driver section names.

- **Read the accessibility tree, not the DOM.** A tree snapshot shows what a screen reader announces. A page of styled `<div>`s announces nothing.
- **Check that every control has an accessible name.** A tree snapshot names the control, and an empty name is the finding. An icon-only button needs a label.
- **Test for keyboard traps by tabbing.** Read focus in successive snapshots. Focus that cannot leave a region is a trap.
- **Measure rather than eyeball.** Tap targets and contrast come from evaluated snippets, not from a screenshot.
- **Filter a Lighthouse report to its failing audits.** Reading the whole file buries the failures.

## Credits

Type restraint, transition-property discipline, opening selection, and the imagery rules adapt [`gemini-frontend-design`](https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design) from `google-gemini/demolab` (Apache-2.0). The accessibility evidence method adapts [`a11y-debugging`](https://github.com/ChromeDevTools/chrome-devtools-mcp/tree/main/skills/a11y-debugging) from `ChromeDevTools/chrome-devtools-mcp` (Apache-2.0). The guidance is paraphrased and no upstream text is reproduced.

The upstream sources are vendored at [`vendor/gemini-frontend-design.upstream.md`](vendor/gemini-frontend-design.upstream.md), [`vendor/a11y-debugging/SKILL.upstream.md`](vendor/a11y-debugging/SKILL.upstream.md), and [`vendor/a11y-debugging/references/a11y-snippets.upstream.md`](vendor/a11y-debugging/references/a11y-snippets.upstream.md), with the pinned revisions in [`vendor/PROVENANCE.md`](vendor/PROVENANCE.md). Read the local copies; do not fetch the upstream URLs.
