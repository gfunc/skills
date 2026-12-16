# Trace how visual references and live component comparisons work

`extract-taste` captures a visual reference. `refine-taste` lets the operator send comments to an agent and compare successive revisions. `create-canvas` and `component-canvas` describe how to build a workspace around existing components. Only the first pair ships the code that runs the workspace.

This is a source comparison of [ibelick/skills at 9cbc21e](https://github.com/ibelick/skills/tree/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills) and [gfunc/skills at 0f784a1](https://github.com/gfunc/skills/tree/0f784a18162b18948cd185011feb6ed3c083916c). The [extract-taste candidate at 75186f4](https://github.com/gfunc/skills/tree/75186f45dd34974198585323e5d509cad129a488/skills/extract-taste) is assessed separately. The local Wayfinder ticket is “Trace how visual references and live component comparisons work”.

## Comment on a reference and compare revisions

Suppose the operator pins a comment to a button in the second version of a canvas. They want to keep that version's spacing and try a quieter accent color. Which part of the workflow makes the change reviewable?

### Capture the reference

[extract-taste](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/SKILL.md) accepts a website, image, video, screenshot, document, object, or code. It asks for a canvas at `taste/<slug>/` unless the operator supplies another location. It keeps stable item IDs, names, and positions when updating a canvas. A folder containing `v1.html` follows the refinement workflow.

- [Measurement commands](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/measure.mjs#L1-L48) use Node and Chromium. `site` collects desktop, mobile, and interaction captures plus a style digest. `image` measures a palette and produces a grid. The [fallback](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/SKILL.md#L199-L206) labels estimates and discloses an unrun check.
- The agent writes role-based values in `:root`, numerical rules in the header, and pieces in HTML templates. It copies the [canvas template and runtime](https://github.com/ibelick/skills/tree/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/canvas). [The reference image stays local](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/SKILL.md#L153-L161). The agent rebuilds other pieces with original material.
- [The checker](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/measure.mjs#L474-L603) checks the document, renders each piece in isolation using `?solo=<id>`, and records console errors. Its source checks for missing `:focus-visible` or `prefers-reduced-motion` rules add failures for matching templates. Other cues, such as text touching a frame, are warnings. A passing source check cannot show that keyboard focus works in the product.

### Pin a comment and send it

1. [The full canvas loads the annotation script](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/canvas/canvas.js#L67-L102). Each piece has its own shadow root. The canvas limits comment targets to pieces and supplies a per-page storage key. The solo view returns before the annotation setup.
2. [The bundled annotation library](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/canvas/annotate.js) associates comments with elements and provides a text representation for an agent. A browser-local pin and a message received by the agent are different events.
3. [refine-taste starts a local server](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/refine-taste/SKILL.md#L24-L49). The server injects [the Send control](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/refine-taste/session.js) on canvas pages. Send posts the current file, open comments, and an optional typed note. A successful submission marks those comments resolved in the browser.
4. [The feedback queue](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/refine-taste/session.mjs#L75-L141) records the file and version count in the canvas's ignored feedback directory. A waiting process claims an item and returns it to the agent. The agent can reply on the page or create a revision. The workflow requires a running listener for live delivery. The upstream instructions describe chat as a fallback.

### Preserve the choice

[The version rules](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/refine-taste/SKILL.md#L68-L97) preserve the first extraction as `v1.html`. Each subsequent change creates a new file from the version the operator named. In the example, the agent starts with version two even if a later version exists. The agent records the parent and change, preserves accepted choices in `decisions.md`, and checks the affected pieces.

[The viewer](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/refine-taste/versions.html) opens the latest revision by default. A reviewer can link to `?v=2&solo=palette` or step through revisions with the version controls. It loads the next frame before swapping it into view. The [camera belongs to the folder](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/canvas/canvas.js#L122-L128). Item positions belong to each file. [An unarranged revision can inherit earlier positions](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste/canvas/canvas.js#L193-L197).

In [automatic refinement](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/refine-taste/SKILL.md#L51-L66), the agent can make up to three revisions against a reference. Prior operator choices override the reference. Automatic changes do not add decision entries.

### Compare with the existing pack

- [Design context](../skills/design-craft/references/design-context.md#provenance) distinguishes measured, derived, assumed, and operator-supplied values. Assumptions are nonbinding. A measured reference describes that reference. Adopting a value across a product remains a separate choice.
- [A bounded revision](../skills/prototype/SKILL.md#route-by-input-and-question) records what to preserve and rechecks the affected journey plus a relevant unchanged journey. [Direction approval](../skills/prototype/DESIGN-DOC.md#5-keep-one-direction-record) captures the operator's words. [Wayfinder](../skills/wayfinder/SKILL.md#ticket-types) returns an answer and evidence to the decision ticket.
- [Prototype completion](../skills/prototype/SKILL.md#completion-gate) requires one-command access, evidence, a captured conclusion, and a usable interface. A reviewer must be able to open the result independently of a running agent. A live feedback service would need a separate lifecycle from the reviewable file.
- [REDLINE](../skills/prototype/REDLINE.md) compares alternatives by executable rules over reports and captures. It preserves other variants. It gives an operator a decision about competing options, while the version viewer records successive edits to one choice.

## Compare real components and try keyboard input

Suppose a reviewer compares a compact button with a regular one, then uses Space to activate the focused button. The workspace needs to keep the comparison fair and leave the button in control of keyboard input.

| Method | What the reviewer sees | What the agent must preserve |
|---|---|---|
| [component-canvas](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/component-canvas/SKILL.md#L35-L75) | Grouped, live examples of an existing component's supported variants and states. | Vary only size for this comparison. Hold text, theme, icons, data, and style constant. Use the component's public API, real pointer and keyboard actions, and safe fixtures. |
| [create-canvas](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/create-canvas/SKILL.md#L23-L62) | Movable, named previews of more general alternatives. | Keep membership and names in source. Give a new alternative its own ID. Preserve existing layout and state. Keep move handles separate from editable previews. |
| [VARIANTS](../skills/prototype/VARIANTS.md#3-wire-them-together) | Several alternative renderings on one route, addressable with `?variant=`. | Keep the incumbent shell, task data, and constraints. The switcher exempts text inputs and editable content from its arrow shortcuts. |

The [canvas interaction rules](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/component-canvas/SKILL.md#L60-L112) reserve camera shortcuts for the workspace. The component keeps native focus, typing, selection, modal behavior, and scrolling. A meaningful test puts focus on a button, slider, or listbox as well as a text field. Portals need a check at several zoom levels. Both recipes require synthetic data and safe callbacks before mounting. They omit unsafe examples. A separate document alone cannot establish isolation.

The two recipes differ on persistence. `component-canvas` saves the camera. [create-canvas](https://github.com/ibelick/skills/blob/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/create-canvas/SKILL.md#L129-L162) can also save theme and item positions. It keeps component membership and form contents out of that state. The [prototype default](../skills/prototype/SKILL.md#rules-that-apply-to-every-branch) keeps state in memory. The pack also requires [accessibility evidence](../skills/design-craft/references/frontend-craft.md#accessibility-evidence) and [independent selection](../harness-agents/source/frontend-designer.md#scope) when the frontend designer prepares candidates.

## What the separate extract-taste proposal delivers

[Port extract-taste](https://github.com/gfunc/skills/pull/57) at `75186f45dd34974198585323e5d509cad129a488` adds one skill, updates attribution, and bumps four manifests to `0.10.9`. The [candidate provenance](https://github.com/gfunc/skills/blob/75186f45dd34974198585323e5d509cad129a488/skills/extract-taste/PROVENANCE.md) describes the pin and adaptations. Comparing file contents confirms that the four runtime files and license match upstream. The [candidate instructions](https://github.com/gfunc/skills/blob/75186f45dd34974198585323e5d509cad129a488/skills/extract-taste/SKILL.md) differ only in three references to the separate refinement workflow.

The candidate supports local comments. Sending them automatically to an agent, receiving a reply on the page, and browsing the `v1.html` through `vN.html` chain depend on `refine-taste`. Browser storage does not substitute for a shared decision record. The upstream `taste/` default and the [effort's prototype directory](../references/trackers/local-markdown.md#wayfinding-operations) also have different purposes.

## Implications for the design discussion

- Treat a comment as feedback on a specific version. Decide separately whether the result becomes a feature requirement or an accepted product rule.
- Use a component comparison to isolate one variable. Use the existing route comparison when the question concerns a whole page or journey.
- Keep evidence accessible after the agent exits. Consider whether a simple copy-to-chat step is enough before requiring a local service and a persistent listener.

The comparison covers the pinned files. It did not run the refinement server, exercise keyboard or touch gestures, or verify feedback delivery. The bundled annotation library was inspected as a distribution file. Its separate upstream project and the external skill registry were outside this study.
