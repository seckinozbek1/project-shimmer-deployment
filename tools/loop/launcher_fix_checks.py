#!/usr/bin/env python3
"""Gate proofs for check 706 (beta item 26, OPEN_ITEMS 184), tools/loop/task_args_check.py: no scheduled task is read.
Check 705 and the launch chain half of 706 went with their tools (scripts/archived/prior_parts.py and
launch_chain.py; cut plan of 10 December 2026, stage 2.1).

  task_args        an argument holding `s05$d` is flagged twice (unexpanded variable, missing path); `$(eventId)`,
                   %TEMP% and existing paths are not
  cause            (an observation of Python, no neutralisation) a wrapper whose working folder does not exist exits 1
                   before any child starts, the 20:49 and 20:54 task results

Each proof is run as built (passes), with one line of the module neutralised (must fail), restored and run again.
"""
from __future__ import annotations

import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
for _p in (str(ROOT / "tools" / "loop"), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import mechanism_common as mc  # noqa: E402
import reasoning_methods_checks as rmc  # noqa: E402
import task_args_check as tac  # noqa: E402

caught, with_source = rmc.caught, rmc.with_source


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value) if not isinstance(value, str) else value, encoding="utf-8")
    return path


TASK_ROOT_706 = "C:\\shimmer_fixture_706"   # Windows form on every host: Task Scheduler paths are Windows paths


def observe_task_args():
    # task_args_check reads Windows Task Scheduler actions, so its ABSOLUTE pattern knows C:\ and \\server\ only; a
    # temp folder on Linux (/tmp/...) would never be read as a path. The fixture's paths are Windows paths on every
    # host and which of them exist is declared here, so no file is written and the host's file system is not asked.
    here = TASK_ROOT_706
    s05 = here + "\\s05"
    pyw = s05 + "\\UNT_after_gated.pyw"
    present = {here + "\\py.exe", s05, pyw}
    bad = {"task": "T1", "state": "Disabled", "execute": here + "\\py.exe",
           "arguments": '-3.12 "%s" "%s"' % (pyw, s05 + "$d")}
    good = {"task": "T2", "state": "Ready", "execute": pyw,
            "arguments": '-X utf8 "%s" --event-id $(eventId) "%%TEMP%%"' % s05}
    exists = lambda p: p in present or (not p.startswith(here) and Path(p).exists())  # noqa: E731
    lines, n = tac.report([bad, good], exists=exists)
    kinds = sorted(k for _f, k, _t in tac.problems(bad, exists))
    return n, kinds, any("$d" in x for x in lines), tac.problems(good, exists)


def expected_task_args():
    return 2, ["missing", "variable"], True, []


def observe_cause():
    with tempfile.TemporaryDirectory() as base:
        wrapper = write(Path(base) / "gated.py", "import subprocess, sys\nfrom pathlib import Path\n"
                        "folder = Path(sys.argv[1])\n"
                        "raise SystemExit(subprocess.run([sys.executable, '-c', 'pass'], cwd=str(folder),"
                        " stdin=subprocess.DEVNULL).returncode)\n")
        codes = []
        for folder in (Path(base) / "s05$d", Path(base)):
            codes.append(subprocess.run([sys.executable, str(wrapper), str(folder)], capture_output=True,
                                        timeout=60, creationflags=mc.no_window()).returncode)
        return codes


def expected_cause():
    return [1, 0]


PROOFS_706 = ("task_args", "cause")
NEUTRALISATIONS_706 = {
    "variable_unseen": (lambda: patch.object(tac, "VARIABLE", re.compile(r"(?!)")), ("task_args",)),
    "event_value_flagged": (lambda: patch.object(tac, "VARIABLE", re.compile(r"\$\(?([A-Za-z_][A-Za-z0-9_]*)")),
                            ("task_args",)),
    "missing_unseen": (lambda: with_source(tac, "problems", "if ABSOLUTE.match(expanded) and not exists(expanded):",
                                           "if False:"), ("task_args",)),
}


def run_set(proofs, neutralisations, summary):
    space = globals()
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            first = {n: space["observe_" + n]() for n in proofs}
            broken = {}
            for name, (make, names) in neutralisations.items():
                with make():
                    broken[name] = {n: caught(space["observe_" + n]) for n in names}
            again = {n: space["observe_" + n]() for n in proofs}
    except Exception as exc:
        return "FAIL", "%s %s" % (type(exc).__name__, str(exc)[:300])
    expected = {n: space["expected_" + n]() for n in proofs}
    for n in proofs:
        if first[n] != expected[n]:
            return "FAIL", "%s as built: %s" % (n, str(first[n])[:700])
        if again[n] != expected[n]:
            return "FAIL", "%s after restore: %s" % (n, str(again[n])[:400])
    for name, (_make, names) in neutralisations.items():
        for n in names:
            if broken[name][n] == expected[n]:
                return "FAIL", "%s still passes when %s is neutralised" % (n, name)
    return "PASS", "%d proofs, %d neutralisations, fail, restore, pass: %s (%s)" % (
        len(proofs), len(neutralisations), summary, ", ".join(proofs))


def run_706():
    return run_set(PROOFS_706, NEUTRALISATIONS_706,
                   "a task argument with an unexpanded variable or a missing path is flagged")


if __name__ == "__main__":
    status, detail = run_706()
    print("706", status, detail)
    sys.exit(0 if status == "PASS" else 1)
