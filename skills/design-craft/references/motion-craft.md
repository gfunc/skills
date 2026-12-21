# Motion craft

The decisions behind a transition: whether it runs, how long, from where, and what happens when the user changes their mind halfway. [`design-principles.md`](design-principles.md) §6.5 owns why motion exists and the reduced-motion requirement. [`frontend-craft.md`](frontend-craft.md) owns which properties to transition. This file owns the rest.

## Decide whether to animate

Frequency decides. The more often someone sees a transition, the shorter and plainer it is, until it is gone.

| Frequency | Decision |
|---|---|
| Many times a session: keystrokes, row hover, command-palette toggle, repeated navigation | Instant, or a colour and opacity change under 150 ms. Keyboard-initiated actions never animate. |
| Tens of times a day: hover effects, list navigation | Reduce or remove. |
| Occasional: dialogs, drawers, toasts, menus | Standard transition. |
| Rare or first-time: onboarding, a celebration, an explanatory sequence | May carry delight. |

A transition earns its place by explaining something: spatial consistency (a toast enters and exits the same way), state change (a button that morphs to show success), feedback (the press registered), continuity (where a thing came from), or explanation (how a feature works). "It looks cool" on a frequent action is a reason to remove it.

Try the interaction three times in a row. If you wait for the interface to catch up, the animation is the delay.

## Timing and easing

| Element | Duration |
|---|---|
| Press feedback | 100 to 160 ms |
| Tooltip, small popover | 125 to 200 ms |
| Dropdown, select | 150 to 250 ms |
| Menu | 250 ms in, 150 ms out |
| Dialog, drawer, sheet | 200 to 500 ms |
| Toast | around 400 ms |
| Authored focal entrance | 500 to 800 ms |

Routine UI stays under 300 ms. Dialogs, drawers, sheets, and toasts are the exceptions. A 180 ms menu feels more responsive than a 400 ms one at any load time.

Exit is faster than enter. Where the user is deciding (a hold-to-confirm press), the timing may be slow and deliberate; where the system responds (the release), it is fast.

Easing by situation:

- Entering or exiting: ease-out. It starts fast, so the response is visible in the first frames.
- Moving between two on-screen positions: ease-in-out.
- Hover and colour change: `ease`.
- Constant motion (marquee, progress): linear.
- Ease-in for a UI element reads as sluggish, because it delays the first movement, the moment the user is watching. The built-in curves are weaker than a chosen one. Reach for `cubic-bezier(0.23, 1, 0.32, 1)` for a confident ease-out, `cubic-bezier(0.16, 1, 0.3, 1)` for arrivals, `cubic-bezier(0.77, 0, 0.175, 1)` for on-screen travel, and `cubic-bezier(0.32, 0.72, 0, 1)` for a drawer.

Match the motion to the component's mood. A playful component may bounce a little; a dashboard is crisp. One easing family across the product reads as one product.

## Origin and entry

- A popover, menu, or tooltip scales from its trigger, not from its centre. Read the positioning library's computed origin where it exposes one (Base UI `--transform-origin`, Radix `--<part>-content-transform-origin`). Without one, the final placement: a menu below a left-aligned trigger scales from `top left`.
- Keep positioning transforms on a wrapper so the animation cannot overwrite them.
- When the popup flips above its trigger, the point nearest the trigger stays the anchor.
- A centred dialog scales from 0.98 to 1 from its centre. Check the distance its edges travel.
- Never enter from `scale(0)`. Nothing in the world appears from nothing. Start at 0.95 or higher with opacity 0.
- A drawer slides from the edge it belongs to and dismisses back to that edge.
- A floating notice exits with a short fixed distance such as `translateY(-12px)`. A percentage of its own height sends a long message much farther than a short one.
- A stagger belongs to a group that appears as a group and whose order matters: a heading, description, and illustration arriving together at about 100 ms apart. Routine screens, long lists, and reopened menus stay immediate. Keep focusable actions outside delayed groups so keyboard focus is visible at once. Keep the resting state visible so the content survives disabled animations.
- Reduced motion goes straight to the result and keeps a static cue for every change.

## Interruption

A user reverses actions: reopens a menu while it is closing, presses Escape while a drawer opens, taps a button twice.

- CSS transitions retarget from the current position. Keyframes restart from zero. Use transitions for anything a user can reverse mid-flight; reserve keyframes for sequences that run once.
- Springs carry velocity through an interruption, so a flicked element keeps its speed and an open-then-close reverses from where it is. Use springs for drag, gestures, and anything that may be interrupted.
- Keep the transition on the base selector so both directions animate.
- Never delay dismissal to finish a fade.
- A closed panel at zero opacity can still take keyboard focus. Move focus out and set `inert` while closed, and clear it on reopen.

## Gestures and drag

- Dismiss on velocity, not only distance. A quick flick should close a drawer even below the distance threshold.
- Damp at boundaries. The further past the edge, the less the element moves. A hard stop reads as an invisible wall.
- Capture the pointer once dragging starts, and ignore additional touch points so a second finger does not jump the element.
- Keep the hit target still while labels or counts change inside it.

## Hover

- Hover motion never moves the element under the pointer. Let a child carry the motion (`.card:hover .card-surface`), or the element slides out from under the cursor near its edge and flickers.
- Gate hover styles behind `@media (hover: hover) and (pointer: fine)`. Touch fires hover on tap.
- A preview that appears on hover waits for the pointer to settle: set `transition-delay` on the hover state only, so leaving is immediate.
- Once one tooltip is open, adjacent tooltips open instantly with no animation.

## State changes inside a control

- A copy icon that becomes a checkmark tells someone the write succeeded. Stack both glyphs in one slot, mark the slot `aria-hidden`, and keep the button's name and focus. A toolbar icon changing colour on every hover needs no choreography.
- Keep the target still when a label, count, or icon changes. Reserve space for the predictable states. `tabular-nums` fixes a shifting count only when the digit count and separators stay the same.
- Keep focus on the same control while its contents change.
- Render the persisted state on first paint. A selected tab or a saved bookmark already looks selected; no entrance animation.
- Blur under 20 px during a crossfade bridges two states the eye would otherwise read as two objects swapping. Skip it where it muddies a small glyph or drops frames.

## Agent and AI product surfaces

A surface that streams, waits on a model, or runs an agent has states a form does not. These rules keep it legible.

- Match the wait to what is known. Under a second, or an optimistic update, shows nothing. A reply on its way with no detail to show gets a small loader whose label names what is happening. Reasoning with sources and steps worth showing gets a state that lists them. Content loading into a known layout gets skeletons in that layout.
- Labels name what really happens. "Searching the web" on an app that does not search is a false claim.
- One eye-catching motion per area. An area is a message, a card, a panel, or the composer. Two animated items never sit side by side; a thread may hold several messages that each have one, because only the newest is live.
- Nothing jumps. Rows and cards keep their height across states; swap text in place rather than adding a line when a step finishes.
- No duplicate information. A progress bar beside an item that already shows progress, or a count it already prints, is noise.
- Quiet colour. Summaries, counts, and progress stay grey; colour lives in status badges.
- Decisions stay visible after they are made. An approval card remains in the thread as approved or denied, with the tool's result below it.
- A tool call shows a one-line summary built from its input, with the payload folded for whoever opens it.
- An agent tree takes one root. Many independent runs are a list or a set of cards that open their own tree.
- A node's cost is its own spend. Components add up branches. When the API only has totals, say so.
- Human-in-the-loop surfaces scale by count: one yes or no is an inline card; one specific right is a permission request; several points in one run are approval gates; a queue across runs sorted by risk is a review centre.
- Real state only. Statuses, timers, costs, and steps come from the app's events. Demo data from a reference is a shape to copy.

## Verify motion

- Watch at normal speed first, then at a tenth. The slow pass locates jumps, a wrong origin, and properties out of sync.
- Replay the original action under the same conditions. Reverse it halfway through.
- Capture the reduced-motion path over the same interaction. It reduces movement and keeps the opacity, colour, and state changes that carry meaning.
- Check the first frame: content visible by default, so a failed script does not hide the page.
- State what you could only inspect in code or a screenshot.

## Credits

Frequency, timing, origin, interruption, and gesture rules paraphrase [`emilkowalski/skills`](https://github.com/emilkowalski/skills) `emil-design-eng` (MIT, © Emil Kowalski). Menu timing, closed-panel focus, glyph swaps, and the reversal test paraphrase [`jakubkrehel/make-interfaces-feel-better`](https://github.com/jakubkrehel/make-interfaces-feel-better) (MIT, © Jakub Krehel). Motion thesis, material by meaning, and hover stability paraphrase [`impeccable`](https://github.com/pbakaus/impeccable) `animate` (Apache-2.0, © Paul Bakaus). Agent-surface rules paraphrase [`flohoeller/affectui`](https://github.com/flohoeller/affectui) (MIT, © Florian Höller). Revisions are pinned in [vendor/PROVENANCE.md](vendor/PROVENANCE.md). No upstream text is reproduced.
