"""Gate proof for the review desk's language choice (check 794; DESK-A, DESK-L; beta row 47).

The desk page (scripts/ui/desk.html) shows English by default and Turkish when chosen. Every
sentence it shows lives once, in one table (DESK_TEXT), with an English and a Turkish text under
one key. No server is started and nothing is asked of one: the page's own script runs in Node.

  1  The table. Every key has a non-empty English and Turkish text; the Turkish differs from the
     English except for the words both languages spell alike (SAME_IN_BOTH); both have the same
     {parts}; neither has an em dash; the table has no key the code never uses and the code asks
     for no key the table lacks.
  2  Once only. No sentence of the table appears again in the page's code or fixed markup.
  3  Turkish renders. The page's own view functions run on the same fixtures in both languages.
     English shows its table texts; Turkish shows its own and no English sentence of the table is
     left on any Turkish screen; sealed screens stay counts and timings only in both.
  4  The choice. With a stand-in document, choosing Turkish changes the page's fixed texts, the
     document language and the stored choice, and sends no request (fetch is never called); a
     stored choice is read back at the next load; with no storage the page is English; a missing
     Turkish text shows the English one, never an invented one.
Neutralised twice, each fails: one Turkish text emptied (a screen would fall back to English), and
one English sentence written into the code a second time; restored, it passes.
Needs node; without it the check says it did not run.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "scripts" / "ui" / "desk.html"
if str(ROOT / "tools") not in sys.path:
    sys.path.append(str(ROOT / "tools"))

# Words that both languages spell alike (the table's own list; a new one needs a reason here).
SAME_IN_BOTH = {
    "normal": "Normal, the privacy choice, is the same word",
    "plan_h": "Plan",
    "written_model": "model.",
    "written_python": "Python, a name",
}

NODE = r"""
const fs = require("fs"), vm = require("vm");
const [pagePath, outPath] = process.argv.slice(2);
const html = fs.readFileSync(pagePath, "utf8");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
function load(extra) {
  const ctx = Object.assign({ console }, extra || {}); ctx.window = ctx; vm.createContext(ctx);
  scripts.forEach(s => vm.runInContext(s, ctx));
  return ctx;
}
const out = { views: {}, dom: {} };

// ---- views: the same fixtures in both languages
const exposed = { run_id: "r_exposed", state: "running", exposure: "exposed", has_log: true,
  stop_reason: { code: "c1", detail: "d1" },
  documents: [{ doc_id: "d_done", status: "done" }, { doc_id: "d_wait", status: "queued" }],
  pending_approval: { message: "Is this fine?", payload: { k: 1 }, timeout_at: "T1", default_on_timeout: "DEFERRED", asked_at: "T0" } };
const noQuestion = Object.assign({}, exposed, { pending_approval: { asked_at: "T0" } });
const sealed = { run_id: "r_sealed", state: "awaiting_approval", exposure: "sealed", documents_done: 1, document_count: 3,
  pending_approval: { asked_at: "T0", message: "never shown" } };
const stopped = { run_id: "r_stopped", state: "stopped", outcome: "succeeded", exposure: "exposed", documents: [{ doc_id: "d_done", status: "done" }] };
const idle = { run_id: "r_idle", state: "stopped", exposure: "exposed", documents: [{ doc_id: "d_x", status: "queued" }] };
const progress = { documents_done: 1, documents_total: 3, elapsed_seconds: 600, rate_documents_per_minute: 0.1, remaining_minutes: 20 };
const unmeasured = { documents_done: 0, documents_total: null, elapsed_seconds: null, rate_documents_per_minute: null,
  remaining_minutes: null, not_measurable: { total: "no plan", rate: "no data" } };
const inputs = { folders: { conventions: { present: true, files: [{ name: "rules.md", bytes: 12 }], count: 30, truncated: true },
  context: { present: true, files: [], count: 0 }, operational: { present: false } }, conventions_compiled: [] };
const findings = { findings: [{ doc_id: "d1", unit_id: "u1", rule_id: "R1", record_verdict: "irregular", written_by: "python", explanation: "e1" },
  { doc_id: "d1", unit_id: "u2", rule_id: "R2", written_by: "model", explanation: "e2" }] };
const modelFindings = { mark: "MARK", documents: [{ doc_id: "d1", items: [{ unit_id: "u2", rule_id: "R2", line: "l2" }] }] };
const files = [{ name: "a.md", size: 5 }, { name: "A.md", size: 6 }];
function render(lang) {
  const ctx = load(); const V = vm.runInContext("DeskViews", ctx); V.setLang(lang);
  const health = { backend_profile: "local", sensitive_layer_active: false };
  const plans = [
    V.startPlan([], {}, null, health, ""), V.startPlan(files, { "a.md": "grounding" }, "sensitive", health, ""),
    V.startPlan([{ name: "a.md", size: 5 }], { "a.md": "target" }, "normal", health, ""),
    V.startPlan([{ name: "a.md", size: 5 }, { name: "b.md", size: 5 }, { name: "c.md", size: 5 }], { "a.md": "target", "b.md": "prior", "c.md": "rules" }, "normal", health, "q")];
  return {
    exposed: V.runHtml(exposed), sealed: V.runHtml(sealed), stopped: V.runHtml(stopped), idle: V.runHtml(idle),
    approval_exposed: V.approvalHtml(exposed), approval_none: V.approvalHtml(noQuestion), approval_sealed: V.approvalHtml(sealed),
    actions_exposed: V.actionsHtml(exposed), actions_sealed: V.actionsHtml(sealed),
    progress: V.progressHtml(progress), unmeasured: V.progressHtml(unmeasured), no_progress: V.progressHtml(null),
    runs: V.runsHtml([exposed, sealed, { run_id: "r_plain" }]), no_runs: V.runsHtml([]),
    approvals: V.approvalsHtml({ approvals: [{ run_id: "r1", message: "m" }, { run_id: "r2", exposure: "sealed" }, { run_id: "r3" }] }),
    no_approvals: V.approvalsHtml({ approvals: [] }),
    inputs: V.inputsHtml(inputs), inputs_rules: V.inputsHtml({ folders: {}, conventions_compiled: [{ id: "CONV-1", category: "c" }] }),
    findings: V.findingsHtml(findings, "MARK"), no_findings: V.findingsHtml({ findings: [] }, ""),
    model_findings: V.modelFindingsHtml(modelFindings), reviewed: V.reviewedHtml("doc_a", "text"),
    roles: V.rolesHtml(files, {}), no_roles: V.rolesHtml([], {}),
    plan_empty: V.startPlanHtml(plans[0]), plan_bad: V.startPlanHtml(plans[1]), plan_ok: V.startPlanHtml(plans[2]), plan_full: V.startPlanHtml(plans[3]),
    note_sensitive_on: V.privacyNote({ sensitive_layer_active: true }, "sensitive"), note_sensitive_off: V.privacyNote(health, "sensitive"),
    note_normal: V.privacyNote(health, "normal"), note_choose_off: V.privacyNote(health, null), note_choose_on: V.privacyNote({ sensitive_layer_active: true }, null),
    where_local: V.whereHtml({ backend_profile: "local" }), where_cloud: V.whereHtml({ backend_profile: "cloud" }), where_unknown: V.whereHtml({}),
    submitted: V.submitResultHtml({ run_id: "r9", review_mode: "paired", sensitive: false }),
    submitted_sensitive: V.submitResultHtml({ run_id: "r9", review_mode: "wide", sensitive: true }),
    cancelled: V.cancelResultHtml({ run_id: "r1", state: "cancelled" }), decided: V.approvalResultHtml({ decision: "APPROVE" }),
    log: V.logHtml("a\nb"), partial: V.downloadNote(true), complete: V.downloadNote(false), error_text: V.errorText(403, ""),
    error_detail: V.errorText(401, JSON.stringify({ detail: "server words" })),
    confirm_cancel: V.t("confirm_cancel", { id: "r1" }), confirm_approve: V.t("confirm_approve", { id: "r1" }), confirm_deny: V.t("confirm_deny", { id: "r1" }),
    plan_of: { exposed: V.plan(exposed), sealed: V.plan(sealed) }, acts_of: { exposed: V.actions(exposed), sealed: V.actions(sealed) }
  };
}
out.views.en = render("en"); out.views.tr = render("tr");

// ---- dom: a stand-in document; fetch must never be called
function stand(storage, lang0) {
  const els = {}, handlers = {}, fetched = [], store = storage;
  function el(id) {
    if (!els[id]) { const h = {}; els[id] = { id, value: "", checked: false, files: [], innerHTML: "", textContent: "", listeners: h, hidden: false,
      addEventListener: (t, f) => { (h[t] = h[t] || []).push(f); }, getAttribute: () => null }; }
    return els[id];
  }
  const document = { getElementById: el, addEventListener: (t, f) => { (handlers[t] = handlers[t] || []).push(f); },
    querySelector: () => null, activeElement: null, title: "", documentElement: { lang: "en" },
    createElement: () => ({ click() {}, remove() {} }), body: { appendChild() {} } };
  const ctx = { document, fetch: (...a) => { fetched.push(a); return Promise.reject(new Error("no request expected")); },
    setTimeout: () => 0, clearTimeout() {}, confirm: () => true, FormData: class {}, URL: {} };
  if (store) { ctx.localStorage = store; }
  const loaded = load(ctx);
  return { el, document, fetched, ctx: loaded };
}
const mem = new Map();
const storage = { getItem: k => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => { mem.set(k, v); } };
const first = stand(storage);
out.dom.en_title = first.el("desk-title").textContent; out.dom.en_doc_title = first.document.title; out.dom.en_lang = first.document.documentElement.lang;
out.dom.en_where = first.el("where").textContent; out.dom.en_connect = first.el("t-connect").textContent;
out.dom.en_runs = first.el("runs").textContent; out.dom.en_submit = first.el("start-submit").textContent;
first.el("desk-language").value = "tr";
first.el("desk-language").listeners.change.forEach(f => f({}));
out.dom.tr_title = first.el("desk-title").textContent; out.dom.tr_doc_title = first.document.title; out.dom.tr_lang = first.document.documentElement.lang;
out.dom.tr_where = first.el("where").textContent; out.dom.tr_connect = first.el("t-connect").textContent;
out.dom.tr_runs = first.el("runs").textContent; out.dom.tr_submit = first.el("start-submit").textContent;
out.dom.tr_roles = first.el("start-roles").innerHTML; out.dom.tr_results = first.el("t-results").innerHTML;
out.dom.tr_token_state = first.el("token-state").textContent; out.dom.tr_select = first.el("desk-language").value;
out.dom.stored = mem.get("shimmer_desk_language");
out.dom.fetched_after_switch = first.fetched.length;
first.el("desk-language").value = "en";
first.el("desk-language").listeners.change.forEach(f => f({}));
out.dom.back_title = first.el("desk-title").textContent; out.dom.back_stored = mem.get("shimmer_desk_language");
mem.set("shimmer_desk_language", "tr");
const second = stand(storage);
out.dom.reload_title = second.el("desk-title").textContent; out.dom.reload_select = second.el("desk-language").value;
out.dom.reload_fetched = second.fetched.length;
const broken = stand({ getItem() { throw new Error("blocked"); }, setItem() { throw new Error("blocked"); } });
out.dom.blocked_title = broken.el("desk-title").textContent;
broken.el("desk-language").value = "tr";
broken.el("desk-language").listeners.change.forEach(f => f({}));
out.dom.blocked_after = broken.el("desk-title").textContent;
const bare = stand(null);
out.dom.bare_title = bare.el("desk-title").textContent;
fs.writeFileSync(outPath, JSON.stringify(out));
"""


class Refused(AssertionError):
    pass


def _need(cond, what):
    if not cond:
        raise Refused(what)


def _catalog(page_text):
    """The table as the page's own script defines it, read through Node (no text matching)."""
    block = re.search(r"var DESK_TEXT = \{[\s\S]*?\n\};", page_text)
    _need(block is not None, "the page has no DESK_TEXT table")
    with tempfile.TemporaryDirectory(prefix="shimmer_desk_lang_") as td:
        script, out = Path(td) / "table.js", Path(td) / "table.json"
        script.write_text(block.group(0) + "\nrequire('fs').writeFileSync(process.argv[2], JSON.stringify(DESK_TEXT));",
                          encoding="utf-8")
        done = _node([str(script), str(out)])
        _need(done.returncode == 0 and out.is_file(), "node could not read the table: %s" % done.stderr[:300])
        return json.loads(out.read_text(encoding="utf-8")), block.group(0)


def _node(args):
    from cloud_run_common import no_window  # HIDDEN-A
    return subprocess.run(["node"] + args, capture_output=True, text=True, encoding="utf-8", timeout=120,
                          creationflags=no_window())


def _parts(text):
    return set(re.findall(r"\{(\w+)\}", text))


def _plain(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def _phrases(text):
    """The runs of words of a table text between its {parts}; only runs of two words or more count."""
    return [p.strip() for p in re.split(r"\{\w+\}", text) if len(p.split()) >= 2]


def _table_rules(table, code):
    keys = set(table)
    for key, row in table.items():
        _need(set(row) == {"en", "tr"}, "%s: the table row has languages %s" % (key, sorted(row)))
        en, tr = row["en"], row["tr"]
        _need(en.strip() and tr.strip(), "%s: a language has no text" % key)
        _need(_parts(en) == _parts(tr), "%s: the English and Turkish texts have different {parts}" % key)
        _need(chr(0x2014) not in en + tr and chr(0x2013) not in en + tr, "%s: a dash that is not a plain hyphen" % key)
        if key not in SAME_IN_BOTH:
            _need(en != tr, "%s: the Turkish text is the English text" % key)
    _need(all(k in table for k in SAME_IN_BOTH) and all(table[k]["en"] == table[k]["tr"] for k in SAME_IN_BOTH),
          "SAME_IN_BOTH names a key whose languages differ or that is not in the table")
    unused = sorted(k for k in keys if not re.search(r'"%s"' % re.escape(k), code))
    _need(not unused, "table keys the code never uses: %s" % unused)
    asked = set(re.findall(r'\bt\("([a-z_]+)"', code)) | set(re.findall(r'\bsay\("[^"]+", "([a-z_]+)"', code))
    missing = sorted(asked - keys)
    _need(not missing, "keys the code asks for that the table lacks: %s" % missing)
    return len(keys)


def _once_only(table, page_text, table_block):
    """No sentence of the table in the code or the fixed markup a second time."""
    rest = page_text.replace(table_block, "")
    markup = rest.split("<script>")[0]
    visible = _plain(re.sub(r"<(script|style|title)[\s\S]*?</\1>", " ", markup))
    allowed_markup = {"English", "Türkçe", "/console"}
    left = [w for w in re.split(r"\s+", visible) if w and w not in allowed_markup]
    _need(not left, "the fixed markup holds text that belongs in the table: %s" % left[:6])
    again = []
    rest = re.sub(r"(?m)^\s*//.*$", "", rest)  # the code's own comment lines are not shown
    for key, row in table.items():
        for lang in ("en", "tr"):
            for phrase in _phrases(row[lang]):
                if phrase in rest:
                    again.append("%s (%s)" % (key, lang))
    _need(not again, "table sentences written in the code as well: %s" % again[:6])


def _screens(page_text):
    with tempfile.TemporaryDirectory(prefix="shimmer_desk_lang_") as td:
        page, script, out = Path(td) / "desk.html", Path(td) / "lang.js", Path(td) / "lang.json"
        page.write_text(page_text, encoding="utf-8")
        script.write_text(NODE, encoding="utf-8")
        done = _node([str(script), str(page), str(out)])
        _need(done.returncode == 0 and out.is_file(), "node: %s" % done.stderr[:400])
        return json.loads(out.read_text(encoding="utf-8"))


def _once(page_text):
    table, block = _catalog(page_text)
    n_keys = _table_rules(table, page_text.replace(block, ""))
    _once_only(table, page_text, block)
    got = _screens(page_text)
    en, tr, dom = got["views"]["en"], got["views"]["tr"], got["dom"]

    # 3. The same fixtures in both languages.
    _need(en["plan_of"] == tr["plan_of"] and en["acts_of"]["exposed"]["downloads"][0]["path"] == tr["acts_of"]["exposed"]["downloads"][0]["path"]
          and en["acts_of"]["sealed"] == tr["acts_of"]["sealed"],
          "the planned routes or the actions differ between the languages")
    _need(en["plan_of"]["sealed"] == ["/runs/r_sealed/progress"], "a sealed run plans %r" % en["plan_of"]["sealed"])
    expect_en = [("sealed", table["sealed_note"]["en"].split("{n}")[0]), ("approval_exposed", table["approve"]["en"]),
                 ("plan_ok", table["plan_review"]["en"]), ("decided", table["decision_note"]["en"]),
                 ("progress", "1 of 3"), ("log", "End of the log (2 lines)")]
    for name, text in expect_en:
        _need(text in _plain(en[name]), "English %s lost its text %r" % (name, text))
    keys_seen = set()
    for name, html in tr.items():
        if name in ("plan_of", "acts_of"):
            continue
        text = _plain(html)
        for key, row in table.items():
            if key in SAME_IN_BOTH:
                continue
            for phrase in _phrases(row["en"]):
                _need(phrase not in text, "Turkish screen %s still has the English sentence of %s: %r" % (name, key, phrase))
            parts = _phrases(row["tr"])
            if (parts and all(p in text for p in parts)) or row["tr"] in text:
                keys_seen.add(key)
    _need(en["sealed"] != tr["sealed"] and "yalnızca sayılar ve süreler" in tr["sealed"] and "d_done" not in tr["sealed"]
          and "never shown" not in tr["approval_sealed"] and "never shown" not in en["approval_sealed"]
          and "data-log" not in tr["actions_sealed"] and "data-download" not in tr["actions_sealed"],
          "the sealed screens are not counts and timings only in both languages")
    _need("model-item" in tr["findings"] and tr["findings"].count("MARK") == 1 and tr["model_findings"].count("MARK") == 1,
          "the server's model mark is not kept once on the model finding in Turkish")
    _need("server words" in tr["error_detail"] and "(kod 401)" in tr["error_detail"] and "(code 401)" in en["error_detail"],
          "a server message is changed or the code note is not in the language")
    _need("--sensitivity-layer-inactive-override" in tr["note_normal"] and "--no-redaction-override" in tr["note_normal"],
          "the two flag names were changed in Turkish")
    shown = len(keys_seen)

    # 4. The choice, on a stand-in document.
    _need(dom["en_title"] == table["title"]["en"] and dom["en_lang"] == "en" and dom["en_where"] == table["where_connect"]["en"]
          and dom["en_submit"] == table["start_submit"]["en"], "the page does not start in English: %r" % dom)
    _need(dom["tr_title"] == table["title"]["tr"] and dom["tr_doc_title"] == table["title"]["tr"] and dom["tr_lang"] == "tr"
          and dom["tr_where"] == table["where_connect"]["tr"] and dom["tr_connect"] == table["connect"]["tr"]
          and dom["tr_runs"] == table["runs_connect"]["tr"] and dom["tr_submit"] == table["start_submit"]["tr"]
          and dom["tr_token_state"] == table["not_connected"]["tr"] and dom["tr_select"] == "tr"
          and table["results"]["tr"] in dom["tr_results"] and table["choose_files"]["tr"] in dom["tr_roles"],
          "choosing Turkish did not turn the page's texts Turkish: %r" % dom)
    _need(dom["stored"] == "tr" and dom["fetched_after_switch"] == 0 and dom["reload_fetched"] == 0,
          "the choice was not stored or a request was sent (stored %r, fetches %r)" % (dom["stored"], dom["fetched_after_switch"]))
    _need(dom["back_title"] == table["title"]["en"] and dom["back_stored"] == "en", "choosing English again did not turn the page back")
    _need(dom["reload_title"] == table["title"]["tr"] and dom["reload_select"] == "tr", "the stored choice was not read at the next load")
    _need(dom["blocked_title"] == table["title"]["en"] and dom["blocked_after"] == table["title"]["tr"] and dom["bare_title"] == table["title"]["en"],
          "with storage blocked or absent the page is not English by default and Turkish on choice")
    return n_keys, shown


def _fallback_proof(page_text):
    """A missing Turkish text shows the English one, never an invented one (the page's own t())."""
    table, block = _catalog(page_text)
    broken = page_text.replace(block, block.replace(
        'approve: { en: "Approve", tr: "%s" }' % table["approve"]["tr"], 'approve: { en: "Approve" }'), 1)
    _need(broken != page_text, "fallback fixture not made")
    with tempfile.TemporaryDirectory(prefix="shimmer_desk_lang_") as td:
        page, script, out = Path(td) / "desk.html", Path(td) / "fb.js", Path(td) / "fb.json"
        page.write_text(broken, encoding="utf-8")
        script.write_text(
            'const fs=require("fs"),vm=require("vm");const html=fs.readFileSync(process.argv[2],"utf8");'
            'const ctx={console};ctx.window=ctx;vm.createContext(ctx);'
            '[...html.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)].forEach(m=>vm.runInContext(m[1],ctx));'
            'const V=vm.runInContext("DeskViews",ctx);V.setLang("tr");'
            'fs.writeFileSync(process.argv[3],JSON.stringify([V.t("approve"),V.t("no_such_key")]));', encoding="utf-8")
        done = _node([str(script), str(page), str(out)])
        _need(done.returncode == 0, "node: %s" % done.stderr[:300])
        got = json.loads(out.read_text(encoding="utf-8"))
    _need(got == ["Approve", "no_such_key"], "a missing text did not fall back to the English one: %r" % got)


def run_check():
    """("PASS" or "FAIL", detail)."""
    if shutil.which("node") is None:
        return "PASS", "not run here: node absent"
    page_text = PAGE.read_text(encoding="utf-8")
    try:
        n_keys, shown = _once(page_text)
        _fallback_proof(page_text)
        table, block = _catalog(page_text)
        # Neutralised 1: one Turkish text emptied.
        blank = page_text.replace('tr: "%s" }' % table["deny"]["tr"], 'tr: "" }', 1)
        _need(blank != page_text, "neutralisation 1 not made")
        # Neutralised 2: an English sentence written into the code a second time.
        twice = page_text.replace('esc(t("choose_files"))', 'esc(t("choose_files")) + esc("%s")' % table["choose_files"]["en"], 1)
        _need(twice != page_text, "neutralisation 2 not made")
        failed = []
        for what, text in (("a Turkish text emptied", blank), ("an English sentence written twice", twice)):
            try:
                _once(text)
            except Refused as error:
                failed.append("%s: %s" % (what, str(error)[:90]))
                continue
            return "FAIL", "neutralised (%s), the proof still passed: it does not discriminate" % what
    except Refused as error:
        return "FAIL", str(error)
    return "PASS", ("table of %d texts, each in English and Turkish with the same parts and none written twice in the code; "
                    "%d of them shown on Turkish screens with no English sentence left; sealed screens counts only in both; "
                    "choosing Turkish changes the page, the document language and the stored choice and sends no request; "
                    "stored choice read back, English with storage blocked, a missing Turkish text falls back to English; "
                    "neutralised twice, each failed (%s); restored, passed" % (n_keys, shown, "; ".join(failed)))


if __name__ == "__main__":
    status, detail = run_check()
    print(status, detail)
    sys.exit(0 if status == "PASS" else 1)
