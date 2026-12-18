# Visual synthesis

Use these rules when Prototype compares visual references or real project components.

## Reference workspace

- Give every example a persistent identifier and a clear, unique name.
- Keep example membership and names in source. Saved layout holds camera and position data.
- Keep unrelated examples, sample data, and the selected theme intact.
- Change only the property under review within a comparison.
- Give a new variation its own identifier and independent state.
- Preserve existing positions when adding or resizing content.

## Component comparisons

- Render real project components through their public interfaces. Keep component source independent of canvas code.
- Supply synthetic inputs, test providers, and callbacks that block live requests and writes.
- Hold the wrapper, content, data, spacing, and theme constant while one property changes.
- Produce interaction states with pointer and keyboard input.
- Preserve typing, text selection, shortcuts, focus, pointer input, and nested scrolling.
- Keep native disabled and read-only behavior intact.
- Keep overlays in their native portal roots. Let the component library manage positioning and modal focus.

## Camera and input

- Track canvas pan, zoom, and pinch separately from component input.
- Keep camera shortcuts inactive while a component control or editable area has focus.
- Let nested content scroll when it can consume the gesture.
- Keep modified-wheel and pinch zoom separate from ordinary scrolling.
- Preserve component state and drafts during camera movement.
- Check keyboard focus, nested scrolling, overlay alignment, and overlay hit areas at several zoom levels.

## Effort records and product rules

Put an extract-taste canvas that belongs to an effort at `.scratch/<effort>/prototype/taste/<slug>/`. Use `taste/<slug>/` only for a standalone artifact outside an effort.

Name the aspects that a visual reference contributes before extracting them. A navigation example supplies navigation evidence and leaves the product's visual language unchanged.

Keep extracted reference values in the effort as proposals. Only operator acceptance through [design-modeling](../../design-modeling/SKILL.md) makes them product rules at a named scope.

## Credits

These rules paraphrase [create-canvas](../../design-craft/references/vendor/ibelick/create-canvas.upstream.md) and [component-canvas](../../design-craft/references/vendor/ibelick/component-canvas.upstream.md) by Julien Thibeaut. The linked copies preserve the upstream text at revision `9cbc21ecaadc099e4ba6478b051b615cbe9d066a`.
