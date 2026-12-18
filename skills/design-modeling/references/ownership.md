# Ownership

Which guide owns a value decides where an edit lands and what a correction can touch. This reference owns ownership resolution, disputed values, and the shared read-only snapshot. [Design modeling](../SKILL.md) owns the read and write points that call into it.

## Resolution order

Trace the product, the route, the theme, the components, and the applicable guides. A value resolves to the first record that governs it:

1. An accepted local exception in the product's own guide.
2. A shared rule in a guide the product inherits, including one reached through a `DESIGN-MAP.md`.
3. A documented craft default the product has adopted from [design-craft](../../design-craft/SKILL.md).

Read governing documents directly. Apply the shared defaults first, then the accepted local exceptions on top. A rule defined once stays shared; a product that genuinely differs records a local exception in its own guide instead of a second copy of the rule.

## Name the source and the edit owner

For every value you apply or propose, say which source supplies it and which guide an edit to it belongs in. A local correction edits the local guide. A correction to a shared rule edits the shared source and reaches every product that inherits it. Naming both keeps a local correction from silently changing another product.

A feature exception belongs in the feature spec. It never enters a product guide and never overrides a rule beyond the feature's scope.

## Disputed ownership

Two governing records claim the same value with different answers, and no inheritance order settles it. Isolate the dispute.

- Withhold only the affected product's values. Other products proceed on their own guides.
- Name the competing sources and what each one governs.
- Collect the finding for one review with the operator. The operator resolves the dispute, or established governing guidance supersedes an accepted rule. Record the reason with the resolution.
- Anything else keeps the existing accepted value in place.

## Parallel review

When several reviewers need one common view, generate a disposable, read-only snapshot instead of sharing writable guide access.

- Each value in the snapshot names its source and its edit owner.
- Before reuse, check map membership, candidate guides, and source contents. Regenerate the snapshot after any of them changes.
- Label a disconnected view with the revision it represents, so a reviewer never mistakes it for current rules.
- Validate references within each guide's permitted directory tree. Validate inheritance across guides separately. A reference that is valid inside one guide can still cross an inheritance boundary that does not allow it.
