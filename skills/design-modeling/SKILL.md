---
name: design-modeling
description: "Record and apply a product's design rules. Use when design work needs the governing rules, when extracting candidate rules from governing sources, when resolving which guide owns a value, when recording an accepted rule in DESIGN.md, or when validating a guide update."
---

# Design modeling

A product's reusable design rules live in a design guide, usually `DESIGN.md` at the product's root. This skill owns that record. It decides what belongs in the guide, which guide governs a value, and whether an update is safe to apply. Craft guidance lives in [design-craft](../design-craft/SKILL.md). The craft references say how work should look. This skill says what governs it.

## Read the governing guides first

Design work starts from the record, not from questions. Find the guides before asking anything.

- One product, one guide. Read `DESIGN.md` at the product's root when it exists.
- Several products sharing components. Look for a root `DESIGN-MAP.md` that names which guides govern which products. Create a map only when guides need coordination. A single guide never needs one.
- An existing project keeps its own format. Read the guide it already has and treat its rules as accepted. Adopting the bundled format is a separate operator decision, never a side effect of a rule edit.

Read the applicable guides directly by default. A [read-only snapshot](references/ownership.md#parallel-review) replaces direct reads only when several reviewers need one shared view.

Then apply the [design context](../design-craft/references/design-context.md) provenance rules to decide what binds. A value from a governing guide is `measured`, with the guide as its source pointer. Ask only about choices the guides, the sources, and the evidence leave open. A settled decision is re-asked only when evidence conflicts with it or the requested scope changes.

## Extract candidates from sources, not from impressions

A rule enters the guide from a governing source. The bundled upstream contract at [create-design-md](../design-craft/references/vendor/ibelick/create-design-md.upstream.md) defines the evidence pipeline and the format. Follow it.

For each candidate, record role, value, source, scope, recurrence, and confidence. Keep the three kinds apart:

- **Measured** behavior or values come from a governing source or a rendered check.
- **Inferred** choices are patterns the evidence suggests the product intends. They stay proposals.
- **Accepted** rules carry the operator's approval with its scope.

Observed styling, a copied pattern, or an external reference becomes a rule only when the operator accepts it at a named scope. Until then it is a proposal recorded in the effort, never a guide edit.

## Record an accepted rule immediately

Approval is the write point. When the operator accepts a rule, record it before any other work.

- Name the scope in the acceptance: one feature, one product, or several products.
- A feature-scoped choice belongs in the feature spec. It never enters a product guide.
- A product-scoped rule goes to the guide that owns the product. When several products share one rule, the owning guide is the shared source, and a product that needs different behavior records a local exception in its own guide. See [ownership](references/ownership.md).
- Start a new guide in the bundled Google format. A valid product name and one accepted prose rule are enough. See [guide validation](references/guide-validation.md).

## Validate before replacing a usable guide

Every guide update passes [guide validation](references/guide-validation.md) before it replaces the usable file. A `FAIL` keeps the previous guide. The accepted decision stays in the decision trail for repair and revalidation, so a failed update never repeats the decision.

## Report

Name the guide that governs each value, the source of every recorded value, and the checks that passed, failed, or ran only in part. Name any value withheld for a [disputed ownership](references/ownership.md#disputed-ownership) and the sources competing for it.
