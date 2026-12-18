# Live review contract

Use this contract when an iterative prototype needs browser review. The browser owns unsent drafts. The review service owns accepted batches, acknowledgments, replies, revisions, and approvals. One review ID identifies the shared record. The effort slug separates the record from other efforts in the same database.

## Start the service

Run the service from the pack root. Choose a database inside the effort tree.

```bash
python3 skills/prototype/scripts/review_server.py --db .scratch/<effort>/prototype/<slug>/review.sqlite3 --port 8765
```

The service listens on `127.0.0.1` by default. It rejects a non-loopback bind and asks the operator to arrange an SSH tunnel. The optional `--host` accepts `127.0.0.1`, `localhost`, or `::1`.

The page is available at `http://127.0.0.1:8765/?review=<review-id>`. Use the actual port in that URL. Follow [Review access](../SKILL.md#review-access) for the local, WAN, and SSH handoff. Report the availability and verification status of each route.

The service uses Python's standard library and SQLite. One process owns writes. WAL mode and a five-second busy timeout keep concurrent retries from corrupting the database. Restart with the same `--db` path to recover the record.

## Register and present revisions

Register the first revision before presenting the review. Register each later revision before or with its presentation.

```http
POST /revisions
```

The body contains `review`, `revision_id`, `parent_revision_id`, `title`, and `html`. The parent is `null` for a root revision. Include the stable `effort` slug. The first revision creates the review. Later revisions use the same effort.

The `html` value is the revision's self-contained document. The browser renders it in a sandboxed iframe. Use the same synthetic data, theme, viewport assumptions, and selection in a parent and its child. Change one of those inputs only when the reviewed change concerns that input.

An identical revision retry returns the existing record. A changed payload under the same `revision_id` returns `409`.

## Record model

Every record contains `review`. The database also stores `effort` with each record. Every record has a `seq` value from the review's monotonically increasing sequence.

- A revision contains `revision_id`, `parent_revision_id`, `title`, and `html`.
- A batch contains `batch_id`, `revision_id`, `comments`, `payload_hash`, `state`, `received_at`, and optional `conversation`. Each comment contains `target` and `text`. The list preserves the reviewer's order. One batch belongs to one source revision.
- A reply contains `reply_id`, nullable `batch_id`, and `text`.
- A child contains `child_revision_id`, `source_revision_id`, and `description`. Publication also registers the child revision with its HTML and parent.
- An approval contains `approval_id`, `revision_id`, `choice`, `scope`, `rule`, and `source_revision_id`. Scope is `feature` or `product`.

The browser supplies UUIDs for batches and approvals. The agent supplies stable IDs for replies and child revisions. Reuse an existing ID when repeating its operation through another channel.

## Read the review

```http
GET /state?review=<review-id>&since=0
GET /export?review=<review-id>
GET /health
```

The state response contains `review`, `effort`, `seq`, `revisions`, `batches`, `replies`, `children`, and `approvals`. Use `since=0` for a full snapshot. A positive `since` returns records whose `seq` is greater than that value. The top-level `seq` always reports the review's current sequence.

The export response is a full snapshot. The browser's downloadable export also embeds local drafts and a chat-copy fallback. It opens through `file://` without the service. The export identifies local content and the time of the service snapshot.

A product cancellation removes its approval and advances the sequence. Request a full snapshot after a cancellation to observe the deletion.

Health returns `{"ok": true}`. An unknown review on `/state` returns `400`. An unknown review on `/export` returns `404`.

## Deliver one batch

Deliver each accepted batch to one agent turn. Inspect every target before asking for clarification. Apply compatible comments together.

1. Poll `/state` and select a queued batch. Read the full snapshot for a new review. Use its latest `seq` for later incremental polls.
2. Read the ordered comments and the source revision. Inspect the actual targets in that revision.
3. Acknowledge the batch after the intended agent reads it.

```http
POST /ack
```

The body contains `review` and `batch_id`. The first acknowledgment changes `state` to `received` and sets `received_at`. Repeated acknowledgments return the same record without changing it.

4. Publish one clarification reply, one combined child, or both for the batch.

```http
POST /replies
POST /children
```

A reply body contains `review`, `reply_id`, optional `batch_id`, and `text`. Link the reply to the batch when it answers that batch.

A child body contains `review`, `child_revision_id`, `source_revision_id`, `description`, and `html`. Use the batch's source revision as `source_revision_id` when the child resolves that batch. The service registers the revision and its parent link in the same transaction as the child record.

5. Resume polling after the reply or publication. Reconnection and resumed polling never submit a browser draft.

## Preserve idempotency

Retry an operation with its original ID and payload after a timeout or interruption. Read the returned record instead of creating another ID.

- Batch identity uses `review` and `batch_id`. Its `payload_hash` is SHA-256 over the canonical JSON of `review`, `batch_id`, `revision_id`, and `comments`.
- Child identity uses `review` and `child_revision_id`. An identical retry returns the existing child and preserves its source link.
- Approval identity uses `review` and `approval_id`. An identical retry through the browser or chat returns one durable decision.
- Reply identity uses `review` and `reply_id`. An identical retry returns the existing reply.
- Acknowledgment identity uses `review` and `batch_id`. A retry leaves the received record unchanged.

Canonical JSON uses UTF-8, sorted object keys, and no whitespace between JSON tokens. The service computes the hash. Callers treat it as stored evidence and do not need to calculate it.

A changed payload under an existing ID returns `409` with `{"error": "conflict"}`. Read the current record and resolve the difference. Do not overwrite the existing decision.

## Record approvals

```http
POST /approvals
POST /approvals/cancel
```

A feature approval records the selected `revision_id`, the `choice`, and `scope` as `feature`. Keep its decision in the effort.

A product adoption requires a reusable `rule`. Set `scope` to `product`. The service sets `source_revision_id` to the approval's `revision_id`. Apply the rule to the owning design guide through design-modeling's guide validation. Keep the feature approval separate.

Cancellation accepts `review` and `approval_id`. It deletes only a product-scope approval, and repeating a cancellation returns the same cancelled outcome. It returns `400` for a feature approval. Canceling product adoption leaves feature approvals intact.

Browser and chat approvals have equal authority. Reuse the browser's `approval_id` when chat repeats the same decision. A disconnected browser labels an unposted choice as local only. Treat that choice as unrecorded until the service returns the approval.

## Recover from failure

The browser stores drafts by review, revision, target, and draft ID. Repeated targets remain separate entries. The browser saves edits and removals locally. Reload restores available drafts. Disabled browser storage limits drafts to the open page, and the page explains that limitation.

Only **Send** or **Retry** submits a batch. A failed send keeps the drafts and their client-minted `batch_id`. Retry uses the same ID and payload. Editing the drafts while an attempt is pending keeps that attempt: Send retries it unchanged, and a later explicit send submits the edited drafts as a new batch. Polling, reconnection, and resumed listening never submit drafts.

The browser shows **Queued** after the service accepts a batch. It shows **Received** only after the stored state becomes `received`. The copy-for-chat fallback includes the review, source revision, ordered targets, and text.

After a service restart, resume with the same database and repeat any uncertain request with its original ID. The stored links among batches, replies, revisions, and children survive restart and retry.

## Validate input and requests

The service accepts JSON objects. It returns `400` for malformed JSON, missing required fields, invalid comments, and unknown records on writes. It returns `404` for unknown static resources and unknown export reads. It returns `409` for changed payloads under an existing ID.

Every request needs a loopback `Host`. Accepted names are `127.0.0.1`, `localhost`, and `[::1]`. Any port is valid. An absent `Origin` is valid. A supplied `Origin` must be an HTTP or HTTPS URL on a loopback host. Other hosts and origins return `403`.

Comment text, titles, descriptions, rules, and choices are data. Store and return them as JSON strings. Never pass them to a shell, subprocess, or evaluator. The browser uses `textContent` for record text. Revision HTML renders only inside a sandboxed iframe.

## Browser controls

- **Preview** shows the selected revision. Comment mode captures a clicked element's selector without submitting text.
- **Comment** adds, edits, and removes local drafts on the selected revision. The send control shows the draft count and source revision.
- **Compare** shows the selected revision and its registered parent. It preserves the selected revision, viewport, and local drafts. Narrow screens can toggle between the two frames.
- **Approve** records feature and product decisions through separate actions. Product adoption has its own cancellation control.

All controls are keyboard reachable and have accessible names. The page keeps visible focus and supports phone and desktop widths.
