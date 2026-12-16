# Check DESIGN.md compatibility with Google's tools

The Google specification in `gfunc/skills` matches both copies in the published `@google/design.md` 0.5.0 package byte for byte. The CLI exposes all four commands that ibelick uses. An agent still needs to check what the tool parsed, which values reached the export, and which accepted decisions survived the edit.

## Sources and method

- The [surveyed ibelick procedure](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/create-design-md/SKILL.md) separates a product's governing source from a reconstruction based on a public URL. Its sections on evidence, token shape, and validation define the comparison.
- The baseline is [gfunc/skills at 0f784a1](https://github.com/gfunc/skills/tree/0f784a18162b18948cd185011feb6ed3c083916c). The [vendored Google specification](../skills/design-craft/references/vendor/design-md-spec.upstream.md) and [Atmospheric Glass example](../skills/design-craft/references/vendor/design-md-atmospheric-glass.upstream.md) come from revision `db977b3c1d1f309269f43d5d17ae828d54bd6ae3`. [Provenance](../skills/design-craft/references/vendor/PROVENANCE.md) records the pin. The vendor checksum check passed for all 13 entries.
- The survey checked [the npm registry record for 0.5.0](https://registry.npmjs.org/@google%2fdesign.md/0.5.0). The package requires Node 18 or later and exposes `designmd` and `design.md`. The coordinator verified the tarball against its registry integrity digest, then read `package/dist/spec.md` and `package/dist/linter/spec.md` in memory. Both and the vendored spec have SHA-256 `8cb9671805be22b27ab12e4613312682716115fd40d6b17b5152dc11e9c99f7a`.
- The [command registry](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/index.ts) exposes `spec`, `lint`, `export`, and `diff`. This report traces those commands at the `0.5.0` tag. The CLI was unavailable on the local path. No CLI session or upstream test suite ran. The commands and example outcomes below describe source behavior, not a live verification run.

## What each command establishes

### Format and alternate themes

The [spec command](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/spec.ts) exposes the format and optionally its active rules. [The pinned format](../skills/design-craft/references/vendor/design-md-spec.upstream.md) allows YAML front matter and fenced YAML sections. A top-level key can appear only once across the blocks.

The [schema configuration](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/spec-config.yaml) and pinned specification do not define `themes` and `default-theme` as mode selectors. They permit groups such as `light` and `dark`. Group names organize values. They do not activate a theme. For example, the [Tailwind v4 exporter](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/v4/handler.ts) flattens a nested color into a hyphenated name.

[The ibelick procedure](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/create-design-md/SKILL.md#L97-L121) takes the fallback in this case. It writes default values under canonical names and exact alternate values in a Markdown Themes table. Those rows document the alternate theme. The agent must inspect them separately from generated CSS. This is a choice in the procedure, not a requirement to rewrite an existing product's valid grouped tokens.

### Lint and document shape

[lint](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/lint.ts) sets exit code 1 when the report contains errors, 0 otherwise, and 2 for file read errors. The [active rule list](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/linter/rules/index.ts) includes references, contrast, section order, and missing typography. The [model builder](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/model/handler.ts) also detects invalid token shapes. For instance, `typography.sans` needs a mapping of properties such as `fontFamily`. A font name alone is the wrong shape.

A successful exit can hide an unreadable token set. The [parser](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/parser/handler.ts#L112-L185) treats missing YAML, YAML parse errors, and repeated top-level sections across YAML blocks as recoverable. The [linter](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/lint.ts#L75-L124) can return a warning and an empty model. With no other errors the command exits 0. This is weaker than the format's instruction to reject duplicate top-level keys.

A minimal first document is a separate case. [Ibelick's minimum](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/create-design-md/SKILL.md#L157-L204) identifies the product by name and adds token categories when evidence supports them. A product rule about which task comes first can exist before any color or size has been agreed. Distinguish a document with intentionally absent tokens from a parse failure that discarded tokens. Requiring an invented color to pass an export check would undermine the evidence rule.

### Export and missing values

The [export command](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/export.ts) can exit 0 despite lint findings. [Google tests this behavior explicitly](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/export-exit-code.test.ts#L27-L55). A file read error or emitter failure has a separate exit status. The [CSS serializer](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/v4/serialize.ts#L18-L45) can produce an empty `@theme` block.

The [validation procedure](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/create-design-md/SKILL.md#L218-L242) calls for inspecting actual output. The three target formats it selects have different coverage:

| Target | Colors, typography, shape and spacing | Motion | Components |
|---|---|---|---|
| [Tailwind v4 CSS](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/v4/handler.ts) | `--color-*`, `--font-*`, `--text-*`, `--radius-*`, `--spacing-*` and additional type properties when present | Omitted | Omitted |
| [Tailwind v3 JSON](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/handler.ts) | `theme.extend` entries for colors, font families and sizes, border radius and spacing | Transition duration, delay, and timing functions | Omitted |
| [Design Tokens Community Group format](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/dtcg/handler.ts) | Color, typography, rounded, and spacing groups. A line height that cannot be converted can generate a warning and be omitted. | Omitted | Omitted |

An extra [CSS variables target](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/css-vars/handler.ts) emits colors, spacing, and rounded values. It is not the same as `css-tailwind`. A check for typography needs the appropriate target. Review standard error as well as standard output when the emitter can omit an individual value.

### Revision comparisons

[diff](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/diff.ts#L55-L87) compares colors, typography, rounded values, spacing, and components. An increase in the warning count or error count sets its regression flag. The [comparison tests](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/diff.test.ts) provide examples. An unchanged count cannot establish that every accepted decision survived.

The token comparison omits motion, metadata, and prose. Removing a sentence about compact admin tables or changing a row in the alternate-theme table can escape it. Review the ordinary text diff alongside the token diff.

## Recommendations for the operator's decision

1. Use the packaged Google format as the reference for the studied version. Record the CLI version with each validation result.
2. Check the parsed document and product identity. Treat a lost token set and an intentionally sparse first document differently. Read warnings about parse failures even if `lint` exits 0.
3. For each declared token category, inspect the supported output and flag missing entries. Report unsupported categories separately. Keep the approved values in `DESIGN.md`.
4. On updates, compare both the token changes and the document text. Preserve existing accepted choices unless the current decision replaces them.
5. Before relying on the CLI in a delivery check, test a valid sparse document, malformed YAML, alternate themes, a missing export, and a prose-only edit against the selected version. The source review establishes why these cases matter.
