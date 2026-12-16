# Check DESIGN.md compatibility with Google's tools

Research report for issue `01-check-design-md-compatibility` in the ibelick-skills-survey effort. Date: 2026-12-16. Branch: `research/ibelick-design-md`, based on `gfunc/skills` at `0f784a18162b18948cd185011feb6ed3c083916c`.

## Question and verdict

Which parts of ibelick's `create-design-md` procedure work with the Google DESIGN.md format that design-craft already ships and the current `@google/design.md` CLI?

**Verdict: compatible.** All four CLI touchpoints in ibelick's procedure (`spec`, `lint`, `export`, `diff`) exist and behave as his procedure expects at `@google/design.md` 0.5.0, the npm latest published 2026-12-10. The vendored pinned spec is byte-identical to the spec shipped inside the 0.5.0 package. Two findings change how the checks should run, detailed below: a successful exit does not imply populated export content (test-pinned upstream behavior, plus warning-only parse failures), and the theme-mode check resolves to ibelick's documented fallback branch because no released version supports `themes` or `default-theme`.

## Pins and identities

| Artifact | Identity |
|---|---|
| ibelick procedure | `skills/create-design-md/SKILL.md` at `ibelick/skills` `9cbc21ecaadc099e4ba6478b051b615cbe9d066a`, a single file with no subdirectory content ([tree](https://github.com/ibelick/skills/tree/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/create-design-md), [raw](https://raw.githubusercontent.com/ibelick/skills/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/create-design-md/SKILL.md)) |
| Pinned Google format | Vendored `skills/design-craft/references/vendor/design-md-spec.upstream.md`, a byte-for-byte copy of `docs/spec.md` at `google-labs-code/design.md` `db977b3c1d1f309269f43d5d17ae828d54bd6ae3` (2026-11-18, commit "feat(spec): support and document grouped tokens across token categories (#179)", [tree](https://github.com/google-labs-code/design.md/tree/db977b3c1d1f309269f43d5d17ae828d54bd6ae3)); spec version `alpha` |
| Pinned example | Vendored `skills/design-craft/references/vendor/design-md-atmospheric-glass.upstream.md`, copy of `examples/atmospheric-glass/DESIGN.md` at the same pin |
| Published CLI | `@google/design.md` 0.5.0, npm `latest`, published 2026-12-10; published versions 0.1.0 through 0.5.0; repo `google-labs-code/design.md`; Apache-2.0; engines node >=18; bins `design.md` and `designmd` ([npm](https://www.npmjs.com/package/@google/design.md), [registry JSON](https://registry.npmjs.org/@google/design.md), [tag 0.5.0 tree](https://github.com/google-labs-code/design.md/tree/0.5.0)) |

Verified locally in the worktree this session:

- `sha256sum -c SHA256SUMS` in `skills/design-craft/references/vendor/` passes on all 13 vendored files, which confirms both pinned Google artifacts against the hashes recorded in `PROVENANCE.md`.
- The tracker's local snapshot of ibelick's skill is byte-identical to the raw file at the pinned revision (sha256 `adba4fa94a9ca0291811ac26405e8fe15c1a6375743a80971c6f895bb837eeed`).
- `diff` between the vendored spec and `docs/spec.md` at tag `0.5.0` produces zero lines. The 0.5.0 build copies `docs/spec.md` into the package (build script in [`packages/cli/package.json`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/package.json)), and the `spec` command prints that bundled file ([`commands/spec.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/spec.ts)). So an agent running ibelick's `npx @google/design.md spec` check reads exactly the vendored contract.

## Command-by-command compatibility

### `spec`

Present at 0.5.0 and routed in [`src/index.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/index.ts) alongside `lint`, `diff`, and `export`. Options `--rules`, `--rules-only`, and `--format json|markdown` ([`commands/spec.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/spec.ts)).

The theme check outcome is decisive for ibelick's procedure. His skill says to run `npx @google/design.md spec` and, if the specification supports `themes` and `default-theme`, use theme-aware token syntax; otherwise put the default-theme value under each canonical semantic token and keep alternate-theme values in a `## Themes` table. Neither `docs/spec.md` nor `src/linter/spec-config.yaml`, the declared single source of truth for the format ([`spec-config.yaml`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/spec-config.yaml)), contains a `themes` or `default-theme` key at 0.5.0. I grepped both, plus the parser, model, and exporters. The check therefore resolves to the fallback branch, exactly as ibelick's skill anticipates.

The spec does document `light` and `dark` token *groups* (the vendored pin's own headline commit added grouped tokens). The spec states groups are organizational and carry no behavior, with names such as `light` and `dark` given as examples, not reserved words. On export the v4 emitter flattens dot paths to hyphens, so `colors.light.surface` becomes `--color-light-surface` ([`tailwind/v4/handler.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/v4/handler.ts)), and the v3 JSON emitter nests groups as objects ([`tailwind/handler.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/handler.ts)). No exporter emits theme-scoped output such as per-theme variable blocks. A `## Themes` table therefore stays documentation-only, which is word for word what ibelick's skill already says about the fallback.

### `lint`

Exit contract in [`commands/lint.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/lint.ts): exit 1 when the summary contains any errors, exit 0 otherwise, exit 2 when the input cannot be read. Output is JSON by default (`findings` plus `summary`). Eleven rules run in a fixed order with fixed severities ([`linter/rules/index.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/rules/index.ts), [README rules table](https://github.com/google-labs-code/design.md/blob/0.5.0/README.md)).

Severity map relevant to ibelick's gates, from rule and model sources:

- Errors: `broken-ref`; invalid color values; invalid dimension values; units outside `px`, `em`, `rem`; scalar or empty typography entries; typography entries that mix properties with nested objects; flat/group token name collisions; duplicate token paths ([`model/handler.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/model/handler.ts)).
- Warnings: `missing-primary`, `contrast-ratio` (component color pairs below WCAG AA 4.5:1), `missing-typography`, `section-order`, `unknown-key`, `token-like-ignored`, unrecognized typography or motion properties.
- Infos: `token-summary`, `missing-sections` (only `spacing` and `rounded`, only when colors exist, suppressed by the `omitted` key per [`rules/missing-sections.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/linter/rules/missing-sections.ts)), `omitted-rules`.

Two structural facts matter for the procedure's gate. First, ibelick's shape rules are enforced at least as strongly by the CLI as by his self-rejection step: a scalar typography child such as `typography.sans: Geist` is a lint error ("expected a token object or group, got string"), and the token-name regex he mandates (`^[a-zA-Z0-9][a-zA-Z0-9-]*$` per segment) is the same pattern the v4 exporter enforces with an `INVALID_TOKEN_NAME` exit-1 error. Second, recoverable parse failures degrade to warnings: `NO_YAML_FOUND`, `YAML_PARSE_ERROR`, and `DUPLICATE_SECTION` are all marked recoverable in [`parser/handler.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/parser/handler.ts), and [`linter/lint.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/lint.ts) converts a recoverable parse failure into a single warning finding while keeping exit 0. A document with no YAML at all, malformed YAML, or the same top-level key in front matter and a code block therefore passes lint with exit 0. The spec's consumer-behavior table says duplicate top-level YAML keys are "Error; reject the file"; the parser does fail the merge, but the lint command reports the failure at warning severity. The `name` field is required by the spec schema, and no lint rule enforces it.

### `export`

Formats in the v0.5.0 source ([`commands/export.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/export.ts)): `css-tailwind`, `json-tailwind`, `tailwind` (documented alias of `json-tailwind`), `dtcg`, and `css-vars`. All three targets ibelick's procedure names exist. The README's format table omits `css-vars`; the source and the command's own description include it, a documentation lag worth knowing about but not a compatibility break.

Exit contract, stated in the source comment and pinned by upstream tests ([`commands/export-exit-code.test.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/export-exit-code.test.ts), whose case names include "exits 0 on a successful export even when the source has lint errors" and calls lint "the validation gate"): exit 0 on a successful export regardless of lint findings in the source; exit 1 on an invalid `--format` or an emitter error (`INVALID_TOKEN_NAME`, `TOKEN_NAME_COLLISION`); exit 2 when the file cannot be read.

Actual token coverage per format, from the emitter handlers and serializers:

| Category | `css-tailwind` | `json-tailwind` | `dtcg` |
|---|---|---|---|
| `colors` | `--color-*` | `theme.extend.colors`, groups nested, leaf-over-group promoted to `DEFAULT` | `color` group, `$type: color`, sRGB with separate `alpha` |
| `typography` | `--font-*`, `--text-*`, `--leading-*`, `--tracking-*`, `--font-weight-*` | `fontFamily`, `fontSize` with lineHeight/letterSpacing/fontWeight metadata | `typography` group; letterSpacing defaulted to `0px` when absent; unconvertible lineHeight omitted with a stderr warning |
| `rounded` | `--radius-*` | `borderRadius` | `rounded` group |
| `spacing` | `--spacing-*` | `spacing` | `spacing` group |
| `motion` | absent | `transitionDuration`, `transitionDelay`, `transitionTimingFunction` | absent |
| `components` | absent | absent | absent |

Serializer source: [`tailwind/v4/serialize.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/v4/serialize.ts) and [`tailwind/v4/handler.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/v4/handler.ts); [`tailwind/handler.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/handler.ts); [`dtcg/handler.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/dtcg/handler.ts). The dtcg emitter reports unrepresentable values as per-line JSON warnings on stderr while still exiting 0, for example `LINE_HEIGHT_NOT_CONVERTIBLE` when a px lineHeight has no fontSize to divide by.

Ibelick's `css-tailwind` verification families (`--color-*`, `--font-*`, `--text-*`, `--radius-*`, `--spacing-*`) are a subset of the eight families the serializer emits, so his inspection list is compatible and slightly narrower than reality. His core warning, that an export can exit successfully while categories go missing, is confirmed twice over: by the exit contract and by the empty-output case, where a document whose categories are all empty still prints `@theme { }` and exits 0 ([`tailwind/v4/serialize.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/v4/serialize.ts) returns an empty block for zero lines). A broken source compounds this: because parse failures are warnings, `export` on a document with no valid YAML still exits 0, and `json-tailwind` prints a JSON object whose families are all empty.

### `diff`

Signature matches ibelick's update flow, which runs `npx @google/design.md diff <previous-file> DESIGN.md`. The command takes two positional inputs, before then after, with `--format json|text` ([`commands/diff.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/diff.ts)). It compares token maps for `colors`, `typography`, `rounded`, `spacing`, and `components`, reports findings summaries for both sides plus a delta, and sets exit 1 when the after side has more errors or more warnings (a `regression` flag), exit 0 otherwise.

Coverage gaps for revision comparison, from the same source: `motion` tokens are not diffed at all, and neither are `version`, `name`, `description`, or prose changes (prose reaches the result only as a findings-count delta). Upstream diff tests cover the five diffed categories including components ([`commands/diff.test.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/diff.test.ts)). Ibelick's "restore any removed accepted decision" step therefore works for the five diffed categories and misses motion token changes, which need a manual review step if motion tokens are in use.

## Case checks the issue names

**Minimal documents.** The smallest front matter ibelick prescribes (`version`, `name`, `description`) parses cleanly; the parser types all three as optional strings and the CLI adds no `name`-presence rule, so lint exits 0 on it, and `missing-sections` stays silent until colors exist. The one silent-pass path found in the opposite direction: a document with no YAML at all lints exit 0 with a single warning, exports an empty theme with exit 0, and diffs as non-regressive against an equally broken before file. ibelick's pipeline as written ("every populated frontmatter category must emit") passes vacuously here because no category is populated. Source evidence: [`parser/handler.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/parser/handler.ts), [`linter/lint.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/lint.ts), [`commands/export.ts`](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/export.ts).

**Color and typography tokens.** Fully supported end to end: parse with CSS-color validation and sRGB resolution for contrast, lint errors on invalid values, export in every format. Component color pairs get WCAG AA contrast checking at warning severity. `missing-primary` and `missing-typography` are warnings, so ibelick's "at least the primary palette" requirement from the spec is guidance, not an exit-code gate.

**Alternate themes.** No `themes` or `default-theme` support anywhere in 0.5.0 (spec, schema config, parser, model, exporters). Ibelick's conditional check resolves to his fallback branch: default-theme values under canonical semantic tokens, alternate-theme values in a `## Themes` table, no parallel `-light`/`-dark` token names. The spec-sanctioned `light`/`dark` groups exist as an alternative shape, but they export as flat hyphenated CSS names (`--color-light-surface`) with no theme semantics, so adopting groups would effectively produce the parallel per-mode names his skill tells agents to avoid in flat form.

**Exports versus exits.** The issue's core distinction is real and test-pinned upstream. Exit 0 means the exporter ran, which is compatible with lint errors in the source, with empty output families, and with recoverable parse failures reported as warnings. Content claims require reading the output: per ibelick, every populated category must emit its family, and a category that genuinely cannot emit must be reported as a limitation. On 0.5.0 the genuinely-unrepresentable set is: `components` in every target, `motion` in `css-tailwind` and `dtcg`.

**Revision comparisons.** `diff` works as ibelick invokes it, exits 1 on a warnings-or-errors increase, and covers five token categories. Motion, scalar metadata, and prose are invisible to it.

## Unsupported cases at 0.5.0

1. `components` tokens are emitted by no export target; lint is their only validation surface (broken references, unknown sub-tokens, contrast pairs).
2. `motion` tokens export only through `json-tailwind`, as `transition*` keys; `css-tailwind` and `dtcg` drop them, and `diff` never sees them.
3. `themes` and `default-theme` keys are unsupported by the format and CLI; theme-aware frontmatter syntax does not exist in any released version.
4. Theme-scoped export output (per-theme variable blocks) does not exist; groups flatten to single namespaced variables.
5. `diff` ignores `motion`, `version`, `name`, `description`, and prose content.
6. The spec's "duplicate top-level YAML key: Error; reject the file" is reported by the lint command at warning severity with exit 0, because the parse failure is recoverable.
7. Lint does not enforce the spec-required `name` field.
8. The README's `export --format` table omits `css-vars`, which the source supports.
9. On Windows, the `design.md` bin name collides with the Markdown file association, and the README directs scripted use to the `designmd` alias ([README](https://github.com/google-labs-code/design.md/blob/0.5.0/README.md)); ibelick's commands use the bare `npx @google/design.md` form, which is the affected spelling.

## What I ran and what I could not run

Ran this session, with results:

- `sha256sum -c SHA256SUMS` over the vendored directory in the worktree: all 13 files OK.
- Byte comparison of the tracker's `create-design-md.md` snapshot against the raw file at pin `9cbc21e`: identical.
- Zero-line `diff` of the vendored spec against `docs/spec.md` at tag `0.5.0`: identical.
- npm registry metadata pull for `@google/design.md`: dist-tags, version list, publish timestamps, bins, engines as cited above.
- Full reads of the 0.5.0 sources this report cites: `src/index.ts`, `src/commands/{spec,lint,diff,export}.ts`, `src/linter/lint.ts`, `src/linter/parser/handler.ts`, `src/linter/model/handler.ts`, `src/linter/linter/rules/index.ts` plus the `missing-sections`, `omitted`, `section-order`, `missing-primary`, and `contrast-ratio` rules, `src/linter/tailwind/handler.ts`, `src/linter/tailwind/v4/{handler,serialize}.ts`, `src/linter/dtcg/handler.ts`, `src/linter/css-vars/serialize.ts`, `src/linter/spec-config.yaml`, `README.md`, `docs/spec.md`, and the two command test files.
- Inventory of the repo's tests at 0.5.0: 42 `*.test.ts` files covering commands, parser, model, all lint rules, and all emitters, run by `bun test` per `package.json`.

Could not run: the CLI itself. `@google/design.md` is not installed on this machine (no global install, no `npx` cache hit, no binary on PATH), and this task prohibits installs and the execution of downloaded code. No synthetic-input run under `.scratch/cli-check/` was therefore performed, and that directory remains empty. Every runtime behavior claim above is derived from reading the 0.5.0 source and is corroborated where noted by upstream test names; none comes from an executed CLI session. The vendored example (`atmospheric-glass`) was analyzed against the rules by reading, not by linting it; for instance its `padding: 0 24px` two-value shorthand is stored as a raw string by the model handler without a finding, but I did not observe an actual lint run on it.

## Recommendation on compatibility checks

Adopt ibelick's `create-design-md` procedure against `@google/design.md` 0.5.0 as is; every command it invokes exists with compatible syntax and exit behavior. Keep the vendored spec as the pinned format contract; it is byte-identical to the spec the 0.5.0 CLI prints, so the theme check is stable until Google ships `themes` support. Strengthen the validation gate at five points, all checkable with the existing commands and no new tooling:

1. After `lint`, require `summary.errors == 0` and read the warnings. Exit 0 alone is compatible with missing YAML, malformed YAML, and duplicate top-level keys, all of which surface only as warnings at 0.5.0.
2. Assert the front matter parsed and contains at least one token before export inspection. This closes the one vacuous-pass path in ibelick's current gate, where a document with no populated categories exports empty output and passes.
3. Keep ibelick's export-family inspection and run it two-sided: a populated category must emit its family, and a category known to be unrepresentable (`components` everywhere; `motion` outside `json-tailwind`) must be reported as a limitation rather than silently accepted, which his skill already instructs.
4. Pin the CLI version in the adopting workflow (an exact pin or a `^0.5.0` range decision recorded in the tracker), since the format is declared alpha and upstream warns of change. Prefer the `designmd` alias in scripted invocations for Windows portability.
5. On document updates, keep `diff <previous> DESIGN.md` and hand-review motion tokens, which the diff cannot see; treat any warnings increase as a blocking regression, which is already the CLI's own exit-1 condition.

No implementation is proposed in this report, per the issue's scope.

## Sources

Primary sources read this session, grouped by claim ownership:

- ibelick procedure: [`skills/create-design-md/SKILL.md` at `9cbc21e`](https://raw.githubusercontent.com/ibelick/skills/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/create-design-md/SKILL.md)
- Pinned format contract: vendored `skills/design-craft/references/vendor/design-md-spec.upstream.md` and `design-md-atmospheric-glass.upstream.md`, verified against `skills/design-craft/references/vendor/SHA256SUMS` and documented in `skills/design-craft/references/vendor/PROVENANCE.md`; upstream commit [db977b3](https://github.com/google-labs-code/design.md/tree/db977b3c1d1f309269f43d5d17ae828d54bd6ae3)
- Published CLI 0.5.0: [npm package](https://www.npmjs.com/package/@google/design.md), [registry metadata](https://registry.npmjs.org/@google/design.md), [tag 0.5.0](https://github.com/google-labs-code/design.md/tree/0.5.0), [README](https://github.com/google-labs-code/design.md/blob/0.5.0/README.md), [docs/spec.md](https://github.com/google-labs-code/design.md/blob/0.5.0/docs/spec.md)
- CLI command sources at 0.5.0: [index.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/index.ts), [commands/spec.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/spec.ts), [commands/lint.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/lint.ts), [commands/diff.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/diff.ts), [commands/export.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/export.ts)
- CLI internals at 0.5.0: [linter/lint.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/lint.ts), [parser/handler.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/parser/handler.ts), [model/handler.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/model/handler.ts), [rules/index.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/linter/rules/index.ts), [tailwind/v4/handler.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/v4/handler.ts), [tailwind/v4/serialize.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/v4/serialize.ts), [tailwind/handler.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/tailwind/handler.ts), [dtcg/handler.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/dtcg/handler.ts), [spec-config.yaml](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/linter/spec-config.yaml)
- Behavior pinned by upstream tests at 0.5.0: [export-exit-code.test.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/export-exit-code.test.ts), [diff.test.ts](https://github.com/google-labs-code/design.md/blob/0.5.0/packages/cli/src/commands/diff.test.ts)
