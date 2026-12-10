# UX question sketching

This reference owns the sketch contract for a visual question. [`ux-question-inventory.md`](ux-question-inventory.md) owns which dimensions an interview covers, and [`frontend-craft.md`](frontend-craft.md) owns the floor a candidate clears before comparison.

## Why this exists

A visual question needs something the operator can open. The rule lives in `skills/prototype/SKILL.md` and the prototype playbook, so a wayfinder grilling ticket had no route to it. This file is that route.

It is a reference, not a mechanism. It adds no interview engine and no completion gate.

## The trigger

Per question, ask whether the operator would understand it better by seeing it.

**Sketch for:** layout, hierarchy, and options that look different.

**Keep as text:** scope, tradeoffs, and conceptual choices.

A UI topic is not automatically visual. "What should the empty state say" is a text question. "How should these three states be arranged" is not.

## The artifact

Cheap sketches only:

- A PNG, or a single self-contained HTML file the operator opens.
- Candidates side by side, each labelled.
- No runnable build, no incumbent grounding, no completion gate.

A full prototype is what a `wayfinder:prototype` ticket already is. Using one here would defeat the purpose, which is a cheap decision.

## Where it lives

`.scratch/<effort>/prototype/<slug>/`, linked from the ticket. Never `/tmp`.

The ticket-resolution step names this file by path, because a reader of the wayfinder skill alone will not see it.

## How to reach it

A wayfinder grilling ticket reads this file when its question is visual. A prototype run does not need it, because `skills/prototype/SKILL.md` already carries the rule.

## What this does not do

It does not decide which questions are asked. That is [`ux-question-inventory.md`](ux-question-inventory.md). It does not audit a rendered artifact. That is [`frontend-craft.md`](frontend-craft.md).
