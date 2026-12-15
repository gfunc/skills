#!/usr/bin/env bash
# lib-kimi.sh: load/context/negative/smoke/transcript stages for kimi-code 2.3.0.
#
# The production adapter is the manifest's systemPromptPath
# (./references/adapters/kimi.md), and the manifest's sessionStart.skill
# injects the poteto-mode skill at session start. The no-key surface is the
# mock model request: the adapter line must be present in the system message,
# the production <plugin_session_start block must name poteto-mode, and the
# named profile must exist in the managed copy. Nothing here edits the
# installed manifest to make the proof pass.

harness_prepare() {
  export KIMI_CODE_HOME="$HOME/.kimi-code"
  mkdir -p "$KIMI_CODE_HOME"
  cat > "$KIMI_CODE_HOME/config.toml" <<EOF
default_model = "mock/mock-1"

[providers.mock]
type = "openai"
base_url = "$(mock_base_url)"
api_key_env = "MOCK_API_KEY"

[models."mock/mock-1"]
provider = "mock"
model = "mock-1"
max_context_size = 128000
EOF
  export MOCK_API_KEY="${MOCK_API_KEY:-rig-mock}"
  export KIMI_DISABLE_TELEMETRY=1
}

kimi_plugin_root_for() {
  python3 - "$1" <<'PY'
import json, os, sys
home = sys.argv[1]
reg = json.load(open(os.path.join(home, "plugins/installed.json")))
entry = next((p for p in reg.get("plugins", []) if p.get("id") == "gfunc-skills"), None)
if not entry or entry.get("enabled") is not True or not entry.get("root"):
    sys.exit(1)
print(entry["root"])
PY
}

# kimi_listing_for <home> <out> — inventory only: registry entry, managed
# manifest, and skill directories. Deliberately not a context assertion.
kimi_listing_for() {
  local home="$1" out="$2"
  python3 - "$home" >"$out" 2>&1 <<'PY'
import json, os, sys
home = sys.argv[1]
reg = json.load(open(os.path.join(home, "plugins/installed.json")))
entry = next((p for p in reg.get("plugins", []) if p.get("id") == "gfunc-skills"), None)
assert entry and entry.get("enabled") is True, "gfunc-skills missing or disabled in installed.json"
root = entry["root"]
assert os.path.isfile(os.path.join(root, "kimi.plugin.json")), "managed copy missing kimi.plugin.json"
skills = sorted(d for d in os.listdir(os.path.join(root, "skills"))
                if os.path.isfile(os.path.join(root, "skills", d, "SKILL.md")))
assert skills, "managed copy has no skills"
print("installed.json: gfunc-skills enabled, root=" + root)
print("skills (%d): %s" % (len(skills), ", ".join(skills)))
PY
}

# kimi_probe_context <home> <cwd> <plain-out>
kimi_probe_context() {
  local home="$1" cwd="$2" out="$3"
  : > /tmp/mock-llm/requests.log
  ( cd "$cwd" && KIMI_CODE_HOME="$home" timeout 180 kimi -p \
      "Reply with exactly OK." --output-format text ) >"$out.session" 2>&1 || true
  extract_context /tmp/mock-llm/requests.log "$out"
}

kimi_install_neg() {
  local pack="$1" home="$2" log="$3"
  rm -rf "$home"
  mkdir -p "$home"
  cp "$KIMI_CODE_HOME/config.toml" "$home/config.toml"
  KIMI_CODE_HOME="$home" scripts/install --harness kimi --pack-root "$pack" >"$log" 2>&1
}

harness_load() {
  local ver out again before after listing name
  ver="$(kimi --version 2>&1 | head -1)"
  out="$OUT/kimi-inventory.txt"
  if ! kimi_listing_for "$KIMI_CODE_HOME" "$out"; then
    fail load "inventory invalid: $(tail -1 "$out")"
    return
  fi
  before="$(sha256sum "$KIMI_CODE_HOME/plugins/installed.json" | awk '{print $1}')"
  if ! again="$(scripts/install --harness kimi 2>&1)"; then
    fail load "reinstall failed: $(printf '%s\n' "$again" | tail -1)"
    return
  fi
  after="$(sha256sum "$KIMI_CODE_HOME/plugins/installed.json" | awk '{print $1}')"
  [ "$before" = "$after" ] || { fail load "reinstall changed installed.json"; return; }
  # Registered profiles: an unknown --agent must error naming every registered
  # profile, which proves the manifest's agents directory reached the CLI.
  listing="$OUT/kimi-agent-listing.txt"
  ( cd /pack && KIMI_CODE_HOME="$KIMI_CODE_HOME" timeout 60 kimi \
      --agent not-an-agent -p "Reply OK" --output-format text ) >"$listing" 2>&1 || true
  for name in poteto-agent comment-sicko frontend-designer; do
    grep -qF "$name" "$listing" \
      || { fail load "unknown --agent error does not list $name: $(tail -1 "$listing")"; return; }
  done
  ok load "cli=$ver; inventory valid; reinstall idempotent ($(sed -n '2p' "$out")); unknown --agent error lists all three registered profiles"
}

harness_context() {
  local managed out child
  managed="$(kimi_plugin_root_for "$KIMI_CODE_HOME")" \
    || { fail context "installed.json has no enabled managed root"; matrix plugin-direct FAIL "no managed root"; return; }

  # Static contract check on the managed copy's content; it does not prove
  # runtime behavior.
  assert_grep context "kimi profile contract" "$managed/references/harnesses/kimi.md" \
    "## Waiting and notifications"
  assert_grep context "kimi profile contract" "$managed/references/harnesses/kimi.md" \
    "## Goal mode"

  # Static routing contract checks on the managed copy.
  assert_grep context "blueprint playbook" "$managed/skills/poteto-mode/playbooks/blueprint.md" "### Blueprint"
  assert_grep context "blueprint trigger" "$managed/skills/poteto-mode/SKILL.md" "blueprint this spec"
  assert_grep context "blueprint route" "$managed/skills/poteto-mode/SKILL.md" "Blueprint"
  assert_grep context "to-spec handoff" "$managed/skills/to-spec/SKILL.md" "/poteto-mode"
  assert_not_grep context "to-spec auto-continuation" "$managed/skills/to-spec/SKILL.md" "The chain then continues without further user calls"

  ensure_mock || { matrix plugin-direct FAIL "mock unavailable"; return; }

  out="$OUT/kimi-context.txt"
  kimi_probe_context "$KIMI_CODE_HOME" /pack "$out"
  if assert_context_artifact context "plugin" "$out" kimi "$managed"; then
    matrix plugin-direct PASS "systemPromptPath adapter in the mock model request; profile=$managed/references/harnesses/kimi.md"
    ok context "plugin-direct: adapter line and kimi profile marker arrived without a test overlay"
  else
    matrix plugin-direct FAIL "adapter/profile assertion failed"
  fi

  # Production session-start injection: the manifest's sessionStart.skill must
  # appear in the same no-key mock request as a <plugin_session_start block
  # naming poteto-mode. This is a content assertion on the request artifact,
  # not an inventory check.
  assert_grep context "session-start injection" "$out" "<plugin_session_start"
  assert_grep context "session-start skill name" "$out" "poteto-mode"

  # Child pre-check: kimi --agent starts a custom agent template. The template
  # receives the plugin adapter through the ${plugin_sections} template line
  # the generated harness-agents/kimi/poteto-agent.md retains, so the no-key
  # --agent probe is expected to pass.
  : > /tmp/mock-llm/requests.log
  ( cd /pack && KIMI_CODE_HOME="$KIMI_CODE_HOME" timeout 180 kimi \
      --agent poteto-agent -p "Reply with exactly OK." --output-format text ) \
    >"$OUT/kimi-child-session.out" 2>&1 || true
  extract_context /tmp/mock-llm/requests.log "$OUT/kimi-child.txt"
  if grep -qF "harness=kimi" "$OUT/kimi-child.txt" 2>/dev/null; then
    matrix plugin-child PASS "custom agent template received the plugin adapter through its retained \${plugin_sections} template line"
    ok context "plugin-child: custom agent template received the adapter"
  else
    matrix plugin-child FAIL "custom agent template lost the adapter; harness-agents/kimi/poteto-agent.md must retain \${plugin_sections}"
  fi

  kimi_nested_reviewer_probe "$managed"

  clone_positive context kimi /pack
  clone_shared context /pack
  matrix clone-child MANUAL "parent-supplied profile line; no headless delegated spawn in this rig"
}

harness_negative() {
  local neg home out managed

  clone_negative negative kimi /pack

  # Plugin-level missing profile: install the complete pack, then remove the
  # active profile from the managed copy. The installer has already checked
  # the copy, so this isolates the adapter/reader behavior.
  home="$HOME/.kimi-code-neg-missing"
  kimi_install_neg /pack "$home" "$OUT/kimi-neg-missing-install.txt" \
    || { fail negative "negative install failed: $(tail -1 "$OUT/kimi-neg-missing-install.txt")"; return; }
  managed="$(kimi_plugin_root_for "$home")" || { fail negative "negative managed root missing"; return; }
  rm -f "$managed/references/harnesses/kimi.md"
  out="$OUT/kimi-neg-missing-context.txt"
  kimi_probe_context "$home" /pack "$out"
  expect_context_rejected negative "missing-profile" "$out" kimi "$managed" || return
  grep -q "profile missing" "$OUT/context-reason-missing-profile.txt" \
    || { fail negative "missing-profile control did not name the missing profile"; return; }

  # Installer-level check: a source pack missing a profile must stop with the
  # missing path, never install a partial copy silently.
  neg="/tmp/kimi-neg-missing-src"
  copy_pack /pack "$neg"
  rm -f "$neg/references/harnesses/kimi.md"
  if kimi_install_neg "$neg" "$HOME/.kimi-code-neg-missing-src" "$OUT/kimi-neg-missing-src-install.txt"; then
    fail negative "installer accepted a pack missing references/harnesses/kimi.md"
    return
  fi
  if grep -q "missing: references/harnesses/kimi.md" "$OUT/kimi-neg-missing-src-install.txt"; then
    ok negative "installer stopped on a missing profile: $(tail -1 "$OUT/kimi-neg-missing-src-install.txt")"
  else
    fail negative "installer failed without naming the missing profile: $(tail -1 "$OUT/kimi-neg-missing-src-install.txt")"
    return
  fi

  # Listing-only control: inventory stays valid while the adapter artifact is
  # removed from the manifest.
  neg="/tmp/kimi-neg-noadapter"
  copy_pack /pack "$neg"
  python3 - "$neg/kimi.plugin.json" <<'PY'
import json, sys
path = sys.argv[1]
data = json.load(open(path))
data.pop("systemPromptPath", None)
json.dump(data, open(path, "w"), indent=2)
PY
  home="$HOME/.kimi-code-neg-noadapter"
  kimi_install_neg "$neg" "$home" "$OUT/kimi-neg-noadapter-install.txt" \
    || { fail negative "negative install failed: $(tail -1 "$OUT/kimi-neg-noadapter-install.txt")"; return; }
  managed="$(kimi_plugin_root_for "$home")" || { fail negative "negative managed root missing"; return; }
  out="$OUT/kimi-neg-noadapter-context.txt"
  kimi_probe_context "$home" /pack "$out"
  expect_context_rejected negative "listing-only" "$out" kimi "$managed" || return
  kimi_listing_for "$home" "$OUT/kimi-listing-only-inventory.txt" \
    || { fail negative "listing-only inventory unexpectedly failed"; return; }
  listing_is_not_proof negative "$OUT/kimi-listing-only-inventory.txt" "$OUT/context-reason-listing-only.txt"

  # Poisoned other-harness profiles in the installed copy must not reach the
  # active context.
  neg="/tmp/kimi-neg-poison"
  copy_pack /pack "$neg"
  poison_other_profiles "$neg" kimi
  home="$HOME/.kimi-code-neg-poison"
  kimi_install_neg "$neg" "$home" "$OUT/kimi-neg-poison-install.txt" \
    || { fail negative "poison install failed: $(tail -1 "$OUT/kimi-neg-poison-install.txt")"; return; }
  managed="$(kimi_plugin_root_for "$home")" || { fail negative "poison managed root missing"; return; }
  out="$OUT/kimi-neg-poison-context.txt"
  kimi_probe_context "$home" /pack "$out"
  if assert_context_artifact negative "poison" "$out" kimi "$managed"; then
    ok negative "poison control: other-harness profiles were not selected"
  fi
}

harness_smoke() {
  local out report
  ensure_mock || return
  : > /tmp/mock-llm/requests.log
  out="$OUT/smoke.txt"
  ( cd /pack && timeout 180 kimi -p \
      "Reply with exactly OK." --output-format text >"$out" 2>&1 ) || true
  if ! grep -q "SMOKE_OK" "$out" 2>/dev/null; then
    fail smoke "mock model call did not complete: $(tail -1 "$out")"
    return
  fi
  extract_context /tmp/mock-llm/requests.log "$OUT/kimi-smoke-context.txt"
  assert_context_artifact smoke "smoke" "$OUT/kimi-smoke-context.txt" kimi \
    "$(kimi_plugin_root_for "$KIMI_CODE_HOME")" || return
  ok smoke "mock model call completed and the production adapter was in the request"
}

kimi_comment_sicko_contract() {
  local managed="$1"
  python3 - "$managed/harness-agents/kimi/poteto-agent.md" "$managed/harness-agents/kimi/comment-sicko.md" "$managed/skills/no-comments/SKILL.md" <<'PY'
from pathlib import Path
import sys
poteto, sicko, skill = (Path(path).read_text() for path in sys.argv[1:])
assert 'subagents: coder, explore, plan, comment-sicko' in poteto, 'poteto-agent must allow the three default types and comment-sicko'
assert 'subagents: *' not in poteto, 'poteto-agent must not allow every child type'
assert 'name: comment-sicko' in sicko, 'comment-sicko agent registration is missing'
assert 'disallowedTools: Agent, AgentSwarm' in sicko, 'comment-sicko must be a leaf reviewer'
assert 'subagents: ""' in sicko, 'comment-sicko must not delegate another reviewer'
assert 'subagent_type: "comment-sicko"' in skill, 'no-comments does not select the registered type'
print('comment-sicko: registered leaf, exact poteto-agent allowlist, explicit no-comments type')
PY
}

kimi_nested_reviewer_probe() {
  local managed="$1" out report
  out="$OUT/kimi-comment-sicko.txt"
  report="$OUT/kimi-comment-sicko-wire.jsonl"
  if [ -z "${KIMI_COMMENT_SICKO_MODEL:-}" ]; then
    kimi_comment_sicko_contract "$managed" || { fail context "comment-sicko registration or allowlist contract failed"; return; }
    skip context "comment-sicko nested spawn needs KIMI_COMMENT_SICKO_MODEL; managed copy declares the exact allowlist"
    return
  fi
  ( cd /pack && timeout "${KIMI_COMMENT_SICKO_TIMEOUT:-180}" kimi --agent poteto-agent \
      -m "$KIMI_COMMENT_SICKO_MODEL" --skills-dir "$managed/skills" \
      -p 'Read /pack/skills/poteto-mode/SKILL.md in full, including its Principles section, before any work. Read /pack/references/harnesses/kimi.md before harness-dependent work. Call Agent exactly once with subagent_type "comment-sicko", description "Read-only nested reviewer probe", and a prompt to review /pack/docker/rig/lib-kimi.sh without editing it or spawning another agent. Do not substitute another type or review it yourself. Report the result verbatim.' \
      --output-format text ) >"$out" 2>&1 || true
  f="$(newest_file "$KIMI_CODE_HOME/sessions" 'wire.jsonl')"
  [ -n "$f" ] || { fail context "comment-sicko nested probe has no wire.jsonl: $(tail -1 "$out")"; return; }
  cp "$f" "$report"
  python3 - "$KIMI_CODE_HOME/sessions" <<'PY'
import json
from pathlib import Path
import sys
records = []
for path in Path(sys.argv[1]).glob('*/*/agents/*/wire.jsonl'):
    for line in path.read_text().splitlines():
        record = json.loads(line)
        if record.get('type') == 'subagent.spawned':
            records.append(record)
assert any(record.get('subagentName') == 'comment-sicko' for record in records), 'no spawned comment-sicko in nested probe'
PY
  if [ "$?" -ne 0 ]; then
    fail context "comment-sicko nested spawn not recorded: $(tail -1 "$out")"
    return
  fi
  ok context "comment-sicko spawned from poteto-agent with model=$KIMI_COMMENT_SICKO_MODEL; wire=$report"
}

harness_transcript() {
  local f report
  f="$(newest_file "$KIMI_CODE_HOME/sessions" 'wire.jsonl')"
  if [ -z "$f" ]; then
    fail transcript "no wire.jsonl under $KIMI_CODE_HOME/sessions"
    return
  fi
  cp "$f" "$OUT/"
  report="$OUT/kimi-trail-report.txt"
  if timeout 60 python3 "$RIG/trail_report.py" kimi "$f" >"$report" 2>&1; then
    ok transcript "$(sed -n '1p;/^adapter_line:/p;/^models:/p' "$report" | tr '\n' ' ' | sed 's/  */ /g')"
  else
    fail transcript "trail reader: $(tail -1 "$report")"
  fi
}

harness_finish() {
  cp /tmp/mock-llm/requests.log "$OUT/mock-requests.log" 2>/dev/null || true
}

break_install() { mv /pack/kimi.plugin.json /pack/kimi.plugin.json.hidden; }
break_load() {
  python3 - "$KIMI_CODE_HOME" <<'PY'
import json, os, sys
p = os.path.join(os.environ["KIMI_CODE_HOME"], "plugins/installed.json")
o = json.load(open(p))
for e in o.get("plugins", []):
    if e.get("id") == "gfunc-skills":
        e["enabled"] = False
json.dump(o, open(p, "w"), indent=2)
PY
}
break_context() { rm -f "$KIMI_CODE_HOME/plugins/managed/gfunc-skills/references/adapters/kimi.md"; }
break_negative() { echo "RIG_BREAK: kimi negative stage corrupted"; rm -rf /tmp/kimi-neg-missing /tmp/kimi-neg-noadapter /tmp/kimi-neg-poison; }
break_smoke() { rm -rf "$KIMI_CODE_HOME/plugins/managed/gfunc-skills/skills/sharpen"; }
break_transcript() { newest_file "$KIMI_CODE_HOME/sessions" 'wire.jsonl' | xargs -r truncate -s 0; }
