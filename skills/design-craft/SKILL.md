---
name: design-craft
description: "Design guidance for interfaces: design principles, design laws, design-system extraction, a craft floor for candidates, a list of generated-UI tells with their replacements, motion decisions, a UX question inventory, and an information-architecture method. Use when applying design guidance to an interface, checking a UI against design laws, deciding whether and how a transition animates, spotting card grids, eyebrow labels, or stock copy a generated page falls into, deriving a design system from source, asking which UX questions a prototype interview should cover, or deciding what objects an interface has and how they are grouped."
---

# Design craft

Design guidance the whole pack can reach. This skill is a **reference router**: it names the references and the branch that reaches each, and does nothing else. It adds no completion gate and no routing table. `skills/prototype/SKILL.md` owns the single gate, and its input-by-question table is the discriminator for prototype work.

Read the reference your branch needs. Do not read all of them.

## References

| Reference | Reach it when |
|---|---|
| [design-principles](references/design-principles.md) | You need craft guidance: input and interaction, layout, visual design, accessibility, anti-patterns, or a contested question. |
| [design-laws](references/design-laws.md) | You are citing a law anchor in a finding, a row, or a design argument, or resolving a conflict between sources. |
| [design-context](references/design-context.md) | An existing product, brand package, or measured reference supplies constraints, and you need their provenance, or the brief names a gallery, a published `DESIGN.md`, or a prompt library and you need to know what it can bind. |
| [design-system-extraction](references/design-system-extraction.md) | You are deriving a design context from a codebase or a rendered page. |
| [frontend-craft](references/frontend-craft.md) | A candidate artifact needs the floor cleared before comparison, the baseline defaults applied, or you need accessibility evidence from a rendered artifact. |
| [slop-tells](references/slop-tells.md) | A candidate reads as generated: card grids, eyebrow labels, gradient text, stock copy, the same fade on every section. Each tell carries its replacement. |
| [motion-craft](references/motion-craft.md) | You are deciding whether a transition runs, its duration and origin, how it behaves when reversed, or how a streaming, waiting, or agent surface shows state. |
| [motion-performance](references/motion-performance.md) | An animation stutters, an interaction feels slow, or you need trace evidence before attributing rendering delay or claiming a speedup. |
| [metadata](references/metadata.md) | A page needs title, language, indexing, or sharing-preview checks appropriate to its audience and journey. |
| [ux-question-inventory](references/ux-question-inventory.md) | You are running a UX interview and need to know which dimensions to cover. |
| [ux-question-sketching](references/ux-question-sketching.md) | A question is visual and the operator would understand it better by seeing it. |
| [information-architecture](references/information-architecture.md) | The question is about objects, grouping, naming, or findability. |

Each reference owns its own subject. On a conflict between sources, follow the authority ladder in [design-laws](references/design-laws.md#authority).

## The two question routers

Two references decide whether a question belongs to them. Neither is a default.

**The UX inventory** runs against the incumbent and reports each dimension as settled from source or needing the operator. It is incumbent-checked: an item the source answers is reported, not asked.

**The IA method** fires when the question is about what things exist, how they relate, how they are grouped and named, or how people find them. It stays quiet on layout, appearance, and density. Its trigger keys on five questions, so test the request against them rather than judging whether it feels structural.

## Vendored sources

`references/vendor/` holds unmodified copies of the upstream documents these references cite, at pinned revisions, with a `SHA256SUMS` and a `PROVENANCE.md` naming each source, path, revision, and hash. Read the local copies. Do not fetch the upstream URLs.

## What this skill does not do

It does not build artifacts, own a completion gate, or route prototype work. A prototype run reaches these references through `skills/prototype/SKILL.md`.
