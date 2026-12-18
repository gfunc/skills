# Guide validation

A design guide is the product's usable record of its rules. This reference owns the checks a guide update passes before it replaces that usable file, and what each outcome means. [Design modeling](../SKILL.md) owns the write point that calls into it.

## The format contract

New guides use the bundled Google format. The spec is vendored at [design-md-spec](../../design-craft/references/vendor/design-md-spec.upstream.md), and the upstream skill that produces it is vendored at [create-design-md](../../design-craft/references/vendor/ibelick/create-design-md.upstream.md). Read the local copies. The binding rules:

- Only `name` is required in the frontmatter. A valid product name and one accepted prose rule are a complete first guide.
- Add `colors`, `typography`, `rounded`, `spacing`, or `components` only when a governing source already defines that named system.
- Token groups are mappings shaped to the schema, never sequences or copied source nesting.
- A sparse guide is valid. Do not invent token names to organize values the sources do not name.

An existing project that keeps its own guide format stays on its format. Validate its update against its own contract, not this one.

## Checks before replacing

Run all five checks on the updated file. Each check compares the update against the current usable guide, not against memory.

1. **Identity.** The document still names the same product.
2. **Scope.** Every rule still applies at the scope it was accepted for.
3. **Structure.** The frontmatter parses, and every token group keeps the schema's shape.
4. **References.** Every `{token}` path resolves inside the guide.
5. **Preservation.** Every earlier accepted choice is still present unless the operator or current governing evidence replaces it. Run `diff` between the previous and updated files, and read the full text alongside the token differences, including motion and alternate-theme tables.

## Tool checks

Run the bundled tooling when it is available.

```bash
npx @google/design.md lint DESIGN.md
npx @google/design.md export --format <target> DESIGN.md
npx @google/design.md diff <previous-file> DESIGN.md
```

Pick the export target from the project's stack, as the [upstream contract](../../design-craft/references/vendor/ibelick/create-design-md.upstream.md) defines it. Inspect the actual export. Every populated frontmatter category the target supports must appear in the output. Record the tool version you ran. Record any check the installed version does not support as missing, and never claim a check you did not run.

## Outcomes

| Outcome | Evidence | Consequence |
|---|---|---|
| `PASS` | All applicable checks pass, including checks of supported exported values. | Apply the update. The new file is the usable guide. |
| `PARTIAL` | Local checks pass, but a tool is unavailable, or a value has no supported representation. | Preserve the value and disclose the gap. Discussion, prototyping, and structurally valid guide updates proceed. Verify any exported value before production relies on it. |
| `FAIL` | A malformed document, a lost decision, or a missing supported export. | Keep the previous usable guide in place. Retain the accepted decision in the decision trail for correction and revalidation. |

A `PARTIAL` or `FAIL` outcome is a report, not a block on unrelated work. The guide keeps its last usable state, and the decision trail keeps the acceptance, so repairing the update never asks the operator to decide again.
