# Slop tells

The forms a model reaches for when the brief gives it nothing specific, each with the move that replaces it. [`design-principles.md`](design-principles.md) §15 owns usability anti-patterns that fail the user. This file owns patterns that fail the brief: common enough across generated interfaces that their presence signals the artifact was assembled rather than decided.

One tell proves little. A cluster, or the same tell on every section, is the signal. A tell the brief asked for, or the product's measured [design context](design-context.md) already commits to, is a decision; record it and move on.

## Page scaffolds

| Tell | Replace with |
|---|---|
| Same-size icon, heading, and text cards as the page's structure. Nested cards inside them. | One focal element per section, the rest arranged around it. A card that carries a card is a list; lay it out as one. |
| Three equal cards in a row, four-up grids, a card per feature. | Vary size to match importance: one card two to four times the others, or a list with one expanded. |
| A row of three or four big figures over one-word labels under the opening. | Each number inside the sentence it proves. A figures row is for plain facts the brief supplies (a price, a count, hours). |
| A short tracked label above every heading: an eyebrow, a kicker, a chapter number, a tag in small caps or mono. | Delete the label. When the page needs the words (a chapter list a reader navigates), set them on the heading's own line and in its own type. |
| Section numbers 01 / 02 / 03 on parallel features. | Numbers only where the sequence carries information the reader needs. |
| Every section opening with the same centred heading and short paragraph. | Vary the opening form: a name, a claim, a verb with its object, a customer's words, a held picture beside a list. |
| A centred closing call-to-action band repeating the button's words as its heading. | A close that says something new, or end on the brand panel the footer uncovers. |
| A modal for a task that needs neither interruption nor protected focus. | Inline, a sheet, or a side panel. |
| Alternating text-left, image-right rows down the page. | Steps beside a held picture, or a lead that holds while a list scrolls. |
| A hero that splits the viewport in half: text one side, picture or two pills the other. | A picture that fills the section edge to edge with the words in its quiet area, or a prompt box that overlaps the hero. |
| A full-bleed photo with a centred headline and a flat scrim over the whole picture. | Crop for the subject, set the words where the picture is quiet, and scrim only under the text that crosses a bright part. |

## Surface habits

| Tell | Replace with |
|---|---|
| Gradient text. | Weight or size for emphasis. |
| Glass and blur as decoration. | Blur as a specific effect the world earns: a material, a depth cue, a transition mask. |
| A bar down one side of a rounded box, in any colour or state. | A full border, a tint, or a leading icon or label. |
| Hard offset shadows outside a genuinely neobrutalist world. | A shadow with an offset and a soft blur, or a border; declare elevation once. |
| A 1 px border under a wide soft shadow. | One or the other. Card radii 12 to 16 px; pills for small controls. |
| Sparklines, progress rings, and soft-shadowed rounded rectangles standing in for content. | The content, or a direct-labelled picture of the data. |
| Monospace as a technical costume. | Monospace for code, data, and measurement. |
| Unicode glyphs or emoji standing in for icons. | Icons from one library or authored SVGs at one stroke weight. |
| Sketched or doodled SVG scenes, turbulence grain as texture. | Crisp geometric vector shapes, diagrams, animated linework. Shaded or figure-bearing illustrations are pictures: source them. |
| Stripes and two-axis grids as background. | A surface textured only from the subject's world: a canvas, a map, a blueprint, a measuring tool. |
| Light or dark picked by category. | Picked by the use scene: who, where, ambient light. |
| Tracking tighter than -0.04em. | -0.02 to -0.03em; balance headings with `text-wrap: balance`. |
| Display faces from the system set (Impact, Arial Black, platform sans) as the brand voice. | A sourced, self-hosted face that matches the world. |
| Gray secondary text on a coloured surface. | Secondary text tinted from that hue or from the foreground. |

## Motion habits

| Tell | Replace with |
|---|---|
| The same fade-up on every block as the only motion. | One authored moment for the page, and motion elsewhere only where it explains state, relationship, or hierarchy. See [motion craft](motion-craft.md). |
| Identical section fades, one per section on scroll. | One rehearsal: a focal sequence, with the rest arriving without choreography. |
| A stagger applied to every list. | Stagger only when the list appears as a list and order matters. |

## Copy tells

Copy is part of the interface. A page whose controls and headings read as model-written fails the same way a card grid does. The pack's [unslop](../../unslop/SKILL.md) skill owns reply and document prose; this table owns interface copy.

| Tell | Replace with |
|---|---|
| Words that stand in for a fact: seamless, robust, powerful, effortless, cutting-edge, bespoke, next-generation, world-class, best-in-class. | The fact: the setup steps, the failure case, the figure. A word literal to the trade stays (a climbing harness, bespoke tailoring). |
| Stock lines: "In today's fast-paced world", "Unlock the power of", "The future of X is here", "Say goodbye to", "Whether you're A or B", "Trusted by teams worldwide", "Imagine a world where", "Look no further", "at your fingertips", "It's not just a X, it's a Y". | A sentence about this product and its buyer. |
| The house voice: warm, wry, modest, a little literary, identical for every client. | A register chosen per product from the brief. |
| Invented specifics: a time of day, a batch number, a percentage produced as decoration. | Only the brief's details. Without them, a plainer line. A working fact the page needs (hours, a district) is marked as assumed. |
| Two-fragment headings "X. Y." and number-pair headings "Four projects, four problems." | A name, a claim, a verb with its object, or a customer's words. |
| Contrast frames: "not X but Y", and its substitutes "rather than", "instead of", "without the". | The positive fact alone. |
| Negation runs: "No forms, no back-and-forth." | One refusal the buyer can check, or nothing. |
| Virtue words about the product: honest, calm, quiet, thoughtful, intentional, dependable. | An admission or a fact that shows it. |
| Residue: "Certainly!", "I hope this helps", `[Company Name]`, lorem ipsum, template tokens, markdown asterisks on the rendered page, a stale copyright year. | Real content. The strongest single tell is a conversation or a template pasted into the page. |
| A fact held back: "Price on request" on a page that shows none. | The fact the visitor came for. A price is never assumed; the client fills it. |
| The default cast: Priya, Daniel, Amara, Marcus, Dana, Aisha; Fieldnote, Kestrel, Halcyon, Acme, Northwind, Lumen, Nimbus, Apex; Portland, Copenhagen, Rotterdam, Lisbon. | Names only from the brief. A mock's names fit its town and generation and are never reused across pages. |
| Polished testimonials, always three, each a story with a number and a punchline. | None unless the brief gives them word for word. |
| Proof figures: "3x faster", "10,000+ teams", "98% satisfied", round and unsourced. | Only figures the brief gives, with their unit, in a sentence. |
| Process talk: "This section shows", "Below, you'll find", "Here are 3 reasons". | The page never talks about itself or about how it was built. |
| The category label as the hero: "Observability tool for developers". | A hero chosen on purpose; the category plain in the lead. |
| Every card the same length, every paragraph the same arc. | Spend words where the brief knows most; one section may run long, one may be two lines. |
| "Learn more" on every card, an outline button on every row. | The card itself is the link; the heading carries it. |
| Microcopy left unwritten: a hand-tuned hero over a stock form error and a stock thank-you. | Errors and confirmations written in the page's register, naming the problem and the recovery. |

## Over-correction

Banning a tell breeds its substitute. Check for the replacement as well as the original.

| Rule applied | Habit it breeds |
|---|---|
| No em dashes | Comma splices, or full stops only |
| No "not X but Y" | "rather than", "instead of", "without the" |
| No hype words | Calm vocabulary: quietly, steady, honest, practical |
| Avoid threes | Everything in pairs |
| Be specific | Invented numbers and anecdotes |
| Short, punchy sentences | A drumbeat of fragments |
| End strong | A moral or a quip on every paragraph |
| Add personality | A joke in every section |
| Vary section length | One huge and one tiny section on every page |
| One rule pack on every page | A new uniform house style |

Plain "is" and "has", a list of three when there are three things, perfect grammar, a refrain repeated on purpose, and selling on a sales page are not tells.

## Credits

Page and surface tells paraphrase the craft floor of [`impeccable`](https://github.com/pbakaus/impeccable) (Apache-2.0, © Paul Bakaus). Scaffold frequencies and the marketing-page forms paraphrase `Leonxlnx/taste-skill`'s `library/generic.json` and `references/craft.md` (MIT, © Leonxlnx). Copy tells paraphrase `Leonxlnx/taste-skill`'s `references/copy-tells.md` (MIT). Revisions are pinned in [vendor/PROVENANCE.md](vendor/PROVENANCE.md). No upstream text is reproduced.
