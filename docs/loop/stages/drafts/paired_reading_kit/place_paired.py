"""Places the paired reading kit for role S as a verified git bundle (lead only; D-1377; design section 9).
Role S cannot read the main repository, so the kit travels as a bundle in <roles>\\_xfer\\lead_to_S\\paired_reading.
No model, no network, no role start.

    py -3.12 -I -X utf8 -B place_paired.py --repo DIR --ref REF --dest DIR --work DIR [--dry-run]

The bundle holds ONE orphan commit whose tree is only the kit folder of REF (review MEDIUM 5): no other file and no
history of the main repository leaves the laptop. It is made with a temporary index in --work (the working tree and
the real index are not touched) and a new branch paired-kit-<orphan8>. Every path must be absolute (a placer failed
on a relative one on 3 Dec). The bundle is cloned into --work\\clone, verified inside that clone (git bundle verify
needs a repository), the clone's tree checked to hold the kit folder only, byte for byte the same blobs as REF's kit
folder, with no parent commit; only then is the bundle copied to --dest by exclusive create. Prints the bundle name,
size, SHA-256, the source commit and the orphan commit (the commit the step start files check), nothing else. Nothing
is deleted: the work folder stays for the lead (DELETE-SAFE-A)."""
import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paired_common import Refused, run_main  # noqa: E402

KIT_DIR = "docs/loop/stages/drafts/paired_reading_kit"
KIT_REL = KIT_DIR + "/paired_prep.py"


def git(args, cwd, env=None, stdin=None):
    # bytes, not text: on Windows text-mode stdin turns LF into CRLF and git then ignores every index-info path
    p = subprocess.run(["git"] + args, cwd=str(cwd), capture_output=True, env=env,
                       input=None if stdin is None else stdin.encode("utf-8"))
    if p.returncode != 0:
        raise Refused("git %s failed" % args[0])
    return p.stdout.decode("utf-8", "replace").replace("\r\n", "\n").strip()


def kit_blobs(cwd, rev):
    out = git(["ls-tree", "-r", rev, "--", KIT_DIR], cwd)
    return sorted(line for line in out.splitlines() if line.strip())


def place(repo, ref, dest, work, dry_run=False):
    for name, p in (("--repo", repo), ("--dest", dest), ("--work", work)):
        if not os.path.isabs(p):
            raise Refused("%s is not an absolute path" % name)
    repo, dest, work = Path(repo), Path(dest), Path(work)
    if work.exists() and any(work.iterdir()):
        raise Refused("the work folder is not empty")
    work.mkdir(parents=True, exist_ok=True)
    source = git(["rev-parse", "--verify", ref + "^{commit}"], repo)
    blobs = kit_blobs(repo, source)
    if not blobs or not any(b.endswith("\t" + KIT_REL) for b in blobs):
        raise Refused("the kit folder is not in the source commit")
    env = dict(os.environ, GIT_INDEX_FILE=str(work / "orphan.index"))
    git(["read-tree", "--empty"], repo, env)
    git(["update-index", "--index-info"], repo, env, "\n".join(blobs) + "\n")   # ls-tree lines, as git accepts
    tree = git(["write-tree"], repo, env)
    orphan = git(["commit-tree", tree, "-m", "Paired reading kit only, from %s (D-1377)" % source], repo)
    branch = "paired-kit-%s" % orphan[:8]
    if subprocess.run(["git", "show-ref", "--verify", "--quiet", "refs/heads/" + branch], cwd=str(repo)).returncode == 0:
        raise Refused("the orphan branch exists already")
    git(["update-ref", "refs/heads/" + branch, orphan], repo)
    bundle = work / ("paired_kit_%s.bundle" % orphan[:8])
    git(["bundle", "create", str(bundle), "refs/heads/" + branch], repo)
    clone = work / "clone"
    git(["clone", "--quiet", "-b", branch, str(bundle), str(clone)], work)
    git(["bundle", "verify", str(bundle)], clone)
    if git(["rev-parse", "HEAD"], clone) != orphan:
        raise Refused("the clone's head is not the orphan commit")
    if git(["rev-list", "--count", "HEAD"], clone) != "1":
        raise Refused("the bundle carries history")
    names = git(["ls-tree", "-r", "--name-only", "HEAD"], clone).splitlines()
    if not names or any(not n.startswith(KIT_DIR + "/") for n in names):
        raise Refused("the bundle holds a file outside the kit folder")
    if kit_blobs(clone, "HEAD") != blobs:
        raise Refused("the bundle's kit differs from the source kit")
    data = bundle.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if not dry_run:
        target = dest / bundle.name
        if target.exists():
            raise Refused("the bundle exists already at the destination")
        dest.mkdir(parents=True, exist_ok=True)
        with open(target, "xb") as f:
            f.write(data)
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise Refused("the copied bundle differs")
    return bundle.name, len(data), digest, source, orphan


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    for k in ("repo", "ref", "dest", "work"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    name, size, digest, source, orphan = place(a.repo, a.ref, a.dest, a.work, a.dry_run)
    print("bundle %s size %d sha256 %s source %s orphan %s%s"
          % (name, size, digest, source, orphan, " (dry run)" if a.dry_run else ""))
    return 0


if __name__ == "__main__":
    sys.exit(run_main(main))
