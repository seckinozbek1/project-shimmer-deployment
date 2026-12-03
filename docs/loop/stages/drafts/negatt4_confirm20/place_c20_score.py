"""Place role S's C20_SCORE request (attempt 4 confirmation, negatt4_confirm20/LAUNCH_STEPS.md step 12). Same rules as
place_c20_build.py: write only into _xfer, exclusive create, every SHA-256 checked before and after, the request cut at
its lead notes with written and answer_by (written + 60 minutes) from the clock, refused on TO_FILL, a placeholder, an
em dash, an environment-variable prefix or a bare Windows path in a command.

What it copies (byte for byte, never opened as text and never printed): for each fetched light run results folder
(--results, repeatable: output/light_runs/NAT4C20/light-.../results), every regular file under
evidence/<light item>/B1/b1/nval40/ into C20_SCORE\\runs\\<light item>\\, listed in COPY_MANIFEST.json (schema
c20-copy-v1, files {rel: {bytes, sha256}}); the smoke gate's SMOKE_GATE.json; c20_compose.py and c20_paired.py held to
the SHA-256s the lead recorded. A light item found in two results folders, a link anywhere on a copied path, or a light
item outside --expect-items is refused. A light item with no pass folder is not copied and is printed as absent (the
composer then counts its items missing, rule 20).

    py -3.12 -X utf8 place_c20_score.py --c2 C2_HASH --ids-sha256 HEX --handback-sha256 HEX --kept-sha256 HEX
        --decision D-<n> --results DIR [--results DIR ...] --smoke-gate FILE --expect-items c01,c02,...
        --expect-compose-sha256 HEX --expect-paired-sha256 HEX --expect-request-sha256 HEX [--dry-run]
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re

import place_c20_build as pb

HERE = os.path.dirname(os.path.abspath(__file__))
REQUEST = 'REQUEST_ROLE_S_C20_SCORE.md'
FOLDER = os.path.join('gen', 'C20_SCORE')
TOOLS = ('c20_compose.py', 'c20_paired.py')
PASS = 'nval40'
COPY_SCHEMA = 'c20-copy-v1'
Refused = pb.Refused
refuse = pb.refuse


def pass_files(results, item):
    root = os.path.join(results, 'evidence', item, 'B1', 'b1', PASS)
    if not os.path.isdir(root):
        return None
    pb.no_link_on_path(root)
    out = []
    for d, dirs, files in os.walk(root, followlinks=False):
        for x in dirs:
            refuse(not pb.is_link(os.path.join(d, x)), 'a link or junction inside a pass folder: %s' % os.path.join(d, x))
        for x in files:
            p = os.path.join(d, x)
            refuse(not pb.is_link(p) and os.path.isfile(p), 'not a plain file inside a pass folder: %s' % p)
            out.append((os.path.relpath(p, root).replace('\\', '/'), p))
    return sorted(out)


def collect(results_dirs, expect):
    found, absent = {}, []
    for item in expect:
        hits = [(r, pass_files(r, item)) for r in results_dirs]
        hits = [(r, f) for r, f in hits if f is not None]
        refuse(len(hits) <= 1, 'light item %s has a pass folder in %d results folders' % (item, len(hits)))
        if hits:
            found[item] = hits[0][1]
        else:
            absent.append(item)
    for r in results_dirs:
        ev = os.path.join(r, 'evidence')
        refuse(os.path.isdir(ev), 'no evidence folder under %s' % r)
        extra = sorted(set(os.listdir(ev)) - set(expect))
        refuse(not extra, 'light items outside --expect-items under %s: %s' % (r, ','.join(extra)))
    return found, absent


def live_request(a, fills, now):
    with open(os.path.join(HERE, REQUEST), 'rb') as f:
        raw = f.read()
    refuse(pb.sha_bytes(raw) == a.expect_request_sha256.lower(),
           'the request draft is not the recorded one (%s)' % pb.sha_bytes(raw)[:12])
    text = raw.decode('utf-8')
    k = text.find(pb.NOTES)
    refuse(k > 0, 'no "%s" section to cut at' % pb.NOTES)
    text = text[:k].rstrip() + '\n'
    text = re.sub(r'(?m)^written: .*$', 'written: ' + pb.stamp(now), text, count=1)
    text = re.sub(r'(?m)^answer_by: .*$', 'answer_by: ' + pb.stamp(now + dt.timedelta(minutes=60)), text, count=1)
    for key in sorted(fills, key=len, reverse=True):
        refuse(key in text, '%s is not in the request' % key)
        text = text.replace(key, fills[key])
    for p in pb.PLACEHOLDERS:
        refuse(p not in text, 'the live request holds %s' % p)
    hit = [l for l in pb.commands(text) if pb.ENV_PREFIX.search(l)]
    refuse(not hit, 'a command of the live request has an environment-variable prefix')
    bare = pb.bare_paths(text)
    refuse(not bare, 'a command of the live request holds a path outside double quotes: %r' % (bare[0][:80] if bare else ''))
    refuse(chr(0x2014) not in text, 'the live request holds an em dash')
    return text.encode('utf-8')


def run(a):
    for name, v, n in (('--c2', a.c2, 40), ('--ids-sha256', a.ids_sha256, 64), ('--handback-sha256', a.handback_sha256, 64),
                       ('--kept-sha256', a.kept_sha256, 64), ('--expect-compose-sha256', a.expect_compose_sha256, 64),
                       ('--expect-paired-sha256', a.expect_paired_sha256, 64),
                       ('--expect-request-sha256', a.expect_request_sha256, 64)):
        refuse(re.fullmatch(r'[0-9a-fA-F]{%d}' % n, v) is not None, '%s takes %d hex characters' % (name, n))
    refuse(re.fullmatch(r'D-\d+', a.decision) is not None, '--decision is D-<n> (the stand-in route decision)')
    expect = [x for x in a.expect_items.split(',') if x]
    refuse(expect and len(set(expect)) == len(expect) and all(re.fullmatch(r'c\d{2}', x) for x in expect),
           '--expect-items is a comma list of distinct cNN light items')
    tools = {}
    for name, want in zip(TOOLS, (a.expect_compose_sha256, a.expect_paired_sha256)):
        with open(os.path.join(HERE, name), 'rb') as f:
            tools[name] = f.read()
        refuse(pb.sha_bytes(tools[name]) == want.lower(), '%s is not the recorded one' % name)
    pb.no_link_on_path(a.smoke_gate)
    with open(a.smoke_gate, 'rb') as f:
        gate = f.read()
    g = json.loads(gate.decode('utf-8'))
    refuse(g.get('schema') == 'nd36c2-smoke-gate-v1' and g.get('status') == 'PASS', 'the smoke gate is not a PASS')
    refuse(str(g.get('commit', '')).lower() == a.c2.lower(), 'the smoke gate is for another commit')
    found, absent = collect([os.path.abspath(r) for r in a.results], expect)
    entries, total = {}, 0
    for item in sorted(found):
        for rel, src in found[item]:
            with open(src, 'rb') as f:
                data = f.read()
            entries['runs/%s/%s' % (item, rel)] = (src, len(data), pb.sha_bytes(data))
            total += len(data)
    manifest = json.dumps({'schema': COPY_SCHEMA, 'files': {k: {'bytes': v[1], 'sha256': v[2]}
                                                            for k, v in sorted(entries.items())}},
                          indent=1, sort_keys=True).encode('utf-8') + b'\n'
    print('light items copied %d, absent %d (%s); files %d, bytes %d' % (
        len(found), len(absent), ','.join(absent) or 'none', len(entries), total))
    fills = {'TO_FILL_C2': a.c2.lower(), 'TO_FILL_IDS_SHA256': a.ids_sha256.lower(),
             'TO_FILL_COMPOSE_SHA256': a.expect_compose_sha256.lower(),
             'TO_FILL_PAIRED_SHA256': a.expect_paired_sha256.lower(), 'TO_FILL_SMOKE_GATE_SHA256': pb.sha_bytes(gate),
             'TO_FILL_COPY_MANIFEST_SHA256': pb.sha_bytes(manifest), 'TO_FILL_HANDBACK_SHA256': a.handback_sha256.lower(),
             'TO_FILL_KEPT_SHA256': a.kept_sha256.lower(), 'TO_FILL_DECISION': a.decision}
    text = live_request(a, fills, dt.datetime.now().astimezone())
    print('COPY_MANIFEST.json %s; SMOKE_GATE.json %s; live request %s' % (
        pb.sha_bytes(manifest), pb.sha_bytes(gate), pb.sha_bytes(text)))
    problem, free = pb.disk_problem(total / 1024 ** 3 + 0.05, a.xfer)
    refuse(problem is None, 'disk floor: %s' % problem)
    if a.dry_run:
        print('dry run: nothing written in _xfer')
        return 0
    target = os.path.join(a.xfer, FOLDER)
    pb.no_link_on_path(os.path.dirname(target))
    refuse(not os.path.lexists(target), '%s exists already (nothing is overwritten)' % FOLDER)
    os.makedirs(target, exist_ok=False)
    for rel, (src, n, s) in sorted(entries.items()):
        dst = os.path.join(target, *rel.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(src, 'rb') as f:
            refuse(pb.write_new(dst, f.read()) == s, '%s changed while copied' % rel)
    pb.write_new(os.path.join(target, 'COPY_MANIFEST.json'), manifest)
    pb.write_new(os.path.join(target, 'SMOKE_GATE.json'), gate)
    for name in TOOLS:
        pb.write_new(os.path.join(target, name), tools[name])
    pb.write_new(os.path.join(target, REQUEST), text)
    print('placed %s: %d run files, the manifest, the gate, two tools and the request' % (FOLDER, len(entries)))
    return 0


def parse(argv=None):
    ap = argparse.ArgumentParser()
    for n in ('c2', 'ids-sha256', 'handback-sha256', 'kept-sha256', 'decision', 'smoke-gate', 'expect-items',
              'expect-compose-sha256', 'expect-paired-sha256', 'expect-request-sha256'):
        ap.add_argument('--' + n, required=True)
    ap.add_argument('--results', action='append', required=True)
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--xfer', default=pb.X_BASE)
    return ap.parse_args(argv)


def main(argv=None):
    try:
        return run(parse(argv))
    except Refused as r:
        print('REFUSED: %s' % r)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
