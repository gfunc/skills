# Motion performance

This reference owns the diagnosis and correction of animation performance. [Frontend craft](frontend-craft.md) owns the motion floor and reduced-motion behavior. Use the project's existing animation stack.

## Reproduce the interaction

Record the route, viewport, input, state, browser, and relevant throttling. Reproduce the visible delay under those conditions.

Collect a browser performance trace before attributing the delay to layout, scrolling, repaint, or animation. Compare the trace with the interaction timing. Source inspection can identify a candidate cause, but the trace must support a claim about rendering work.

## Reduce rendering work

Animate only compositor properties, normally `transform` and `opacity`. Verify compositor behavior with browser tooling when it matters. Do not assume that a promoted layer stays cheap.

Finish layout measurements before changing styles in each frame. Avoid repeated layout reads during an animation. Use the existing stack's supported mechanism for scroll-linked motion, and pause work that is offscreen or no longer needed.

Keep the correction inside the current animation system. A performance finding does not justify a library migration.

Honor `prefers-reduced-motion`. Preserve interaction feedback with the instant change or cross-fade that [frontend craft](frontend-craft.md#motion) describes.

## Measure before claiming a speedup

Name the measurement before comparing changes. Use frame timing, rendering-work duration, or another measure that matches the reported delay. Keep the route, viewport, input, state, browser, and throttling constant between traces.

Report the before and after evidence. Follow the [benchmark checklist](../../benchmark-checklist/SKILL.md) before acting on a measured speedup or regression.

## Credits

This guidance adapts `fixing-motion-performance` from `ibelick/skills` at the pinned revision. The guidance is paraphrased, and no upstream text is reproduced. The upstream study is vendored at [`fixing-motion-performance.upstream.md`](vendor/ibelick/fixing-motion-performance.upstream.md), with its revision and hash in [`PROVENANCE.md`](vendor/PROVENANCE.md).
