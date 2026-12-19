# Frontend craft

This reference owns the concrete checks a candidate artifact clears before it is compared, and the method for producing accessibility evidence on a rendered artifact. [`design-principles.md`](design-principles.md) owns the standards and the reasoning behind them. [`design-laws.md`](design-laws.md) owns law anchors. [`slop-tells.md`](slop-tells.md) owns the generated-looks list, [`motion-craft.md`](motion-craft.md) owns transition decisions, and [`motion-performance.md`](motion-performance.md) owns animation performance diagnosis. This file owns the checks.

A comparison spends the operator's attention. Clear the floor before you compare.

## Type

Use at most two font families on one page. [`design-principles.md`](design-principles.md) §6.1 owns the type scale, so a candidate that follows the product's own measured scale passes this floor even when the scale carries more steps than a fresh direction would. With no measured scale, hold body text to three sizes. For figures that align in a column, use `font-variant-numeric: tabular-nums` instead of adding a third family.

## When the incumbent already commits to it

The floor applies to what the candidate chooses, not to what the incumbent measured. A candidate reproducing a product's measured tokens keeps those tokens even where they break this floor, and the [design context](design-context.md) record is the reason. Record the breach rather than silently correcting a product decision. The accessibility floor below is the exception: its requirements hold across products.

## Baseline defaults

Apply these defaults when the product's guides and components do not already name the choice. A measured product value overrides a default. Prefer the project's components, framework, and conventions; a preference for one library stack alone cannot establish a defect. Adapted from [baseline-ui](vendor/ibelick/baseline-ui.upstream.md) at the pinned revision.

- Give controls with keyboard or focus behavior the project's accessible primitives. Build the behavior by hand only when no primitive fits.
- Put a destructive or irreversible action behind a cancelable confirmation or an undo path.
- Show an error next to the action that produced it, and keep the entered value available for correction.
- Leave paste enabled in every text field.
- Render loading states as structural skeletons, not as a bare spinner.
- Keep interaction feedback at or under 200 ms. [§6.5](design-principles.md#65-motion) owns the timing window.
- Align figures in a column with `font-variant-numeric: tabular-nums`.
- Give an empty state one clear next action and offer it.
- Use dynamic viewport units for full-height surfaces, and respect safe-area insets on fixed elements.
- Hold each view to one accent color unless the product's palette names more.

## Accessibility floor

These checks are mandatory on every product, including products whose measured tokens would otherwise pass unchanged. [`design-principles.md`](design-principles.md) §9 owns the standards. Adapted from [fixing-accessibility](vendor/ibelick/fixing-accessibility.upstream.md) at the pinned revision. The [accessibility evidence](#accessibility-evidence) section owns how to produce evidence for them.

- Every interactive control has an accessible name. Icon-only controls carry a label, and decorative graphics are hidden from the accessibility tree.
- Keyboard reaches every interactive element in a logical order, focus stays visible, and Escape closes dialogs and overlays.
- A modal traps focus deliberately while open, sets initial focus inside, and restores focus to the trigger on close.
- Native elements come before ARIA. Add ARIA only when semantics cannot express the behavior, and a used role carries its required attributes.
- Every input has a persistent associated label. Link errors with `aria-describedby` and `aria-invalid`, and associate helper text.
- Announce critical errors with a live region, and loading states with status text or `aria-busy`. A toast is never the only carrier of critical information.
- Text, icons, and UI components meet the contrast ratios in §9.3. State never rides on color alone, and a removed focus outline is replaced with a visible one.
- Targets meet the §4.2 minimums, and adjacent targets keep separation.
- Motion honors `prefers-reduced-motion`, and hover has a keyboard or focus equivalent.
- Alt text states purpose rather than appearance.

## Motion

Name the properties you transition. `transition: all` animates properties you did not choose, including ones that trigger layout. Animate `transform`, `opacity`, or `clip-path`. Honor `prefers-reduced-motion` with a cross-fade or an instant change, never by deleting the feedback. [`design-principles.md`](design-principles.md) §6.5 owns the timing window. [`motion-craft.md`](motion-craft.md) owns whether a transition runs at all, its origin, and its behaviour when reversed.

## Generated looks

A page assembled from defaults reads as generated before it reads as wrong. Check the candidate against [`slop-tells.md`](slop-tells.md): a card grid as the page structure, a label above every heading, gradient text, the same fade-up on every section, stock copy. A cluster is the finding. One tell the brief asked for, or the product's design context already commits to, is a decision and stays.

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

Type restraint, transition-property discipline, opening selection, and the imagery rules adapt [`gemini-frontend-design`](https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design) from `google-gemini/demolab` (Apache-2.0). The accessibility evidence method adapts [`a11y-debugging`](https://github.com/ChromeDevTools/chrome-devtools-mcp/tree/main/skills/a11y-debugging) from `ChromeDevTools/chrome-devtools-mcp` (Apache-2.0). The guidance is paraphrased and no upstream text is reproduced. The generated-looks check points at [`slop-tells.md`](slop-tells.md), which carries its own credits.

The upstream sources are vendored at [`vendor/gemini-frontend-design.upstream.md`](vendor/gemini-frontend-design.upstream.md), [`vendor/a11y-debugging/SKILL.upstream.md`](vendor/a11y-debugging/SKILL.upstream.md), and [`vendor/a11y-debugging/references/a11y-snippets.upstream.md`](vendor/a11y-debugging/references/a11y-snippets.upstream.md), with the pinned revisions in [`vendor/PROVENANCE.md`](vendor/PROVENANCE.md). Read the local copies; do not fetch the upstream URLs.
