# UX question inventory

This reference owns the UX dimensions an interview covers. [`design-principles.md`](design-principles.md) owns the craft guidance each dimension keys to, and [`design-laws.md`](design-laws.md) owns the law anchors. [`information-architecture.md`](information-architecture.md) owns the structural questions, which are deliberately not a dimension here.

## Why this exists

An interview asks only for "the missing product decisions the template needs", and no section of the `to-spec` template covers UX. So a UX question reaches the operator only when the incumbent source happens to expose it. This file enumerates the dimensions so they are asked rather than derived.

## The shape is incumbent-checked

Run the inventory against the incumbent first. Report each dimension as **settled from source** or **needs you**. An item the source answers is reported, not asked, which is what keeps the interview short.

A dimension the source cannot answer is **asked and marked as an assumption** the artifact carries until the operator answers. Never skip it silently.

Each dimension keys to a section that already owns the rule, so this file points rather than restates.

| Dimension | Keys to |
|---|---|
| Primary action and its hierarchy | [`§6.3`](design-principles.md#63-space-elevation-and-depth), [`#salience`](design-laws.md#salience) |
| Density and information per screen | [`§5.5`](design-principles.md#55-density-and-platform-expectations), [`#load`](design-laws.md#load) |
| The five surface states | [`§4.6.1`](design-principles.md#461-surface-states) |
| Behaviour at 390px | [`§5.2`](design-principles.md#52-responsive-vs-adaptive-and-the-modern-toolkit), [`§5.3`](design-principles.md#53-tablet--the-form-factor-everyone-under-designs) |
| Empty-state copy and next action | [`§4.6.1`](design-principles.md#461-surface-states) Empty row |
| Content and terminology | content locks in [`design-context.md`](design-context.md) |
| Motion and feedback | [`§6.5`](design-principles.md#65-motion), [`§4.6`](design-principles.md#46-feedback-and-state) |
| Accessibility floor | [`§9.4`](design-principles.md#94-the-practical-checklist) |

## Not every question is visual

A UI topic is not automatically visual. Layout, hierarchy, and options that look different go with a sketch the operator opens. Scope, tradeoff, and conceptual choices stay text. "What should the empty state say" is a text question; "how should these three states be arranged" is not.

The sketch contract is owned by [`ux-question-sketching.md`](ux-question-sketching.md).

## Not a dimension here

The information-architecture questions are not a ninth dimension. They have their own trigger keyed on five questions, so they fire only when the request is about objects, grouping, naming, or findability. Forcing them into every interview would ask about objects on a color question.

## Credits

The incumbent-checked shape and the "ask only what is missing" constraint come from the pack's own prototype interview contract. The eight dimensions key to sections of [`design-principles.md`](design-principles.md), adapted from the-vibey-project/vibey `ui-ux-design-principles` (MIT).
