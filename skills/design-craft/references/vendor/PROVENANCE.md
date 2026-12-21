# Vendored upstream design docs

Copies of the upstream documents that the pack's design references and the [product audit](../../../wayfinder/references/product-audit.md) cite. An agent reads these from the repo and never fetches them from the internet.

Most files here are byte-for-byte copies of the upstream path at the pinned revision. Three carry link-target edits, listed under **Modified files**. Verify what is in the repo with:

```bash
cd skills/design-craft/references/vendor && sha256sum -c SHA256SUMS
```

`SHA256SUMS` uses paths relative to that directory, so run it from there. From the repository root, `sha256sum -c skills/design-craft/references/vendor/SHA256SUMS` fails on every entry.

The Apache-2.0 license text is in [`LICENSE-Apache-2.0.txt`](../../../../LICENSE-Apache-2.0.txt) at the repository root. The MIT sources (`the-vibey-project/vibey` and `ibelick/skills`) are covered by the repository root `LICENSE` notice, and `skills/extract-taste/LICENSE` carries the `ibelick/skills` copy for that skill. None of the upstream repositories carries a `NOTICE` file, so there is no upstream notice to retain. The three modified files are marked below, which is what Apache-2.0 §4(b) requires of a changed copy.

## Layout

Each file keeps its upstream path under its source's directory, and every filename gains an `.upstream.md` suffix. Eleven of these files are named `SKILL.md` upstream. Under `skills/`, a file named `SKILL.md` is a pack skill: the validator requires its frontmatter and a harness lists it as invocable. The suffix keeps them reference material.

## Sources

| Source | License | Revision |
|---|---|---|
| [`google-labs-code/stitch-skills`](https://github.com/google-labs-code/stitch-skills) | Apache-2.0 | `7a82e1be1659aa5c1f3d99fdb5b4b34f4664e71a` |
| [`google-gemini/demolab`](https://github.com/google-gemini/demolab) | Apache-2.0 | `6a5e364114af46a31afd64f833a41e3d83271da6` |
| [`ChromeDevTools/chrome-devtools-mcp`](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Apache-2.0 | `dff6128a7aca57ad2b8655285adeacd00a1b4d5f` |
| [`google-labs-code/design.md`](https://github.com/google-labs-code/design.md) | Apache-2.0 | `db977b3c1d1f309269f43d5d17ae828d54bd6ae3` |
| [`the-vibey-project/vibey`](https://github.com/the-vibey-project/vibey) | MIT | `9864f698cb6835dea8227e8b359a9f5cb66b24d3` |
| [`ibelick/skills`](https://github.com/ibelick/skills) | MIT | `9cbc21ecaadc099e4ba6478b051b615cbe9d066a` |

## Files

| Local file | Upstream path | sha256 |
|---|---|---|
| `extract-design-md/SKILL.upstream.md` | `plugins/stitch-design/skills/extract-design-md/SKILL.md` | `f5000c54c952a148708e2625c2d72637f2deb7130efd20318df32c2e5fdeded3` |
| `extract-design-md/references/angular.upstream.md` | `plugins/stitch-design/skills/extract-design-md/references/angular.md` | `d43ea54ae1fb25d72f4d2ae28df73bf3c16b92d9da35a6638f5aa572ceeff8b3` |
| `extract-design-md/references/plain-css.upstream.md` | `plugins/stitch-design/skills/extract-design-md/references/plain-css.md` | `a4e7a8efa8d8d7b33a214a4b146263bb029ba4ead478305436e7bb7ebeace80a` |
| `extract-design-md/references/react-tailwind.upstream.md` | `plugins/stitch-design/skills/extract-design-md/references/react-tailwind.md` | `9b48abffd0240e7721edaa1526674699fbaaab5838efb5fac0276b7e5efc8e15` |
| `extract-design-md/references/svelte.upstream.md` | `plugins/stitch-design/skills/extract-design-md/references/svelte.md` | `f17530d1f2274ef5a8764355c979c992fe5c64a88a03270b69f43099fc117b9b` |
| `extract-design-md/references/vue.upstream.md` | `plugins/stitch-design/skills/extract-design-md/references/vue.md` | `df8f4d1e166e4cca4d01a60f28a1ecf35ce45787669a79008ea0cad1ec709f9f` |
| `extract-design-md/examples/DESIGN.upstream.md` | `plugins/stitch-design/skills/extract-design-md/examples/DESIGN.md` | `9a14478effd073d9fefc1f0e1084aab299078603d248406f1381462cd5a01c26` |
| `gemini-frontend-design.upstream.md` | `skills/gemini-frontend-design/SKILL.md` | `ddb259be8994bd83beaac0c70eaa0d199175c4b54e4200bed5b82c0ec1614e23` |
| `a11y-debugging/SKILL.upstream.md` | `skills/a11y-debugging/SKILL.md` | `8830d5dbc1543c1a53845c53552cfcd18d485fdd74323d2e75f53778ae93710b` |
| `a11y-debugging/references/a11y-snippets.upstream.md` | `skills/a11y-debugging/references/a11y-snippets.md` | `c793baf7309dbc18a8b74974cab3ca8eea8ccd496345453e29c34b5ffd58c552` |
| `design-md-spec.upstream.md` | `docs/spec.md` | `8cb9671805be22b27ab12e4613312682716115fd40d6b17b5152dc11e9c99f7a` |
| `design-md-atmospheric-glass.upstream.md` | `examples/atmospheric-glass/DESIGN.md` | `66ad920a828142fca6e47d632755c71f14b4ffc5eae848fb1c4ad2a7e293f0f4` |
| `vibey-ia/004-3-information-architecture-and-navigation.upstream.md` | `docs/microslices/skills/ui-ux-design-principles/skills/ui-ux-cognition-heuristics-and-navigation/004-3-information-architecture-and-navigation.md` | `625dcc85a9bcb84096834f1504cfcbf5ba6cc58b400bd80326d3b57c6b1316cf` |
| `ibelick/baseline-ui.upstream.md` | `skills/baseline-ui/SKILL.md` | `fea3322f36d58fdafafce2aef56e4556dd2ac7b20876b7dff7d8be7f25fa597f` |
| `ibelick/fixing-accessibility.upstream.md` | `skills/fixing-accessibility/SKILL.md` | `549261e8a53b53a1a20c0ddbf736821e5fc0876ad82eee76e0efab8e9ee9dadf` |
| `ibelick/create-design-md.upstream.md` | `skills/create-design-md/SKILL.md` | `adba4fa94a9ca0291811ac26405e8fe15c1a6375743a80971c6f895bb837eeed` |
| `ibelick/improve-ui.upstream.md` | `skills/improve-ui/SKILL.md` | `8b8301d0c4d76ca3f3038d500c974abb9dbb6f7f936b3214bc1e72fdd34239df` |
| `ibelick/fixing-motion-performance.upstream.md` | `skills/fixing-motion-performance/SKILL.md` | `0a2d654902bc04263ce68c8c02967ef03f17b482e855360a5463211d99d7baa9` |
| `ibelick/fixing-metadata.upstream.md` | `skills/fixing-metadata/SKILL.md` | `b8315ff95a92dcfa48c33e2b4838a31d9448bd46252aab45726549ce865d6547` |
| `ibelick/create-canvas.upstream.md` | `skills/create-canvas/SKILL.md` | `a2043194d190b49f3aaebdd85de3466d689f87fb6c2b54207635088dba7de5d4` |
| `ibelick/component-canvas.upstream.md` | `skills/component-canvas/SKILL.md` | `ef2d4b55a2ab83b5e00f0e7f13d7e5efd84a2743dac701d1854fafd9d09418ea` |

## Modified files

Three files differ from the upstream bytes. The only changes retarget internal relative links. Two copies point at `.upstream.md` filenames because the suffix would otherwise break their links. The `improve-ui` copy points its plan-template link at the pinned upstream URL because that template is not vendored. No upstream sentence, rule, or example is altered, added, or removed.

- `extract-design-md/SKILL.upstream.md` — five `references/*.md` links and two `examples/DESIGN.md` links retargeted.
- `a11y-debugging/SKILL.upstream.md` — one `references/a11y-snippets.md` link retargeted.
- `ibelick/improve-ui.upstream.md` — one `references/plan-template.md` link retargeted to the pinned upstream URL.

The other eighteen files are byte-identical to upstream at the pinned revision.

## Paraphrased sources

Two references adapt upstream documents by paraphrase rather than by copying a file. No upstream text is reproduced, so no bytes are vendored and no hash applies. The revision column is the upstream commit the paraphrase was written against; a refresh means re-reading the upstream file at a newer revision and revising the reference.

| Source | License | Reference | Revision |
|---|---|---|---|
| [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable) `.agents/skills/impeccable/reference/craft-floor.md`, `animate.md` | Apache-2.0 | [`slop-tells.md`](../slop-tells.md), [`motion-craft.md`](../motion-craft.md) | `2fd0fea3667c` |
| [`Leonxlnx/taste-skill`](https://github.com/Leonxlnx/taste-skill) `skills/taste-skill/library/generic.json`, `references/craft.md`, `references/copy-tells.md` | MIT | [`slop-tells.md`](../slop-tells.md) | `bada7b70eb0c` |
| [`emilkowalski/skills`](https://github.com/emilkowalski/skills) `skills/emil-design-eng/SKILL.md` | MIT | [`motion-craft.md`](../motion-craft.md) | `82d613b20ae1` |
| [`jakubkrehel/make-interfaces-feel-better`](https://github.com/jakubkrehel/make-interfaces-feel-better) `skills/make-interfaces-feel-better/SKILL.md`, `animations.md` | MIT | [`motion-craft.md`](../motion-craft.md) | `2a1d3affe5ba` |
| [`flohoeller/affectui`](https://github.com/flohoeller/affectui) `skills/affectui/SKILL.md` | MIT | [`motion-craft.md`](../motion-craft.md) | `8a4ce11b8a6c` |

Sources surveyed and left out: `vercel-labs/web-interface-guidelines` (no LICENSE file; its rules overlap [`design-principles.md`](../design-principles.md) §9 and [`frontend-craft.md`](../frontend-craft.md)); the commercial MCP products ThinkUI, Uizze, and Scrolltide (no public text or licence); and the galleries footer.design, cta.gallery, Inspora, and Refero Styles (screenshots and third-party brands, which belong to their owners). [`design-context.md`](../design-context.md) names the last three as sources an operator may cite, with what each can bind.

## Updating

The upstream revisions are pinned, so a refresh is deliberate. Fetch the new file, replace the copy, retarget its internal links if it has any, recompute its hash, and update both tables. A file that differs from its upstream revision beyond a retargeted link is a bug, not a local edit.
