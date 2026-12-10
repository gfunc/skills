# Information architecture

This reference owns the structural decisions about an interface: what things exist, how they relate, how they are grouped and named, and how people find them. [`design-principles.md`](design-principles.md) owns craft guidance and [`design-laws.md`](design-laws.md) owns law anchors. [`ux-question-inventory.md`](ux-question-inventory.md) owns the interview dimensions, which are deliberately not structural.

## What IA is, and is not

IA is the decision about **objects, grouping, naming, and findability**. It is not layout, not visual hierarchy, and not the navigation widget.

The boundary that makes this testable: choosing a tab bar is a pattern choice. Deciding that "Orders" and "Patients" are separate objects at all is IA. A navigation pattern implements an IA decision; it is not one.

## The five questions, in order

1. **What are the objects?** (Not screens — *things*. Documents, orders, patients, tracks.)
2. **What are their attributes and relationships?**
3. **How will people look for them?** (Known-item search vs. exploratory browse vs. re-finding something they saw before — these are different behaviours needing different affordances.)
4. **What vocabulary do *they* use?** (Not your database's.)
5. **What's the primary organizing scheme?**

### Organizing schemes

- *Exact* schemes (alphabetical, chronological, geographic) — unambiguous, good for known-item lookup, useless for exploration.
- *Ambiguous* schemes (by topic, task, audience, metaphor) — support exploration, require the user to guess your model. Most product IA is ambiguous, which is why card sorting exists.
- *Hybrid* schemes fail when they mix at the same level ("Products, Support, For Teams, Pricing, 2024 Archive"). Mixing across levels is fine; mixing within one is confusing.

## Wayfinding: the three questions

Every screen must answer, without effort: **Where am I? Where can I go? How do I get back?**

The mechanisms are persistent navigation with a current-state indicator, page titles that match the link that got you there, breadcrumbs, and a Back that does what the platform Back is supposed to do.

**Never hijack Back.** On the web the browser Back must work in a single-page app. Users trust Back more than they trust your UI, and breaking it destroys that trust immediately.

## The trigger

This reference fires when the question is about objects, grouping, naming, or findability. Test the request against the five questions rather than judging whether it feels structural.

**Fires for:**

- "Should these two screens be one?"
- "How should these be grouped?"
- "What do we call this section?"
- "Users can't find X."
- "Is this a tab or a separate page?" (structure, not chrome)
- "Should this be a list of things or a set of categories?"

**Does not fire for:**

- "Where does this button go?" (layout)
- "Is this a list or a grid?" (appearance)
- "What colour is the header?" (visual)
- "How many items fit before scrolling?" (density)

## The artifact

Both a record and a candidate.

**The record** answers the five questions in the effort's `spec.md`, because the capture rule requires a decision recorded there and in `decisions.tsv`.

**The candidate** is a structure card or a single self-contained HTML file the operator picks from: screens, entry routes, organizing scheme, and the journeys that cross them. Prose alone is not pickable; a card alone is not captured.

This feeds the existing direction-comparison step. It adds no completion gate.

## No new routing column

Prototype's input-by-question table keeps its four question types. The trigger is evaluated where the prototype playbook already classifies "a flow, interaction, or information-architecture decision", and routes here.

## Credits

The five questions, the organizing-scheme rule, and the wayfinding questions are quoted from `the-vibey-project/vibey` `ui-ux-design-principles`, file `ui-ux-cognition-heuristics-and-navigation/004-3-information-architecture-and-navigation.md` at `9864f698cb6835dea8227e8b359a9f5cb66b24d3` (MIT). The trigger, the boundary, and the artifact contract are authored here. The upstream file is vendored at [`vendor/vibey-ia/004-3-information-architecture-and-navigation.upstream.md`](vendor/vibey-ia/004-3-information-architecture-and-navigation.upstream.md), so the quote is verifiable without fetching anything.
