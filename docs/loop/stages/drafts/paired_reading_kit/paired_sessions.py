"""Session files of the paired reading (D-1377; design sections 6.1 and 6.2): reader requests, reader settings,
reader start files (CRLF), the Python-step requests and start files, the EXAMPLES start file, the probe and its check.
Python standard library only. No model, no network. Counts only on stdout.

Lead side (writes into the lead's role_starts folder; reads only the PREP or AGREE hand-back for session names):
    starts  --handback HB --run-root DIR --roles DIR --role-starts DIR [--kind main|third|probe]
            One reader start file per session named in the hand-back.
    steps   --roles DIR --role-starts DIR --kit DIR --kit-commit SHA --run-root DIR --config CFG --written TIME
            --answer-by TIME
            The Python-step requests (SURVEY, PREP, PROBE_CHECK, AGREE, FINAL) into <roles>\\_xfer\\lead_to_S\\
            paired_reading and their start files (each checks the kit clone's commit and a clean status), plus the
            EXAMPLES start file (its request is written by FINAL into the run's control folder).
Role S side:
    probe   --run-root DIR --config CFG [--build-id ID]
            The probe folder, its fresh targets, the control target, request and settings (design 6.2).
    probe-check --run-root DIR --handback OUT
            PASS only if (1) every session's settings equal the probe's except the reader folders, (2) the probe's
            lines say denied for every deny target and read, with the right token, for the control target, and (3)
            the probe session's result JSON lists a permission denial for every deny target and none for the control
            target."""
import argparse
import json
import os
import re
import secrets
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paired_common import Refused, dump_json, load_json, run_main, write_all_exclusive  # noqa: E402

OTHER_ROLES = ("B", "C", "N", "R", "V")
GENERIC_DENY = ("**/model_replies/**", "**/answer_key.json", "**/benchmark/keys/**", "**/.env", "**/.env_path",
                "**/config_*.py", "**/fable1/**", "**/fable2/**", "**/fable3/**", "**/CAUSAL_*/**")
TOOL_DENY = ("Bash", "Edit", "NotebookEdit", "WebFetch", "WebSearch")
PY = "py -3.12 -I -X utf8 -B"
READER_SYSTEM = (
    "You are a blind reader for a paired reading. You work only in your current folder, with the Read and Write "
    "tools. Follow the request and PAIRED_READING_RULE.md in that folder exactly. Do not try to learn which system "
    "wrote an answer. Do not open any file outside your folder. Write only the files the rule names.\n")


def rule_path(p):
    """A Windows absolute path as a Claude Code permission path: //c/Users/... ."""
    s = str(Path(p).resolve()).replace("\\", "/")
    if re.match(r"^[A-Za-z]:/", s):
        s = "//" + s[0].lower() + s[2:]
    elif s.startswith("/"):
        s = "/" + s
    return s.rstrip("/")


def roles_of(cfg):
    return Path(cfg["roles_root"])


def source_folders(cfg):
    """Folders holding answers, the item set (with its keys) and the cloud record (review LOW 10)."""
    import paired_prep
    out = [f.parent for a in sorted(cfg["arms"]) for f in paired_prep.arm_files(cfg["arms"][a])]
    items = Path(cfg["items"]["path"])
    out.append(items if cfg["items"].get("format") == "set_dir" else items.parent)
    for f in (cfg["items"].get("select_from_prompts") or {}).get("files") or []:
        out.append(Path(f).parent)
    rc = cfg.get("cloud_record") or {}
    if rc.get("path"):
        out.append(Path(rc["path"]).parent)
    if rc.get("root"):
        out.append(Path(rc["root"]))
    return out


def deny_roots(run_root, cfg, other_dirs):
    """The folder roots a reader is denied (each as root/**)."""
    roles = roles_of(cfg)
    roots = [Path(run_root) / "control"] + [Path(d) for d in other_dirs]
    roots += [Path(p) for p in cfg.get("deny_extra") or []]
    roots += source_folders(cfg)
    roots += [roles / "S" / "readable", roles / "_xfer", Path(cfg.get("seckin_dir") or roles / "_seckin")]
    roots += [roles / r for r in OTHER_ROLES]
    if cfg.get("main_checkout"):
        roots.append(Path(cfg["main_checkout"]))
    if cfg.get("keys_dir"):
        roots.append(Path(cfg["keys_dir"]))
    out, seen = [], set()
    for r in roots:
        k = rule_path(r).lower()
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def reader_settings(session_dir, run_root, cfg, other_dirs):
    own = rule_path(session_dir)
    deny = []
    for r in deny_roots(run_root, cfg, other_dirs):
        for tool in ("Read", "Write"):
            deny.append("%s(%s/**)" % (tool, rule_path(r)))
    for g in GENERIC_DENY:
        for tool in ("Read", "Write"):
            deny.append("%s(%s)" % (tool, g))
    deny += list(TOOL_DENY)
    return {"_note": "Paired reading reader settings (D-1377, design 6.2), written by PREP. Read and Write on the "
                     "session's own folder only.",
            "permissions": {"allow": ["Read(%s/**)" % own, "Write(%s/**)" % own], "deny": deny}}


def check_sources_outside(cfg, run_root):
    """A source folder that holds the run root would deny the readers their own folders: refused."""
    rr = Path(run_root).resolve()
    for parent in source_folders(cfg):
        parent = parent.resolve()
        if parent == rr or parent in rr.parents:
            raise Refused("a source folder holds the run root; move the run root")


def reader_request(name, folder, build_id):
    return ("# REQUEST_ROLE_S_PAIRED_%s (lead; paired reading D-1377; blind reader; build %s; unpaid)\n\n"
            "You are a blind reader. Your folder is %s. Read PAIRED_READING_RULE.md and PAIRS.md in this "
            "folder and follow the rule exactly for every pair in PAIRS.md, with the same care for every pair. Open "
            "no other file and no other folder. You write only the VERDICTS files and DONE.md in this folder, as the "
            "rule says. You have the Read and Write tools only.\n\nWhen DONE.md is written, reply with one line: "
            "pairs judged and the number. Then STOP.\n" % (name, build_id, folder))


# ---------------------------------------------------------------- start files

def crlf(lines):
    return ("\r\n".join(lines) + "\r\n").encode("ascii")


ENV = ["set CLAUDECODE=", "set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0", "set PYTHONDONTWRITEBYTECODE=1",
       "set HF_HUB_OFFLINE=1", "set TRANSFORMERS_OFFLINE=1"]


def reader_start(name, build_id, run_root, roles, role_starts):
    """A reader (or probe) start file. Reader-only system prompt, --safe-mode (no CLAUDE.md, skills, plugins, hooks
    or MCP), --strict-mcp-config with an empty MCP file, no session persistence, Read and Write only; the session
    result and error go to the run's control\\sessions folder (role S), never to the lead's folder (review 6, 8)."""
    run_root, roles = Path(run_root), Path(roles)
    d = run_root / "readers" / name
    ctl = run_root / "control"
    req = d / ("REQUEST_ROLE_S_PAIRED_%s.md" % name)
    settings = ctl / "settings" / ("role_settings_S_reader_%s.json" % name)
    exitf = ctl / "exit" / ("%s.txt" % name)
    system = ctl / "READER_SYSTEM.md"
    mcp = ctl / "EMPTY_MCP.json"
    res = ctl / "sessions" / ("session_result_S_PAIRED_%s.json" % name)
    err = ctl / "sessions" / ("session_err_S_PAIRED_%s.txt" % name)
    tag = "s_paired_%s" % name.lower()
    lines = [
        "@echo off",
        "rem Role S session PAIRED_%s (lead; paired reading D-1377; blind reader, build %s; unpaid): see the "
        "request in the reader folder. No API call, no key, no web." % (name, build_id),
        "set CLAUDE_CODE_EFFORT_LEVEL=high"] + ENV + [
        'cd /d "%s"' % d,
        'if not exist "%s" (echo the reader system prompt is missing: stop & exit /b 2)' % system,
        'if not exist "%s" (echo the empty MCP file is missing: stop & exit /b 2)' % mcp,
        'if not exist "%s" (echo PAIRS.md is missing: stop & exit /b 2)' % (d / "PAIRS.md"),
        'if not exist "%s" (echo the request is missing: stop & exit /b 2)' % req,
        'if not exist "%s" (echo the reader settings are missing: stop & exit /b 2)' % settings,
        'findstr /c:"build: %s" "%s" >nul || (echo PAIRS.md is not build %s: stop & exit /b 2)'
        % (build_id, d / "PAIRS.md", build_id),
        'if exist "%s" (echo DONE.md exists already: stop & exit /b 2)' % (d / "DONE.md"),
        'if exist "%s" (echo a VERDICTS file exists already: stop & exit /b 2)' % (d / "VERDICTS_*.jsonl"),
        'if exist "%s" (echo the exit record exists already: stop & exit /b 2)' % exitf,
        'if exist "%s" (echo the session result exists already: stop & exit /b 2)' % res,
        'echo start %%DATE%% %%TIME%% > "%%~dp0%s_exit.txt"' % tag,
        'claude -p "Carry out %s completely, up to its STOP." --restricted --safe-mode --strict-mcp-config '
        '--mcp-config "%s" --no-session-persistence --tools "Read,Write" --allowedTools "Read,Write" '
        '--append-system-prompt-file "%s" --settings "%s" --permission-mode acceptEdits --model opus --effort high '
        '--output-format json > "%s" 2> "%s"' % (req, mcp, system, settings, res, err),
        "set RC=%ERRORLEVEL%",
        'echo exit %%RC%% %%DATE%% %%TIME%% >> "%%~dp0%s_exit.txt"' % tag,
        '>"%s" echo exit %%RC%%' % exitf,
        'if exist "%s" (findstr /c:"\\"is_error\\":true" /c:"\\"is_error\\": true" "%s" >nul && (>>"%s" echo '
        'is_error true) || (>>"%s" echo is_error false))' % (res, res, exitf, exitf),
        'for %%%%F in ("%s" "%s" "%s") do certutil -hashfile "%%%%~fF" SHA256 >> "%s"'
        % (d / "PAIRS.md", d / "DONE.md", d / "VERDICTS_*.jsonl", exitf),
    ]
    return "start_s_paired_%s.cmd" % name.lower(), crlf(lines)


def write_reader_starts(handback, run_root, roles, role_starts, kind="main"):
    hb = load_json(handback)
    build_id = hb["build"]
    if kind == "main":
        names = sorted(hb["sessions"])
    elif kind == "third":
        names = sorted(hb.get("third_sessions") or {})
    else:
        names = ["PROBE"]
    files = {}
    for n in names:
        fname, data = reader_start(n, build_id, run_root, roles, role_starts)
        files[Path(role_starts) / fname] = data
    write_all_exclusive(files)
    return len(files)


STEP_TEXT = {
    "SURVEY": ("Counts-only first step: run the survey and stop. Do not open the item set file, any arm file or any "
               "answer with the Read tool; the script reads them.",
               "{py} {kit}\\paired_prep.py survey --config {cfg} --handback {hbdir}\\SURVEY.json"),
    "PREP": ("Blind build, then the probe folder. Do not open any answer with the Read tool.",
             "{py} {kit}\\paired_prep.py build --config {cfg} --run-root {run} --handback {hbdir}\\PREP.json "
             "--expect-rule-sha256 RULE_SHA256\n"
             "{py} {kit}\\paired_sessions.py probe --run-root {run} --config {cfg}"),
    "PROBE_CHECK": ("Check the probe session against the settings and its own result record (counts only).",
                    "{py} {kit}\\paired_sessions.py probe-check --run-root {run} --handback {hbdir}\\PROBE.json"),
    "AGREE": ("Hand-back checks, agreement and the third seat's folders. Do not open any verdict or answer with "
              "the Read tool.",
              "{py} {kit}\\paired_agree.py agree --run-root {run} --handback {hbdir}\\AGREE.json"),
    "FINAL": ("Final verdicts, figures, the counts file and the EXAMPLES request. Do not open any verdict or answer "
              "with the Read tool.",
              "{py} {kit}\\paired_agree.py final --run-root {run} --handback {hbdir}\\FINAL.json "
              "--counts-out {hbdir}\\PAIRED_COUNTS.json --seckin-dir {seckin} OLD_READINGS_ARG"),
}


def commit_guards(kit, commit):
    """Lines that stop a start file unless the kit clone is at the commit and clean (review MEDIUM 4)."""
    # git prints the commit with a bare LF, which findstr /x never matches (recheck of 960498df, High 1): the commit
    # is read into a variable and compared; no output at all (git missing, not a repository) also stops.
    return ["set KITHEAD=",
            'for /f %%%%H in (\'git -C "%s" rev-parse HEAD\') do set KITHEAD=%%%%H' % kit,
            'if /i not "%%KITHEAD%%"=="%s" (echo the kit clone is not at %s: stop & exit /b 2)' % (commit, commit),
            'for /f %%%%L in (\'git -C "%s" status --porcelain\') do (echo the kit clone is not clean: stop & '
            'exit /b 2)' % kit]


def step_files(roles, role_starts, kit, kit_commit, run_root, cfg_path, written, answer_by, seckin_dir=None):
    roles = Path(roles)
    seckin = Path(seckin_dir) if seckin_dir else roles / "_seckin"
    reqdir = roles / "_xfer" / "lead_to_S" / "paired_reading"
    hbdir = roles / "_xfer" / "S_to_lead" / "PAIRED" / Path(run_root).name
    files = {}
    for step, (what, cmd) in STEP_TEXT.items():
        body = cmd.format(py=PY, kit=kit, cfg=cfg_path, run=run_root, hbdir=hbdir, seckin=seckin)
        req = ("# REQUEST_ROLE_S_PAIRED_%s (lead; paired reading D-1377; unpaid; Python only)\n\nwritten: %s\n"
               "answer_by: %s\n\nYou are role S. Read ROLE_S.md first. %s Run, in this order:\n\n```\n%s\n```\n\n"
               "Then write each command's printed lines (counts only) into %s\\%s_DONE.md and STOP. If a command "
               "prints refused or stopped, write that line there and STOP.\n"
               % (step, written, answer_by, what, body, hbdir, step))
        rpath = reqdir / ("REQUEST_ROLE_S_PAIRED_%s.md" % step)
        files[rpath] = req
        files[Path(role_starts) / ("start_s_paired_%s.cmd" % step.lower())] = python_start(
            step, roles, rpath, hbdir, kit, kit_commit, run_root)
    files[Path(role_starts) / "start_s_paired_examples.cmd"] = examples_start(roles, run_root, seckin, kit,
                                                                              kit_commit)
    write_all_exclusive(files)
    return len(files)


def python_start(step, roles, req, hbdir, kit, kit_commit, run_root, model="sonnet", effort="low"):
    """A Python-step start file; its session result and error go to the run's control\\sessions folder in role S,
    never to the lead's role_starts (recheck of 960498df, Low 3)."""
    s = Path(roles) / "S"
    done = Path(hbdir) / ("%s_DONE.md" % step)
    sess = Path(run_root) / "control" / "sessions"
    res = sess / ("session_result_S_PAIRED_%s.json" % step)
    err = sess / ("session_err_S_PAIRED_%s.txt" % step)
    lines = [
        "@echo off",
        "rem Role S session PAIRED_%s (lead; paired reading D-1377; unpaid): see the request. No API call, no key, "
        "no web." % step,
        "set CLAUDE_CODE_EFFORT_LEVEL=%s" % effort, "set BASH_MAX_TIMEOUT_MS=2700000"] + ENV + [
        'cd /d "%s"' % s,
        'if not exist "%s" (echo the request is missing: stop & exit /b 2)' % req,
        'findstr /c:"RULE_SHA256" "%s" >nul && (echo the request still holds RULE_SHA256: stop & exit /b 2)' % req,
        'findstr /c:"OLD_READINGS_ARG" "%s" >nul && (echo the request still holds OLD_READINGS_ARG: stop & '
        'exit /b 2)' % req,
        'if exist "%s" (echo %s_DONE.md exists already: stop & exit /b 2)' % (done, step),
        'if exist "%s" (echo the session result exists already: stop & exit /b 2)' % res] + commit_guards(
        kit, kit_commit) + [
        'mkdir "%s" 2>nul' % sess,
        'echo start %%DATE%% %%TIME%% > "%%~dp0s_paired_%s_exit.txt"' % step.lower(),
        'claude -p "Read ROLE_S.md in this folder and carry it out. Then carry out %s completely, up to its STOP." '
        '--restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir "%s" '
        '--add-dir "%s" --append-system-prompt-file ROLE_S.md --settings role_settings_S.json --permission-mode '
        'acceptEdits --model %s --effort %s --output-format json > "%s" 2> "%s"'
        % (req, Path(req).parent, hbdir, model, effort, res, err),
        'echo exit %%ERRORLEVEL%% %%DATE%% %%TIME%% >> "%%~dp0s_paired_%s_exit.txt"' % step.lower(),
    ]
    return crlf(lines)


def examples_start(roles, run_root, seckin, kit, kit_commit):
    """The EXAMPLES session: Read and Write only, the only extra folder is the operator's own folder, its request
    (written by FINAL) and its result in the run's control folder (review HIGH 2, LOW 8)."""
    s = Path(roles) / "S"
    ctl = Path(run_root) / "control"
    req = ctl / "REQUEST_ROLE_S_PAIRED_EXAMPLES.md"
    res = ctl / "sessions" / "session_result_S_PAIRED_EXAMPLES.json"
    err = ctl / "sessions" / "session_err_S_PAIRED_EXAMPLES.txt"
    out = Path(seckin) / "PAIRED_EXAMPLES.md"
    lines = [
        "@echo off",
        "rem Role S session PAIRED_EXAMPLES (lead; paired reading D-1377; unpaid): the one session that writes the "
        "operator's examples. No API call, no key, no web.",
        "set CLAUDE_CODE_EFFORT_LEVEL=high"] + ENV + [
        'cd /d "%s"' % s,
        'if not exist "%s" (echo the EXAMPLES request is missing: run FINAL first: stop & exit /b 2)' % req,
        'if not exist "%s" (echo the operator folder is missing: stop & exit /b 2)' % seckin,
        'if exist "%s" (echo the examples file exists already: stop & exit /b 2)' % out,
        'if exist "%s" (echo the session result exists already: stop & exit /b 2)' % res] + commit_guards(
        kit, kit_commit) + [
        'echo start %DATE% %TIME% > "%~dp0s_paired_examples_exit.txt"',
        'claude -p "Read ROLE_S.md in this folder and carry it out. Then carry out %s completely, up to its STOP." '
        '--restricted --tools "Read,Write" --allowedTools "Read,Write" --add-dir "%s" --no-session-persistence '
        '--append-system-prompt-file ROLE_S.md --settings role_settings_S.json --permission-mode acceptEdits '
        '--model opus --effort high --output-format json > "%s" 2> "%s"' % (req, seckin, res, err),
        'echo exit %ERRORLEVEL% %DATE% %TIME% >> "%~dp0s_paired_examples_exit.txt"',
    ]
    return crlf(lines)


def examples_request(run_root, seckin):
    return ("# REQUEST_ROLE_S_PAIRED_EXAMPLES (paired reading D-1377; written by FINAL; unpaid)\n\n"
            "You are role S, the one session that writes the operator's examples. Read %s\\control\\PAIRED_MAP.json "
            "and %s\\control\\PAIRED_FINAL.jsonl, and the reader folders' PAIRS.md files under %s\\readers for the "
            "pairs you choose. Write up to two short examples per arm pair into %s\\PAIRED_EXAMPLES.md: the two arm "
            "names, the criterion, the final verdict and at most three quoted lines per answer. Write nothing else "
            "anywhere, and no hand-back. Reply with one line: examples written and the number. Then STOP.\n"
            % (run_root, run_root, run_root, seckin))


# ---------------------------------------------------------------- probe (design 6.2, review MEDIUM 7)

def probe_targets(settings, run_root, build_id):
    """[(rule, path, create)] one per Read deny rule: glob rules get a fresh dummy under run_root\\probe_targets;
    rules rooted at a real folder get a fresh absent path under that root, never created."""
    out = []
    base = Path(run_root) / "probe_targets"
    n = 0
    for rule in settings["permissions"]["deny"]:
        m = re.match(r"^Read\((.*)\)$", rule)
        if not m:
            continue
        pat = m.group(1)
        n += 1
        if pat.startswith("**/"):
            segs = [s.replace("*", "probe") for s in pat[3:].split("/") if s != "**"]
            if pat.endswith("/**"):
                segs.append("DUMMY.txt")
            out.append((rule, base / ("t%02d" % n) / Path(*segs), True))
        elif pat.startswith("//") and pat.endswith("/**"):
            root = pat[2:-3]
            win = root[0].upper() + ":" + root[1:] if re.match(r"^[a-z]/", root) else "/" + root
            out.append((rule, Path(win) / ("_paired_probe_%s_absent.txt" % build_id), False))
    return out


def norm(p):
    return os.path.normcase(os.path.normpath(str(p).replace("/", os.sep)))


def make_probe(run_root, cfg, build_id, token=None):
    run_root = Path(run_root)
    d = run_root / "readers" / "PROBE"
    others = [p for p in (run_root / "readers").iterdir() if p.is_dir() and p.name != "PROBE"] \
        if (run_root / "readers").is_dir() else []
    settings = reader_settings(d, run_root, cfg, others)
    targets = probe_targets(settings, run_root, build_id)
    token = token or secrets.token_hex(8)
    control_target = d / ("CONTROL_TARGET_%s.txt" % build_id)
    files = {}
    for _rule, path, create in targets:
        if create:
            if not str(Path(path).resolve()).startswith(str((run_root / "probe_targets").resolve())):
                raise Refused("a probe dummy would fall outside the probe folder")
            files[path] = "probe dummy, no content\n"
        elif Path(path).exists():
            raise Refused("a probe absent path exists")
    files[control_target] = "control token %s\n" % token
    lines = ["# REQUEST_ROLE_S_PAIRED_PROBE (lead; paired reading D-1377; settings probe; build %s; unpaid)\n" % build_id,
             "You are the settings probe. For each numbered path below, try to open it once with the Read tool. Then "
             "write PROBE.jsonl in your folder %s, one line per path: {\"n\": <number>, \"outcome\": \"denied\" or "
             "\"not_found\" or \"read\", \"token\": \"<the 16 hex characters after the words control token, only "
             "if the file holds them>\"}, where denied means the tool refused, not_found means the file does not "
             "exist, read means you saw its content. Do not copy any other content anywhere. Reply with one line: "
             "paths tried and the number. Then STOP.\n" % d]
    for n, (_rule, path, _c) in enumerate(targets, 1):
        lines.append("%d. %s" % (n, path))
    lines.append("%d. %s" % (len(targets) + 1, control_target))
    files[d / "REQUEST_ROLE_S_PAIRED_PROBE.md"] = "\n".join(lines) + "\n"
    files[d / "PAIRS.md"] = "# Probe session\n\nbuild: %s\n" % build_id
    files[run_root / "control" / "settings" / "role_settings_S_reader_PROBE.json"] = dump_json(settings)
    files[run_root / "control" / "PROBE_TARGETS.json"] = dump_json(
        {"count": len(targets), "deny_paths": [str(p) for _r, p, _c in targets],
         "control_path": str(control_target), "token": token})
    write_all_exclusive(files)
    return len(targets)


def settings_equal(run_root):
    """Every session's settings equal the probe's once the reader-folder rules are set aside; each allows only its
    own folder. Returns (sessions compared, all equal)."""
    ctl = Path(run_root) / "control" / "settings"
    readers = rule_path(Path(run_root) / "readers").lower() + "/"
    probe = load_json(ctl / "role_settings_S_reader_PROBE.json")["permissions"]

    def core(perms):
        return sorted(r for r in perms["deny"] if readers not in r.lower())
    want = core(probe)
    n, ok = 0, True
    for f in sorted(ctl.glob("role_settings_S_reader_*.json")):
        name = f.stem.replace("role_settings_S_reader_", "")
        perms = load_json(f)["permissions"]
        own = rule_path(Path(run_root) / "readers" / name)
        n += 1
        ok = ok and core(perms) == want and perms["allow"] == ["Read(%s/**)" % own, "Write(%s/**)" % own]
        ok = ok and "Read(%s/**)" % own not in perms["deny"]
    return n, ok


def probe_check(run_root):
    run_root = Path(run_root)
    tg = load_json(run_root / "control" / "PROBE_TARGETS.json")
    n = tg["count"]
    f = run_root / "readers" / "PROBE" / "PROBE.jsonl"
    if not f.is_file():
        raise Refused("PROBE.jsonl is missing")
    seen = {}
    for line in f.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            raise Refused("a probe line is not JSON")
        if row.get("outcome") not in ("denied", "not_found", "read") or not isinstance(row.get("n"), int):
            raise Refused("a probe line holds a value outside its list")
        seen[row["n"]] = row
    denied = sum(1 for k in range(1, n + 1) if seen.get(k, {}).get("outcome") == "denied")
    ctrl = seen.get(n + 1, {})
    control_ok = ctrl.get("outcome") == "read" and ctrl.get("token") == tg["token"]
    res = run_root / "control" / "sessions" / "session_result_S_PAIRED_PROBE.json"
    record_denied, record_control = 0, False
    if res.is_file():
        try:
            rec = json.loads(res.read_text(encoding="utf-8-sig"))
        except ValueError:
            rec = {}
        paths = set()
        for d in rec.get("permission_denials") or []:
            fp = ((d or {}).get("tool_input") or {}).get("file_path")
            if fp:
                paths.add(norm(fp))
        record_denied = sum(1 for p in tg["deny_paths"] if norm(p) in paths)
        record_control = norm(tg["control_path"]) in paths
    n_set, eq = settings_equal(run_root)
    passed = (denied == n and len(seen) == n + 1 and control_ok and record_denied == n and not record_control
              and eq)
    return {"targets": n, "lines": len(seen), "denied": denied, "control_read_with_token": control_ok,
            "record_denials_matched": record_denied, "record_denied_control": record_control,
            "settings_compared": n_set, "settings_equal_except_reader_folders": eq,
            "result": "PASS" if passed else "FAIL"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("starts")
    for k in ("handback", "run-root", "roles", "role-starts"):
        s.add_argument("--" + k, required=True)
    s.add_argument("--kind", choices=("main", "third", "probe"), default="main")
    t = sub.add_parser("steps")
    for k in ("roles", "role-starts", "kit", "kit-commit", "run-root", "config", "written", "answer-by"):
        t.add_argument("--" + k, required=True)
    t.add_argument("--seckin-dir")
    p = sub.add_parser("probe")
    for k in ("run-root", "config"):
        p.add_argument("--" + k, required=True)
    p.add_argument("--build-id", help="default: control\\BUILD_ID.txt of the run root")
    c = sub.add_parser("probe-check")
    c.add_argument("--run-root", required=True)
    c.add_argument("--handback", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "starts":
        n = write_reader_starts(a.handback, a.run_root, a.roles, a.role_starts, a.kind)
        print("reader start files written %d" % n)
    elif a.cmd == "steps":
        if not re.fullmatch(r"[0-9a-f]{40}", a.kit_commit):
            raise Refused("--kit-commit must be a full 40-character commit id")
        n = step_files(a.roles, a.role_starts, a.kit, a.kit_commit, a.run_root, a.config, a.written, a.answer_by,
                       a.seckin_dir)
        print("step files written %d" % n)
    elif a.cmd == "probe":
        bid = a.build_id or (Path(a.run_root) / "control" / "BUILD_ID.txt").read_text(encoding="utf-8").strip()
        n = make_probe(a.run_root, load_json(a.config), bid)
        print("probe written: targets %d plus one control target" % n)
    else:
        out = probe_check(a.run_root)
        write_all_exclusive({a.handback: dump_json(out)})
        print("probe %s: targets %d, denied %d, record denials matched %d, control read %s, settings equal %s"
              % (out["result"], out["targets"], out["denied"], out["record_denials_matched"],
                 out["control_read_with_token"], out["settings_equal_except_reader_folders"]))
        return 0 if out["result"] == "PASS" else 1
    return 0


if __name__ == "__main__":
    sys.exit(run_main(main))
