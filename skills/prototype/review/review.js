(() => {
  "use strict";

  const elements = {};
  const state = {
    review: "",
    effort: "",
    revisions: [],
    batches: [],
    replies: [],
    children: [],
    approvals: [],
    drafts: new Map(),
    pending: new Map(),
    localApprovals: new Map(),
    selectedId: null,
    compare: false,
    compareView: "selected",
    commentMode: false,
    listening: true,
    connected: false,
    polling: false,
    sending: false,
    storageError: false,
    sendMessages: new Map(),
    sentBatches: new Map(),
    recordingApproval: false,
    approvalMessage: "",
  };

  const byId = (id) => document.getElementById(id);
  const selectedRevision = () => state.revisions.find((revision) => revision.revision_id === state.selectedId) || null;
  const revisionById = (id) => state.revisions.find((revision) => revision.revision_id === id) || null;
  const currentDrafts = () => state.drafts.get(state.selectedId) || [];
  const encode = (value) => encodeURIComponent(value);
  const draftPrefix = (review) => `prototype-live-review:draft:${encode(review)}:`;
  const pendingPrefix = (review) => `prototype-live-review:pending:${encode(review)}:`;
  const approvalPrefix = (review) => `prototype-live-review:approval:${encode(review)}:`;
  const draftKey = (revision, draft) => `${draftPrefix(state.review)}${encode(revision)}:${encode(draft.target)}:${draft.id}`;
  const pendingKey = (revision) => `${pendingPrefix(state.review)}${encode(revision)}`;
  const approvalKey = (approvalId) => `${approvalPrefix(state.review)}${approvalId}`;

  function storage() {
    try {
      return window.localStorage;
    } catch (error) {
      state.storageError = true;
      return null;
    }
  }

  function storeValue(key, value) {
    const target = storage();
    if (!target) return false;
    try {
      target.setItem(key, JSON.stringify(value));
      return true;
    } catch (error) {
      state.storageError = true;
      renderStorageNote();
      return false;
    }
  }

  function removeValue(key) {
    const target = storage();
    if (!target) return;
    try {
      target.removeItem(key);
    } catch (error) {
      state.storageError = true;
      renderStorageNote();
    }
  }

  function readRecords(prefix) {
    const target = storage();
    if (!target) return [];
    const records = [];
    try {
      for (let index = 0; index < target.length; index += 1) {
        const key = target.key(index);
        if (!key || !key.startsWith(prefix)) continue;
        const value = JSON.parse(target.getItem(key));
        records.push(value);
      }
    } catch (error) {
      state.storageError = true;
    }
    return records;
  }

  function loadLocalState() {
    state.drafts = new Map();
    state.pending = new Map();
    state.localApprovals = new Map();
    for (const draft of readRecords(draftPrefix(state.review))) {
      if (!draft || !draft.id || !draft.revision || !draft.target) continue;
      const entries = state.drafts.get(draft.revision) || [];
      entries.push(draft);
      state.drafts.set(draft.revision, entries);
    }
    for (const entries of state.drafts.values()) {
      entries.sort((left, right) => left.created - right.created || left.id.localeCompare(right.id));
    }
    for (const pending of readRecords(pendingPrefix(state.review))) {
      if (pending && pending.revisionId && pending.batchId) state.pending.set(pending.revisionId, pending);
    }
    for (const approval of readRecords(approvalPrefix(state.review))) {
      if (approval && approval.approval_id) state.localApprovals.set(approval.approval_id, approval);
    }
    renderStorageNote();
  }

  function renderStorageNote() {
    elements.storageNote.textContent = state.storageError
      ? "Browser storage is unavailable. Drafts and local choices will last only for this page."
      : "Drafts and unrecorded choices are local to this browser.";
  }

  function makeElement(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
  }

  async function api(path, options = {}) {
    const response = await fetch(path, {
      ...options,
      headers: options.body ? { "Content-Type": "application/json", ...(options.headers || {}) } : options.headers,
    });
    const record = await response.json();
    if (!response.ok) throw new Error(record.error || `Request failed with status ${response.status}`);
    return record;
  }

  function reviewQuery(path) {
    return `${path}${path.includes("?") ? "&" : "?"}review=${encode(state.review)}`;
  }

  function applySnapshot(snapshot) {
    const oldRevisionShape = JSON.stringify(state.revisions);
    const hadSelectedRevision = Boolean(selectedRevision());
    state.effort = snapshot.effort;
    state.revisions = snapshot.revisions;
    state.batches = snapshot.batches;
    state.replies = snapshot.replies;
    state.children = snapshot.children;
    state.approvals = snapshot.approvals;
    for (const approval of state.approvals) {
      const local = state.localApprovals.get(approval.approval_id);
      if (local
        && local.revision_id === approval.revision_id
        && local.choice === approval.choice
        && local.scope === approval.scope
        && (local.rule || null) === approval.rule) {
        clearLocalApproval(approval.approval_id);
      }
    }
    const reconciled = reconcileAcceptedBatches();
    const sentBatchId = state.sentBatches.get(state.selectedId);
    if (sentBatchId) {
      const sent = state.batches.find((batch) => batch.batch_id === sentBatchId);
      if (sent && sent.state === "received") {
        state.sendMessages.set(state.selectedId, "Received by the agent.");
        state.sentBatches.delete(state.selectedId);
        renderSendControls();
      }
    }
    if (!revisionById(state.selectedId)) {
      state.selectedId = state.revisions.length ? state.revisions[state.revisions.length - 1].revision_id : null;
    }
    state.connected = true;
    renderConnection();
    renderDelivery();
    renderApprovals();
    if (oldRevisionShape !== JSON.stringify(state.revisions)) {
      renderRevisionOptions();
      if (!hadSelectedRevision) {
        renderPreview();
        renderDrafts();
      }
    }
    if (reconciled) renderDrafts();
  }

  async function poll() {
    if (!state.review || !state.listening || state.polling) return;
    state.polling = true;
    try {
      applySnapshot(await api(reviewQuery("/state?since=0")));
    } catch (error) {
      state.connected = false;
      renderConnection();
    } finally {
      state.polling = false;
    }
  }

  function renderConnection() {
    if (!state.listening) {
      elements.connectionStatus.textContent = "Updates are paused. Local drafts and choices remain unchanged.";
    } else if (state.connected) {
      elements.connectionStatus.textContent = `Connected to review ${state.review}. Reconnection never sends a draft.`;
    } else {
      elements.connectionStatus.textContent = "Disconnected. Drafts and unrecorded choices remain local to this browser.";
    }
  }

  function renderRevisionOptions() {
    const fragment = document.createDocumentFragment();
    for (const revision of state.revisions) {
      const option = makeElement("option", "", `${revision.title || revision.revision_id} (${revision.revision_id})`);
      option.value = revision.revision_id;
      fragment.append(option);
    }
    elements.revisionSelect.replaceChildren(fragment);
    elements.revisionSelect.value = state.selectedId || "";
    elements.revisionSelect.disabled = !state.revisions.length;
  }

  function captureTargetScript() {
    window.addEventListener("click", (event) => {
      const targetFor = (element) => {
        if (element.id) return `#${CSS.escape(element.id)}`;
        const parts = [];
        let current = element;
        while (current && current.nodeType === 1 && current.tagName !== "HTML") {
          let part = current.tagName.toLowerCase();
          if (current.classList.length) part += `.${Array.from(current.classList).map(CSS.escape).join(".")}`;
          const parent = current.parentElement;
          if (parent) {
            const siblings = Array.from(parent.children).filter((child) => child.tagName === current.tagName);
            if (siblings.length > 1) part += `:nth-of-type(${siblings.indexOf(current) + 1})`;
          }
          parts.unshift(part);
          if (current.tagName === "BODY") break;
          current = parent;
        }
        return parts.join(" > ");
      };
      if (event.target instanceof Element) {
        parent.postMessage({ type: "prototype-review-target", target: targetFor(event.target) }, "*");
      }
    }, true);
  }

  function revisionDocument(html) {
    const documentValue = new DOMParser().parseFromString(html, "text/html");
    const script = documentValue.createElement("script");
    script.textContent = `(${captureTargetScript.toString()})();`;
    (documentValue.body || documentValue.documentElement).append(script);
    return `<!doctype html>\n${documentValue.documentElement.outerHTML}`;
  }

  function renderPreview() {
    const revision = selectedRevision();
    elements.previewFrame.title = revision ? `Preview of ${revision.title || revision.revision_id}` : "Selected revision preview";
    elements.selectedCaption.textContent = revision
      ? `Selected ${revision.revision_id}. ${revision.title}`
      : "No registered revision";
    const revisionKey = revision ? revision.revision_id : "";
    if (elements.previewFrame.dataset.revisionId !== revisionKey) {
      elements.previewFrame.srcdoc = revision ? revisionDocument(revision.html) : "<p>No registered revision.</p>";
      elements.previewFrame.dataset.revisionId = revisionKey;
    }
    const parent = revision && revision.parent_revision_id ? revisionById(revision.parent_revision_id) : null;
    elements.frames.classList.toggle("comparing", state.compare);
    elements.compareControls.hidden = !state.compare;
    elements.parentFrame.hidden = !state.compare;
    if (state.compare) {
      elements.parentCaption.textContent = parent
        ? `Parent ${parent.revision_id}. ${parent.title}`
        : "The selected revision has no registered parent.";
      const parentKey = parent ? parent.revision_id : "none";
      if (elements.compareFrame.dataset.revisionId !== parentKey) {
        elements.compareFrame.srcdoc = parent ? revisionDocument(parent.html) : "<p>No registered parent.</p>";
        elements.compareFrame.dataset.revisionId = parentKey;
      }
      elements.compareFrame.title = parent ? `Preview of parent ${parent.revision_id}` : "Empty parent preview";
    }
    elements.frames.dataset.compareView = state.compareView;
    elements.showParent.setAttribute("aria-pressed", String(state.compareView === "parent"));
    elements.showSelected.setAttribute("aria-pressed", String(state.compareView === "selected"));
    elements.previewSection.classList.toggle("comment-mode", state.commentMode);
    elements.commentAction.setAttribute("aria-pressed", String(state.commentMode));
    elements.compareAction.setAttribute("aria-pressed", String(state.compare));
    elements.actionNote.textContent = state.commentMode
      ? `Comment mode is active on ${state.selectedId}. Select elements to add local drafts.`
      : state.compare
        ? `Comparing ${state.selectedId} with its registered parent. The selected revision and drafts stay unchanged.`
        : "Select Comment, then select an element in the preview.";
  }

  function setPending(pending) {
    state.pending.set(pending.revisionId, pending);
    storeValue(pendingKey(pending.revisionId), pending);
  }

  function clearPending(revisionId, batchId) {
    const current = state.pending.get(revisionId);
    if (batchId && (!current || current.batchId !== batchId)) return;
    state.pending.delete(revisionId);
    removeValue(pendingKey(revisionId));
  }

  function draftsChanged(revisionId) {
    state.sendMessages.set(revisionId, "Draft changes stay local. Send retries a pending attempt before submitting edits.");
  }

  function saveDraft(draft) {
    storeValue(draftKey(state.selectedId, draft), { ...draft, revision: state.selectedId });
    draftsChanged(state.selectedId);
  }

  function addDraft(target) {
    if (!state.selectedId) return;
    const draft = {
      id: crypto.randomUUID(),
      target,
      text: "",
      created: Date.now(),
      revision: state.selectedId,
    };
    const entries = [...currentDrafts(), draft];
    state.drafts.set(state.selectedId, entries);
    storeValue(draftKey(state.selectedId, draft), draft);
    draftsChanged(state.selectedId);
    renderDrafts();
    const input = elements.draftList.querySelector(`textarea[data-draft-id="${draft.id}"]`);
    if (input) input.focus();
  }

  function removeDraft(draftId) {
    const revisionId = state.selectedId;
    const removed = currentDrafts().find((draft) => draft.id === draftId);
    const entries = currentDrafts().filter((draft) => draft.id !== draftId);
    state.drafts.set(revisionId, entries);
    if (removed) removeValue(draftKey(revisionId, removed));
    draftsChanged(revisionId);
    renderDrafts();
  }

  function renderDrafts() {
    const drafts = currentDrafts();
    const fragment = document.createDocumentFragment();
    for (const draft of drafts) {
      const entry = makeElement("article", "draft-entry");
      entry.append(makeElement("div", "draft-target", draft.target));
      const input = makeElement("textarea");
      input.rows = 3;
      input.value = draft.text;
      input.dataset.draftId = draft.id;
      input.setAttribute("aria-label", `Comment for ${draft.target}`);
      input.addEventListener("input", () => {
        draft.text = input.value;
        saveDraft(draft);
        renderSendControls();
      });
      const remove = makeElement("button", "", `Remove comment on ${draft.target}`);
      remove.type = "button";
      remove.addEventListener("click", () => removeDraft(draft.id));
      entry.append(input, remove);
      fragment.append(entry);
    }
    elements.draftList.replaceChildren(fragment);
    elements.emptyDrafts.hidden = drafts.length > 0;
    renderSendControls();
  }

  function renderSendControls() {
    const count = currentDrafts().length;
    const source = state.selectedId || "no revision";
    elements.sendAction.textContent = `Send ${count} comment${count === 1 ? "" : "s"} on ${source}`;
    elements.sendAction.disabled = state.sending || !count || !state.selectedId;
    const pending = state.pending.get(state.selectedId);
    elements.retryAction.hidden = !pending;
    elements.retryAction.disabled = state.sending;
    elements.copyAction.disabled = !count && !pending;
    elements.sendStatus.textContent = state.sendMessages.get(state.selectedId) || "";
  }

  function clearSentDrafts(pending) {
    const entries = state.drafts.get(pending.revisionId) || [];
    const kept = [];
    for (const draft of entries) {
      const sent = pending.drafts.find((candidate) => candidate.id === draft.id);
      if (sent && sent.target === draft.target && sent.text === draft.text) {
        removeValue(draftKey(pending.revisionId, draft));
      } else {
        kept.push(draft);
      }
    }
    state.drafts.set(pending.revisionId, kept);
  }

  function reconcileAcceptedBatches() {
    let changed = false;
    for (const batch of state.batches) {
      const pending = state.pending.get(batch.revision_id);
      if (!pending
        || pending.batchId !== batch.batch_id
        || JSON.stringify(pending.comments) !== JSON.stringify(batch.comments)) continue;
      clearPending(batch.revision_id, batch.batch_id);
      clearSentDrafts(pending);
      state.sendMessages.set(batch.revision_id, batch.state === "received" ? "Received by the agent." : "Queued by the review service.");
      changed = true;
    }
    return changed;
  }

  function upsertBatch(record) {
    state.batches = [...state.batches.filter((batch) => batch.batch_id !== record.batch_id), record]
      .sort((left, right) => left.seq - right.seq);
  }

  async function sendBatch() {
    if (state.sending || !state.selectedId) return;
    const revisionId = state.selectedId;
    let pending = state.pending.get(revisionId);
    if (!pending) {
      const drafts = currentDrafts();
      if (!drafts.length) return;
      if (drafts.some((draft) => !draft.text.trim())) {
        state.sendMessages.set(revisionId, "Write text in every draft before Send. Nothing was submitted.");
        renderSendControls();
        return;
      }
      pending = {
        revisionId,
        batchId: crypto.randomUUID(),
        drafts: drafts.map((draft) => ({ ...draft })),
        comments: drafts.map((draft) => ({ target: draft.target, text: draft.text })),
      };
      setPending(pending);
    }
    state.sending = true;
    state.sendMessages.set(revisionId, "Sending the explicit batch. Drafts remain local until the service accepts it.");
    renderSendControls();
    try {
      const record = await api("/batches", {
        method: "POST",
        body: JSON.stringify({
          review: state.review,
          revision_id: revisionId,
          batch_id: pending.batchId,
          comments: pending.comments,
        }),
      });
      upsertBatch(record);
      clearPending(revisionId, pending.batchId);
      clearSentDrafts(pending);
      state.connected = true;
      state.sentBatches.set(revisionId, record.batch_id);
      state.sendMessages.set(revisionId, record.state === "received" ? "Received by the agent." : "Queued by the review service.");
      renderDelivery();
      renderConnection();
    } catch (error) {
      state.connected = false;
      state.sendMessages.set(revisionId, `Send failed. The drafts remain local. Retry or copy them for chat. ${error.message}`);
      renderConnection();
    } finally {
      state.sending = false;
      if (state.selectedId === revisionId) renderDrafts();
    }
  }

  function chatCopy(revisionId, comments) {
    const lines = [`Review ${state.review}`, `Revision ${revisionId}`, ""];
    comments.forEach((comment, index) => {
      lines.push(`Comment ${index + 1}`, `Target ${comment.target}`, comment.text, "");
    });
    return lines.join("\n");
  }

  async function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const input = makeElement("textarea");
    input.value = text;
    input.style.position = "fixed";
    input.style.opacity = "0";
    document.body.append(input);
    input.select();
    const copied = document.execCommand("copy");
    input.remove();
    if (!copied) throw new Error("Copy was unavailable");
  }

  async function copyForChat() {
    const pending = state.pending.get(state.selectedId);
    const comments = pending ? pending.comments : currentDrafts().map((draft) => ({ target: draft.target, text: draft.text }));
    if (!comments.length) return;
    try {
      await copyText(chatCopy(state.selectedId, comments));
      state.sendMessages.set(state.selectedId, "Copied the revision, targets, and comment text for chat.");
    } catch (error) {
      state.sendMessages.set(state.selectedId, `Copy failed. Use Export offline review to keep a chat-copy fallback. ${error.message}`);
    }
    renderSendControls();
  }

  function saveLocalApproval(payload) {
    state.localApprovals.set(payload.approval_id, payload);
    storeValue(approvalKey(payload.approval_id), payload);
  }

  function clearLocalApproval(approvalId) {
    state.localApprovals.delete(approvalId);
    removeValue(approvalKey(approvalId));
  }

  async function recordApproval(payload) {
    if (state.recordingApproval) return;
    state.recordingApproval = true;
    state.approvalMessage = `Recording ${payload.scope} approval ${payload.approval_id}.`;
    saveLocalApproval(payload);
    renderApprovals();
    try {
      const record = await api("/approvals", { method: "POST", body: JSON.stringify(payload) });
      clearLocalApproval(payload.approval_id);
      state.approvals = [...state.approvals.filter((approval) => approval.approval_id !== record.approval_id), record]
        .sort((left, right) => left.seq - right.seq);
      state.connected = true;
      state.approvalMessage = `${record.scope === "feature" ? "Feature approval" : "Product adoption"} recorded with ID ${record.approval_id}.`;
      renderConnection();
    } catch (error) {
      state.connected = false;
      state.approvalMessage = `Local choice only. The service has not recorded approval ${payload.approval_id}. Retry explicitly. ${error.message}`;
      renderConnection();
    } finally {
      state.recordingApproval = false;
    }
    renderApprovals();
  }

  async function cancelProductApproval(approvalId) {
    state.approvalMessage = `Canceling product adoption ${approvalId}.`;
    renderApprovals();
    try {
      await api("/approvals/cancel", {
        method: "POST",
        body: JSON.stringify({ review: state.review, approval_id: approvalId }),
      });
      state.approvals = state.approvals.filter((approval) => approval.approval_id !== approvalId);
      state.approvalMessage = `Product adoption ${approvalId} was canceled. Feature approvals remain recorded.`;
      state.connected = true;
      renderConnection();
    } catch (error) {
      state.approvalMessage = `Cancellation was not recorded. The product adoption remains active. ${error.message}`;
    }
    renderApprovals();
  }

  function renderApprovals() {
    elements.approvalStatus.textContent = state.approvalMessage;
    elements.featureApprovalAction.disabled = state.recordingApproval;
    elements.productApprovalAction.disabled = state.recordingApproval;
    const fragment = document.createDocumentFragment();
    for (const approval of state.approvals) {
      const entry = makeElement("article", "approval-entry");
      entry.append(makeElement("div", "entry-meta", `Recorded ${approval.scope} approval ${approval.approval_id} on ${approval.revision_id}`));
      entry.append(makeElement("p", "entry-text", approval.choice));
      if (approval.scope === "product") {
        entry.append(makeElement("p", "entry-text", `Rule ${approval.rule}`));
        entry.append(makeElement("div", "entry-meta", `Source revision ${approval.source_revision_id}`));
        const cancel = makeElement("button", "", `Cancel product adoption ${approval.approval_id}`);
        cancel.type = "button";
        cancel.addEventListener("click", () => cancelProductApproval(approval.approval_id));
        entry.append(cancel);
      }
      fragment.append(entry);
    }
    for (const approval of state.localApprovals.values()) {
      const entry = makeElement("article", "approval-entry");
      entry.append(makeElement("div", "entry-meta", `Local only ${approval.scope} choice ${approval.approval_id}. Not recorded.`));
      entry.append(makeElement("p", "entry-text", approval.choice));
      const retry = makeElement("button", "", `Retry ${approval.scope} approval ${approval.approval_id}`);
      retry.type = "button";
      retry.addEventListener("click", () => recordApproval(approval));
      entry.append(retry);
      fragment.append(entry);
    }
    if (!state.approvals.length && !state.localApprovals.size) {
      fragment.append(makeElement("p", "muted", "No approvals or local choices on this review."));
    }
    elements.approvalList.replaceChildren(fragment);
  }

  function renderDelivery() {
    const fragment = document.createDocumentFragment();
    for (const batch of state.batches) {
      const entry = makeElement("article", "delivery-entry");
      const status = batch.state === "received" ? "Received" : "Queued";
      entry.append(makeElement("div", "entry-meta", `${status}. Batch ${batch.batch_id} on ${batch.revision_id}. ${batch.comments.length} comments.`));
      const replies = state.replies.filter((reply) => reply.batch_id === batch.batch_id);
      for (const reply of replies) entry.append(makeElement("p", "entry-text", `Reply ${reply.reply_id}. ${reply.text}`));
      fragment.append(entry);
    }
    for (const reply of state.replies.filter((record) => !record.batch_id)) {
      const entry = makeElement("article", "delivery-entry");
      entry.append(makeElement("p", "entry-text", `Reply ${reply.reply_id}. ${reply.text}`));
      fragment.append(entry);
    }
    for (const child of state.children) {
      const entry = makeElement("article", "delivery-entry");
      entry.append(makeElement("div", "entry-meta", `Child ${child.child_revision_id} from ${child.source_revision_id}`));
      entry.append(makeElement("p", "entry-text", child.description));
      fragment.append(entry);
    }
    if (!state.batches.length && !state.replies.length && !state.children.length) {
      fragment.append(makeElement("p", "muted", "No submitted batches, replies, or child revisions."));
    }
    elements.deliveryList.replaceChildren(fragment);
  }

  function exportChatCopy(drafts) {
    const revisions = [...new Set(drafts.map((draft) => draft.revision))];
    return revisions.map((revision) => {
      const comments = drafts.filter((draft) => draft.revision === revision);
      return chatCopy(revision, comments);
    }).join("\n\n");
  }

  function exportDocument(data) {
    const serialized = JSON.stringify(data)
      .replaceAll("<", "\\u003c")
      .replaceAll(">", "\\u003e")
      .replaceAll("&", "\\u0026")
      .replaceAll("\u2028", "\\u2028")
      .replaceAll("\u2029", "\\u2029");
    return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Offline prototype review</title>
<style>
:root{font-family:system-ui,sans-serif;color:#172033;background:#f4f6fa}*{box-sizing:border-box}body{margin:0}main{max-width:1200px;margin:auto;padding:1rem}section{padding:1rem;margin-bottom:1rem;border:1px solid #ccd4e1;border-radius:.6rem;background:#fff}button,select,textarea{font:inherit;min-height:44px}button,select{padding:.6rem;border:1px solid #8996ac;border-radius:.45rem}button:focus-visible,select:focus-visible,textarea:focus-visible,iframe:focus-visible{outline:3px solid #b32b86;outline-offset:3px}textarea{width:100%;padding:.7rem}iframe{width:100%;height:65svh;border:1px solid #aab4c6;background:#fff}.entry{padding:.7rem 0;border-top:1px solid #e0e5ed}.meta{color:#536077;white-space:pre-wrap;overflow-wrap:anywhere}label{display:block;margin:.7rem 0 .3rem;font-weight:650}
</style>
</head>
<body>
<main>
<h1>Offline prototype review</h1>
<p id="summary"></p>
<p>Unsent drafts and this downloaded copy are local to the browser. Service records reflect the export time. Opening this file sends nothing.</p>
<section aria-label="Revision history"><h2>Revision history</h2><div id="history"></div><label for="revision">Revision</label><select id="revision"></select><iframe id="preview" title="Offline revision preview" sandbox="allow-scripts allow-forms"></iframe></section>
<section aria-label="Local drafts"><h2>Local drafts</h2><div id="drafts"></div></section>
<section aria-label="Chat copy"><h2>Chat copy</h2><p>The fallback contains each source revision, target, and comment.</p><label for="chat-copy">Comments for chat</label><textarea id="chat-copy" rows="12" readonly></textarea><button id="copy" type="button">Copy for chat</button><p id="copy-status" role="status"></p></section>
</main>
<script id="review-data" type="application/json">${serialized}</script>
<script>
(()=>{const data=JSON.parse(document.getElementById("review-data").textContent);const byId=(id)=>document.getElementById(id);const text=(tag,value,className)=>{const node=document.createElement(tag);node.textContent=value;if(className)node.className=className;return node};byId("summary").textContent="Review "+data.review+". Exported "+data.exportedAt+(data.stale?" from the last loaded service snapshot.":"");const history=byId("history");for(const revision of data.revisions){const entry=text("div","","entry");entry.append(text("div",revision.revision_id+". "+revision.title,"meta"));entry.append(text("div","Parent "+(revision.parent_revision_id||"none"),"meta"));history.append(entry);const option=text("option",revision.title+" ("+revision.revision_id+")");option.value=revision.revision_id;byId("revision").append(option)}const show=()=>{const revision=data.revisions.find((item)=>item.revision_id===byId("revision").value);byId("preview").srcdoc=revision?revision.html:"<p>No revisions.</p>"};byId("revision").addEventListener("change",show);show();if(!data.drafts.length)byId("drafts").append(text("p","No available drafts."));for(const draft of data.drafts){const entry=text("div","","entry");entry.append(text("div",draft.revision+" target "+draft.target,"meta"));entry.append(text("p",draft.text));byId("drafts").append(entry)}byId("chat-copy").value=data.chatCopy||"No available drafts.";byId("copy").addEventListener("click",async()=>{try{byId("chat-copy").select();await navigator.clipboard.writeText(byId("chat-copy").value);byId("copy-status").textContent="Copied for chat."}catch(error){byId("chat-copy").focus();byId("chat-copy").select();byId("copy-status").textContent="Select and copy the text manually."}});})();
</script>
</body>
</html>`;
  }

  async function exportReview() {
    let snapshot = {
      review: state.review,
      effort: state.effort,
      revisions: state.revisions,
      batches: state.batches,
      replies: state.replies,
      children: state.children,
      approvals: state.approvals,
    };
    let stale = true;
    elements.sendAction.disabled = true;
    state.sendMessages.set(state.selectedId, "Preparing the standalone export.");
    renderSendControls();
    try {
      snapshot = await api(reviewQuery("/export"));
      stale = false;
    } catch (error) {
      stale = true;
    }
    const drafts = Array.from(state.drafts.values()).flat().map((draft) => ({ ...draft }));
    const data = {
      ...snapshot,
      exportedAt: new Date().toISOString(),
      stale,
      drafts,
      chatCopy: exportChatCopy(drafts),
    };
    const blob = new Blob([exportDocument(data)], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = makeElement("a");
    link.href = url;
    link.download = `prototype-review-${state.review.replace(/[^a-zA-Z0-9_-]/g, "-")}.html`;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    state.sendMessages.set(state.selectedId, stale
      ? "Exported the last loaded service record with the current local drafts."
      : "Exported the full service record with the current local drafts.");
    renderSendControls();
  }

  function selectRevision(revisionId) {
    state.selectedId = revisionId;
    state.compareView = "selected";
    renderPreview();
    renderDrafts();
  }

  function bindEvents() {
    elements.reviewForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const review = elements.reviewId.value.trim();
      if (!review) return;
      state.review = review;
      state.selectedId = null;
      state.connected = false;
      loadLocalState();
      elements.reviewApp.hidden = false;
      const url = new URL(window.location.href);
      url.searchParams.set("review", review);
      window.history.replaceState({}, "", url);
      renderConnection();
      await poll();
      renderRevisionOptions();
      renderPreview();
      renderDrafts();
      renderDelivery();
      renderApprovals();
    });
    elements.revisionSelect.addEventListener("change", () => selectRevision(elements.revisionSelect.value));
    elements.previewAction.addEventListener("click", () => {
      state.compare = false;
      state.commentMode = false;
      renderPreview();
      elements.previewSection.scrollIntoView({ block: "start" });
    });
    elements.commentAction.addEventListener("click", () => {
      state.commentMode = !state.commentMode;
      renderPreview();
    });
    elements.compareAction.addEventListener("click", () => {
      state.compare = !state.compare;
      state.commentMode = false;
      renderPreview();
    });
    elements.approveAction.addEventListener("click", () => {
      elements.approvalPanel.scrollIntoView({ block: "start" });
      elements.featureChoice.focus();
    });
    elements.listenAction.addEventListener("click", () => {
      state.listening = !state.listening;
      elements.listenAction.setAttribute("aria-pressed", String(state.listening));
      elements.listenAction.textContent = state.listening ? "Pause updates" : "Resume updates";
      renderConnection();
      if (state.listening) poll();
    });
    elements.showParent.addEventListener("click", () => {
      state.compareView = "parent";
      renderPreview();
    });
    elements.showSelected.addEventListener("click", () => {
      state.compareView = "selected";
      renderPreview();
    });
    elements.sendAction.addEventListener("click", sendBatch);
    elements.retryAction.addEventListener("click", sendBatch);
    elements.copyAction.addEventListener("click", copyForChat);
    elements.exportAction.addEventListener("click", exportReview);
    elements.featureApprovalAction.addEventListener("click", () => {
      if (!state.selectedId || !elements.featureChoice.value.trim()) {
        state.approvalMessage = "Select a revision and name the feature choice.";
        renderApprovals();
        return;
      }
      recordApproval({
        review: state.review,
        approval_id: crypto.randomUUID(),
        revision_id: state.selectedId,
        choice: elements.featureChoice.value,
        scope: "feature",
      });
    });
    elements.productApprovalAction.addEventListener("click", () => {
      if (!state.selectedId || !elements.featureChoice.value.trim() || !elements.productRule.value.trim()) {
        state.approvalMessage = "Select a revision, name the choice, and write the reusable rule.";
        renderApprovals();
        return;
      }
      recordApproval({
        review: state.review,
        approval_id: crypto.randomUUID(),
        revision_id: state.selectedId,
        choice: elements.featureChoice.value,
        scope: "product",
        rule: elements.productRule.value,
      });
    });
    window.addEventListener("message", (event) => {
      if (!state.commentMode || event.source !== elements.previewFrame.contentWindow) return;
      if (!event.data || event.data.type !== "prototype-review-target" || typeof event.data.target !== "string") return;
      addDraft(event.data.target);
    });
  }

  function initialize() {
    Object.assign(elements, {
      reviewForm: byId("review-form"),
      reviewId: byId("review-id"),
      reviewApp: byId("review-app"),
      connectionStatus: byId("connection-status"),
      storageNote: byId("storage-note"),
      revisionSelect: byId("revision-select"),
      previewAction: byId("preview-action"),
      commentAction: byId("comment-action"),
      compareAction: byId("compare-action"),
      approveAction: byId("approve-action"),
      listenAction: byId("listen-action"),
      actionNote: byId("action-note"),
      previewSection: byId("preview-section"),
      frames: byId("frames"),
      previewFrame: byId("preview-frame"),
      compareFrame: byId("compare-frame"),
      selectedCaption: byId("selected-caption"),
      parentCaption: byId("parent-caption"),
      parentFrame: byId("parent-frame"),
      compareControls: byId("compare-controls"),
      showParent: byId("show-parent"),
      showSelected: byId("show-selected"),
      draftList: byId("draft-list"),
      emptyDrafts: byId("empty-drafts"),
      sendAction: byId("send-action"),
      retryAction: byId("retry-action"),
      copyAction: byId("copy-action"),
      exportAction: byId("export-action"),
      sendStatus: byId("send-status"),
      approvalPanel: byId("approval-panel"),
      featureChoice: byId("feature-choice"),
      productRule: byId("product-rule"),
      featureApprovalAction: byId("feature-approval-action"),
      productApprovalAction: byId("product-approval-action"),
      approvalStatus: byId("approval-status"),
      approvalList: byId("approval-list"),
      deliveryList: byId("delivery-list"),
    });
    bindEvents();
    renderStorageNote();
    const review = new URL(window.location.href).searchParams.get("review");
    if (review) {
      elements.reviewId.value = review;
      elements.reviewForm.requestSubmit();
    }
    window.setInterval(poll, 1500);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialize, { once: true });
  } else {
    initialize();
  }
})();
