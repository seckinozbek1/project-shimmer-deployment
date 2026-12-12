#!/usr/bin/env python3
"""Start one pod, once. Without --execute it only prints what the local guards say and contacts nothing.

    py -3.12 -X utf8 tools/runpod/rp_launch.py SPEC.json [--execute]

SPEC.json fields (no others): launch_id, kind (smoke or paid), gpu, gpu_count, image (name@sha256:...), disk_gb,
minutes, max_usd_per_gpu_hour, cost_cap_usd, workload_sha256 (the prompts and code package), command (a list: the
whole command, since our time limit replaces the image's own entry command); optional env (no secrets),
network_volume {volumeId, path} or door, data_center, ports, min_cuda ("12.9"), smoke_launch_id, fallback
{gpus, max_usd_per_gpu_hour}, same_card_as (a launch id), retry_of (written by the launch itself on a further try).

A card can go out of stock between the stock read and the create: RunPod then refuses with status 400 "no longer any
instances available". Only on exactly that refusal further tries follow, each a launch of its own, LAUNCH_ID-r1, -r2
(see launch()): the fallback's cards once each, in order, re-priced and re-capped; or, for a run held to one card type
(FACTORS-A: both sides of one comparison on one type; same_card_as, or a paid run on its smoke's card), the same type
again after a pause. The tools that follow the run (rp_door.py, rp_work.py fetch) take the launch id the line names.

A launch with door (true) has no volume: the package goes in and the results come out through pod_door.py over
RunPod's HTTPS proxy, by rp_door.py. It is never restricted work. Its token is made here, once, and only the token's
SHA-256 is handed to RunPod.

A launch with a network_volume runs its command through pod_entry.py: workload_sha256 is then the one `rp_work.py
send` printed, and the outputs come back by `rp_work.py fetch`. With neither (a bare smoke pod) nothing is kept,
so a paid run must have one of the two. Such a launch also names items_expected: the run counts as done only with exactly that
many item records. restricted (true for held or negotiation work): rp_work.py then prints ids and counts only.

Refuses unless: the limits file allows it, no stop is ordered, the watchman task is registered and its last pass is
fresh and "ok", the worst case fits the launch's own cap and the cap what is left of the hard limit, fewer launches
are open than allowed, RunPod's account is the one used before and its credit covers the cap, and a paid run names a
smoke launch that ended well (its fetched RESULT.json says so) on the same GPU, image and workload with a passing record by rp_smoke.py (RULES rule
32; the limits are the limits file's, never the spec's). A smoke run is held to the limits file's smoke_max_* too. The intent line is on disk before the one create call.

One-shot: a launch_id with an intent is never created again. A create with no clear answer is never repeated; the
pod is looked for by name and, if not found, the launch stays open at its full cap until it is closed.

The pod carries three time limits that do not need this laptop: `timeout` around its command with
restarts NEVER and terminateOnExit (the pod deletes itself), RunPod's own stopAt, and the deadline in its name.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import re
import sys
import tarfile
import zipfile
import zlib
from datetime import timedelta
from pathlib import Path, PureWindowsPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_core as core  # noqa: E402
import rp_api as api  # noqa: E402
import rp_close  # noqa: E402
import rp_door as door  # noqa: E402
import rp_s3 as s3  # noqa: E402
import rp_work as work  # noqa: E402

NEEDED = {'launch_id', 'kind', 'gpu', 'gpu_count', 'image', 'disk_gb', 'minutes', 'max_usd_per_gpu_hour',
          'cost_cap_usd', 'workload_sha256', 'command'}
OPTIONAL = {'env', 'network_volume', 'data_center', 'ports', 'min_cuda', 'smoke_launch_id', 'items_expected',
            'restricted', 'door', 'fallback', 'same_card_as', 'retry_of', 'reads_locked'}
SAME_AS_SMOKE = ('gpu', 'gpu_count', 'image', 'workload_sha256')
TIER0_SCRIPT = 'tools/runpod_jobs/pod_tier0.py'
REASON_SCRIPT = 'tools/runpod_jobs/pod_reason.py'
MEANING_SCRIPT = 'tools/runpod_jobs/pod_meaning.py'
FIRST_SCRIPTS = (TIER0_SCRIPT, REASON_SCRIPT, MEANING_SCRIPT)      # asked every prompt unless told `--first N`; both write tier0_run.json
FIRST_HEADS = [['python3', '-u', x] for x in FIRST_SCRIPTS]
SECRET_NAME = re.compile('KEY|TOKEN|SECRET|PASS|CREDENTIAL', re.I)
STOCK_GONE = 'no longer any instances available'    # RunPod's 400 at create when the card went between read and create
FALLBACK_MAX = 3            # fallback card types a spec may name, tried once each, in order
SAME_CARD_TRIES = 3         # a pinned card refused for stock: this many more tries of the same type,
SAME_CARD_PAUSE_S = 120     # each after this pause
PRICE_MARGIN = 1.03         # over the live price: rp_model.MARGIN is this one


def check_spec(spec):
    """The spec's problems, as a list of lines."""
    if not isinstance(spec, dict) or NEEDED - set(spec) or set(spec) - NEEDED - OPTIONAL:
        return ['the spec does not hold exactly the declared fields']

    def whole(v, low, high):
        return type(v) is int and low <= v <= high

    def positive(v):
        try:
            return core.number(v, 1e-9) > 0
        except ValueError:
            return False

    def text(v, pattern='.+'):
        return isinstance(v, str) and re.fullmatch(pattern, v) is not None
    env, vol, by_door = spec.get('env', {}), spec.get('network_volume'), spec.get('door', False)
    env_ok = isinstance(env, dict) and all(isinstance(v, str) for v in env.values())
    rules = [
        (isinstance(spec['launch_id'], str) and core.ID_RE.fullmatch(spec['launch_id']), 'launch_id: a-z, 0-9, hyphen'),
        (spec['kind'] in ('smoke', 'paid'), 'kind is smoke or paid'),
        (text(spec['gpu']), 'gpu is empty'),
        (whole(spec['gpu_count'], 1, 8), 'gpu_count is 1 to 8'),
        (text(spec['image'], r'.+@sha256:[0-9a-f]{64}'), 'image without a digest'),
        (whole(spec['disk_gb'], 1, 1000), 'disk_gb is 1 to 1000'),
        (whole(spec['minutes'], 1, 1440), 'minutes is 1 to 1440'),
        (positive(spec['max_usd_per_gpu_hour']) and positive(spec['cost_cap_usd']), 'a price or cap is not above 0'),
        (text(spec['workload_sha256'], '[0-9a-f]{64}'), 'workload_sha256 is not a SHA-256'),
        (isinstance(spec['command'], list) and spec['command'] and
         all(isinstance(c, str) and c for c in spec['command']), 'command is a list of words'),
        (env_ok, 'env is text to text'),
        (not (isinstance(env, dict) and any(SECRET_NAME.search(k) for k in env)),
         'env names a secret; secrets never go in a spec'),
        (vol is None or (isinstance(vol, dict) and set(vol) == {'volumeId', 'path'} and
                         text(vol['volumeId'], '[A-Za-z0-9_-]+') and text(vol['path'], '(/[a-z0-9_-]+)+')),
         'network_volume is {volumeId, path}'),
        ((vol is None and by_door is not True) or whole(spec.get('items_expected'), 1, 1000000),
         'a run whose results are kept names its items_expected'),
        (type(by_door) is bool, 'door is true or false'),
        (not by_door or vol is None, 'a run has a door or a network_volume, not both'),
        (not by_door or spec.get('restricted', False) is False, 'restricted work never goes through the door'),
        (not by_door or 'ports' not in spec, 'a door run names no ports'),
        (not (isinstance(env, dict) and door.ENV_NAME in env), 'the door\'s token is made by the launch, never named in a spec'),
        (type(spec.get('restricted', False)) is bool, 'restricted is true or false'),
        (vol is None or spec.get('data_center') in s3.CENTERS, 'a network_volume needs a data_center with the S3 API'),
        (vol is not None or by_door is True or spec['kind'] != 'paid',
         'a paid run needs a network_volume or the door: without one nothing is kept'),
        (fallback_ok(spec), 'fallback is {gpus: 1 to %d other card types, max_usd_per_gpu_hour}' % FALLBACK_MAX),
        ('same_card_as' not in spec or text(spec['same_card_as'], core.ID_RE.pattern), 'same_card_as names a launch'),
        ('fallback' not in spec or not pinned(spec),
         'a run held to one card type (same_card_as, or a paid run on its smoke\'s card) has no fallback'),
        ('retry_of' not in spec or text(spec['retry_of'], core.ID_RE.pattern), 'retry_of names a launch'),
        ('reads_locked' not in spec or text(spec['reads_locked'], r'D-[0-9]+'),
         'reads_locked names the decision id of the pre-registered look')]
    return [line for ok, line in rules if not ok]


LOCKED_CONFIG = core.ROOT / 'config' / 'locked_test_items.json'
LOCKED_DECISIONS = core.ROOT / 'docs' / 'loop' / 'DECISIONS.md'
LOCKED_WORDS = re.compile(r'[^0-9a-z]+')
LOCKED_NEST = 3             # tar inside tar inside tar: deeper is refused as unreadable
LOCKED_WINDOW = 6           # a listed id of up to this many words is found inside a string
LOCKED_FLAG = re.compile(r'--(items?|ids?|docs?|doc[-_]ids?|item[-_]ids?)(=|$)', re.I)


class Unreadable(Exception):
    """A member of the package that the locked-item scan cannot read."""


def words_of(text):
    return [w for w in LOCKED_WORDS.split(text.lower()) if w]


def pieces_of(text):
    """The candidates of one string: the whole string, each word, each run of up to LOCKED_WINDOW words joined by -."""
    words = words_of(text)
    out = {text.lower().strip(), *words}
    for n in range(2, LOCKED_WINDOW + 1):
        out.update('-'.join(words[i:i + n]) for i in range(len(words) - n + 1))
    return out


class Rules:
    """What is locked: id patterns (matched only in id positions), listed ids (matched anywhere), and the texts of
    the locked documents (SHA-256 of the normalised text, and every run of `shingle` words, matched anywhere)."""

    def __init__(self, path, roots=None):
        self.roots = roots
        try:
            cfg = json.loads(Path(path).read_text(encoding='utf-8'))
            lists = [cfg[k] for k in ('id_patterns', 'ids', 'id_files', 'id_keys', 'binary_extensions', 'text_files')]
            if not isinstance(cfg, dict) or not all(isinstance(x, list) for x in lists) or \
                    not all(isinstance(x, str) for x in cfg['id_patterns'] + cfg['id_keys'] + cfg['binary_extensions'] +
                            cfg['text_files'] + cfg['id_files']):
                raise ValueError('shape')
            self.patterns = [re.compile(x, re.I) for x in cfg['id_patterns']]
            self.id_keys = {x.lower() for x in cfg['id_keys']}
            self.binary = tuple(x.lower() for x in cfg['binary_extensions'])
            self.k = cfg['shingle_words']
            if type(self.k) is not int or not 4 <= self.k <= 40 or not self.patterns or not cfg['text_files']:
                raise ValueError('shape')
            listed = [str(i) for i in cfg['ids']]
            for f in cfg['id_files']:
                got = json.loads((core.ROOT / f).read_text(encoding='utf-8-sig'))
                if not isinstance(got, list):
                    raise ValueError('id file')
                listed.extend(str(i) for i in got)
            self.ids = {'-'.join(words_of(i)) for i in listed if words_of(i)}
            self.id_first = {i.split('-')[0] for i in self.ids}
            self.hashes, self.shingles = set(), set()
            for f in cfg['text_files']:
                raw = (core.ROOT / f).read_bytes().replace(b'\r\n', b'\n')
                if hashlib.sha256(raw).hexdigest() != cfg['text_sha256'][f]:
                    raise ValueError('a locked documents file differs from its pinned SHA-256')
                docs = [d for d in json.loads(raw.decode('utf-8'))['documents']
                        if any(r.fullmatch(str(d['id'])) for r in self.patterns)]
                if not docs:
                    raise ValueError('no locked document in %s' % f)
                for d in docs:
                    ws = words_of(d['text'])
                    self.hashes.add(hashlib.sha256(' '.join(ws).encode()).hexdigest())
                    self.shingles.update(' '.join(ws[i:i + self.k]) for i in range(len(ws) - self.k + 1))
            self.first = {x.split(' ')[0] for x in self.shingles}
            pin = json.loads((core.ROOT / cfg['adapter_pin']).read_text(encoding='utf-8'))
            self.allowed = allowed_looks(path)
            self.pinned = set()
            walk_pin(pin, self.pinned)
            self.dev = dev_adapters(cfg)
        except (OSError, KeyError, TypeError, AttributeError, re.error) as exc:
            raise ValueError(type(exc).__name__) from exc


HEX64 = re.compile(r'[0-9a-f]{64}')
DEV_KEYS = {'weights_sha256', 'config_sha256', 'trained_on', 'trained_on_sha256', 'decision', 'note'}


def dev_adapters(cfg):
    """The declared development adapters of the config (dev_adapters; absent is none): {sha256: entry} for each
    entry's weights and config file. A bad shape is a ValueError, like the rest of the config."""
    got = cfg.get('dev_adapters', [])
    if not isinstance(got, list):
        raise ValueError('dev_adapters')
    out = {}
    for e in got:
        if not isinstance(e, dict) or set(e) != DEV_KEYS:
            raise ValueError('dev_adapters entry')
        files = e['trained_on']
        if not isinstance(files, list) or not files or not all(isinstance(f, str) and f for f in files) or \
                len(set(files)) != len(files):
            raise ValueError('dev_adapters trained_on')
        for f in files:      # relative, no '..', and a JSON text file: never an opaque binary
            parts = re.split(r'[\\/]', f)
            if Path(f).is_absolute() or PureWindowsPath(f).is_absolute() or f.startswith(('/', '\\')) or '..' in parts \
                    or not f.lower().endswith(('.json', '.jsonl')):
                raise ValueError('dev_adapters trained_on path')
        sums = e['trained_on_sha256']
        if not isinstance(sums, dict) or set(sums) != set(files) or \
                not all(isinstance(v, str) and HEX64.fullmatch(v) for v in sums.values()):
            raise ValueError('dev_adapters trained_on_sha256')
        if not all(isinstance(e[k], str) and HEX64.fullmatch(e[k]) for k in ('weights_sha256', 'config_sha256')) or \
                e['weights_sha256'] == e['config_sha256']:
            raise ValueError('dev_adapters sha256')
        if not isinstance(e['decision'], str) or not re.fullmatch(r'D-[0-9]+', e['decision']) or \
                not isinstance(e['note'], str) or not e['note']:
            raise ValueError('dev_adapters decision or note')
        for k in ('weights_sha256', 'config_sha256'):
            if e[k] in out:
                raise ValueError('dev_adapters duplicate sha256')
            out[e[k]] = e
    return out


def dev_file(rel, roots=None):
    """The bytes of one training input file (LF-normalised), found under the repository or, for a gitignored
    output file, under the main checkout (roots: a proof's own); the resolved path must stay under its root.
    None when it is not there."""
    if roots is None:
        roots = [core.ROOT]
        try:
            roots.append(core.Ctx._loop_module('shared_paths').main_checkout(start=core.HERE))
        except Exception:       # noqa: BLE001  no main checkout found: the repository alone
            pass
    for root in roots:
        path = (Path(root) / rel).resolve()
        try:
            path.relative_to(Path(root).resolve())
        except ValueError:
            return None
        if path.is_file():
            return path.read_bytes().replace(b'\r\n', b'\n')
    return None


def dev_problem(rules, sha):
    """None when this store sha is a declared development adapter file whose every training input file exists,
    matches its recorded SHA-256 and holds no locked test item; else the reason (a count at most, never a text)."""
    entry = rules.dev.get(sha)
    if entry is None:
        return 'the door store holds a file that is not an adapter named by config/final_models.json'
    for rel in entry['trained_on']:
        data = dev_file(rel, rules.roots)
        if data is None:
            return 'the training input %s of a declared development adapter is not there' % rel
        if hashlib.sha256(data).hexdigest() != entry['trained_on_sha256'][rel]:
            return 'the training input %s of a declared development adapter differs from its recorded SHA-256' % rel
        scan = Scan(rules)
        if tarfile.is_tarfile(io.BytesIO(data)) or zipfile.is_zipfile(io.BytesIO(data)):
            return 'the training input %s of a declared development adapter is an archive, not JSON text' % rel
        try:
            text = data.decode('utf-8-sig')
            scan.ident(rel)
            if rel.lower().endswith('.jsonl'):
                for line in text.splitlines():
                    if line.strip():
                        scan.value(json.loads(line))
            else:
                scan.value(json.loads(text))
            scan.flush()
        except (UnicodeDecodeError, ValueError, RecursionError):
            return 'the training input %s of a declared development adapter is not readable JSON text' % rel
        if scan.hits:
            return 'the training input %s of a declared development adapter holds %d locked test item(s)' % (
                rel, len(scan.hits))
    return None


def allowed_looks(path):
    """The decision ids a spec may name in reads_locked (config allowed_looks); ValueError when the config is bad."""
    try:
        got = json.loads(Path(path).read_text(encoding='utf-8'))['allowed_looks']
        if not isinstance(got, list) or not all(isinstance(x, str) for x in got):
            raise ValueError('shape')
        return got
    except (OSError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError(type(exc).__name__) from exc


def walk_pin(value, out, under=False):
    """Every sha256 value under a `files` key of the pin file: the adapters a store entry may be."""
    if isinstance(value, dict):
        for k, v in value.items():
            if under and k == 'sha256' and isinstance(v, str):
                out.add(v)
            walk_pin(v, out, under or k == 'files')
    elif isinstance(value, list):
        for v in value:
            walk_pin(v, out, under)


class Scan:
    def __init__(self, rules):
        self.rules, self.hits, self.buf, self.keys = rules, set(), [], []

    def text(self, text, joined=True):
        """A string anywhere (free text, code, a key): its whole text against the locked texts now, and kept for flush,
        which reads the strings of one member joined. Never the t/u patterns."""
        r = self.rules
        ws = words_of(text)
        if len(ws) >= r.k and hashlib.sha256(' '.join(ws).encode()).hexdigest() in r.hashes:
            self.hits.add('text:whole')
        (self.buf if joined else self.keys).append(text)

    def flush(self):
        """The strings of one member (or of the command and env) joined: a locked text split into short strings is
        still one run of words. Listed ids and 12-word runs."""
        for strings in (self.buf, self.keys):            # key names are read apart from the values
            self.runs(words_of(' '.join(strings)))
        self.buf, self.keys = [], []

    def runs(self, ws):
        r = self.rules
        for i, w in enumerate(ws):
            if w in r.first and ' '.join(ws[i:i + r.k]) in r.shingles:
                self.hits.add('text:%s' % ' '.join(ws[i:i + r.k]))
            if w in r.id_first:
                for n in range(1, LOCKED_WINDOW + 1):
                    if '-'.join(ws[i:i + n]) in r.ids:
                        self.hits.add('id:%s' % '-'.join(ws[i:i + n]))

    def ident(self, text):
        """A string in an id position (an id-like key's value, a list element of one, a path, an --items value)."""
        for piece in pieces_of(text):
            if piece in self.rules.ids or any(r.fullmatch(piece) for r in self.rules.patterns):
                self.hits.add('id:' + piece)

    def key_is_id(self, key):
        k = key.lower()
        return k in self.rules.id_keys or k.endswith(('_id', '_ids'))

    def value(self, v, idpos=False, listed=False):
        if isinstance(v, dict):
            for k, x in v.items():
                self.text(str(k), False)
                if idpos and not listed:
                    self.ident(str(k))
                self.value(x, self.key_is_id(str(k)))
        elif isinstance(v, list):
            for x in v:
                self.value(x, idpos, True)
        else:
            self.text(str(v))
            if idpos:
                self.ident(str(v))

    def member(self, name, data, depth=0):
        """One member: its name is a path (id positions); a tar is read member by member; the raw bytes meet the text
        check first; .json and .jsonl are read as JSON (a BOM is allowed) with id positions; other text is free text;
        a member that is none of these is skipped only when its extension is a declared binary one."""
        if depth > LOCKED_NEST:
            raise Unreadable(name)
        self.ident(name)
        try:
            if tarfile.is_tarfile(io.BytesIO(data)):
                with tarfile.open(fileobj=io.BytesIO(data), mode='r:*') as tar:
                    for m in tar.getmembers():
                        if m.isdir():
                            continue
                        if not m.isfile():
                            raise Unreadable(m.name)
                        self.member(m.name, tar.extractfile(m).read(), depth + 1)
                return
            if zipfile.is_zipfile(io.BytesIO(data)):
                self.text(data.decode('utf-8', 'replace'))          # the raw bytes meet the text check first
                self.flush()
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    if z.comment or not data.startswith((b'PK\x03\x04', b'PK\x05\x06')):
                        raise Unreadable(name)                      # leading data or a comment can hide text
                    for info in z.infolist():
                        if not info.is_dir():
                            self.member(info.filename, z.read(info), depth + 1)
                return
            try:
                text = data.decode('utf-8-sig')
            except UnicodeDecodeError:
                self.text(data.decode('utf-8', 'replace'))
                self.flush()
                if name.lower().endswith(self.rules.binary):
                    return
                raise Unreadable(name)
            lower = name.lower()
            if lower.endswith('.json'):
                self.value(json.loads(text))
            elif lower.endswith('.jsonl'):
                for line in text.splitlines():
                    if line.strip():
                        self.value(json.loads(line))
            else:
                self.text(text)
            self.flush()
        except Unreadable:
            raise
        except (OSError, EOFError, ValueError, tarfile.TarError, zipfile.BadZipFile, NotImplementedError, RuntimeError,
                zlib.error, AttributeError) as exc:
            raise Unreadable(name) from exc

    def spec(self, spec):
        """The command words and env values of the spec; the value of --items, --ids, --doc... is in an id position."""
        idpos = False
        for w in spec.get('command', []):
            self.text(w)
            flag = LOCKED_FLAG.match(w)
            if w.startswith('--'):
                idpos = flag is not None
                if flag and '=' in w:
                    self.ident(w.split('=', 1)[1])
            elif idpos:
                self.ident(w)
        for k, v in (spec.get('env') or {}).items():
            self.text(v)
            if self.key_is_id(k) or k.lower().endswith('_items'):
                self.ident(v)
        self.flush()


def decision_known(decision):
    """The decision has its own entry line in the working copy's docs/loop/DECISIONS.md: a heading `## D-N` or a
    list line `- DATE TIME +03:00 D-N`; a mention in another entry does not count."""
    try:
        return re.search(r'(?m)^(?:## |- \d{4}-\d{2}-\d{2} \d{2}:\d{2} \+03:?00 )%s(?![0-9A-Za-z-])' % re.escape(decision),
                         LOCKED_DECISIONS.read_text(encoding='utf-8')) is not None
    except OSError:
        return False


def package_members(ctx, spec):
    """[(name, bytes)] of the door package's package.tar; Unreadable when it cannot be read or holds a member that
    is neither a file nor a directory."""
    try:
        upload = door.packed(ctx, spec['workload_sha256'])['uploads']['package.tar']
        with tarfile.open(upload, 'r:') as tar:
            out = []
            for m in tar.getmembers():
                if m.isfile():
                    out.append((m.name, tar.extractfile(m).read()))
                elif not m.isdir():
                    raise Unreadable(m.name)
            return out
    except Unreadable:
        raise
    except (OSError, EOFError, ValueError, KeyError, TypeError, AttributeError, tarfile.TarError) as exc:
        raise Unreadable('package.tar') from exc


def locked_problem(ctx, spec, path=None):
    """D-1509 B1: why this launch may not carry its input, or None. A door package's members, a volume package's
    listed names, and the spec's command and env are checked for locked test items; reads_locked (a decision with an
    entry in docs/loop/DECISIONS.md) allows a pre-registered look. Names a count only."""
    look, config = spec.get('reads_locked'), path or getattr(ctx, 'locked_config', None) or LOCKED_CONFIG
    if look:
        try:
            allowed = allowed_looks(config)
        except ValueError:
            return 'the list of locked test items cannot be read (config/locked_test_items.json)'
        if look not in allowed:
            return 'reads_locked names %s, which is not in allowed_looks of config/locked_test_items.json' % look
        return None if decision_known(look) else 'reads_locked names %s, which has no entry in docs/loop/DECISIONS.md' % look
    try:
        scan = Scan(Rules(config, getattr(ctx, 'dev_roots', None)))   # ctx.locked_config: a proof's own config
    except ValueError:
        return 'the list of locked test items cannot be read (config/locked_test_items.json)'
    scan.spec(spec)
    try:
        if spec.get('network_volume') and not spec.get('door'):
            try:
                got = json.loads((ctx.dir / 'packages' / (spec['workload_sha256'] + '.json')).read_text(encoding='utf-8'))
                names = list(json.loads(got['list'])['files'])
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                return 'the volume package record cannot be read for locked test items'
            for n in names:
                scan.ident(str(n))
        elif spec.get('door'):
            try:
                stores = [k[len('store/'):] for k in door.packed(ctx, spec['workload_sha256'])['uploads']
                          if k.startswith('store/')]
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                raise Unreadable('package record')
            for sha in stores:
                if sha not in scan.rules.pinned:
                    why = dev_problem(scan.rules, sha)      # a declared development adapter, or a refusal
                    if why:
                        return why
            for name, data in package_members(ctx, spec):
                scan.member(name, data)
    except Unreadable as exc:
        return 'the packed input cannot be read for locked test items (%s)' % exc
    return None if not scan.hits else (
        'the input holds %d locked test item(s) (config/locked_test_items.json); a pre-registered look names its '
        'decision in the spec field reads_locked' % len(scan.hits))


def fallback_ok(spec):
    if 'fallback' not in spec:
        return True
    f = spec['fallback']
    try:
        gpus, cap = f['gpus'], core.number(f['max_usd_per_gpu_hour'], 1e-9)
    except (KeyError, TypeError, ValueError):
        return False
    return isinstance(f, dict) and set(f) == {'gpus', 'max_usd_per_gpu_hour'} and isinstance(gpus, list) and \
        1 <= len(gpus) <= FALLBACK_MAX and len(set(gpus)) == len(gpus) and spec['gpu'] not in gpus and \
        all(isinstance(g, str) and g for g in gpus) and cap > 0


def pinned(spec):
    """FACTORS-A: the two sides of one comparison run on one card type. same_card_as names the launch whose card this
    run must have; a paid run is held to its smoke's card already (SAME_AS_SMOKE)."""
    return 'same_card_as' in spec or spec.get('kind') == 'paid'


NEVER_STARTED = 'same_card_as names a launch that never started; name the -rN that ran'


def started(entry):
    """A pod of this launch was made: its card is the one a comparison is held to."""
    return 'created' in entry and 'create_refused' not in entry


def card_problem(spec, launches):
    """A run pinned by same_card_as is on that launch's card type."""
    if 'same_card_as' not in spec:
        return None
    other = launches.get(spec['same_card_as'])
    if other is None:
        return 'same_card_as names no launch in the ledger'
    if not started(other):
        return NEVER_STARTED
    return None if other['intent'].get('gpu') == spec['gpu'] else \
        'same_card_as: this run is not on the card type of launch %s' % spec['same_card_as']


def disk_rate(spec, cfg):
    return spec['disk_gb'] * cfg['container_disk_usd_per_gb_month'] / core.HOURS_PER_MONTH


def worst_case(spec, cfg):
    """USD if the pod runs to its deadline and the watchman ends it one late pass after."""
    return (spec['minutes'] * 60 + core.OVERRUN_S) / 3600 * (
        spec['max_usd_per_gpu_hour'] * spec['gpu_count'] + disk_rate(spec, cfg))


def task_problem(xml):
    """Why the watchman's scheduled task does not count as registered, or None. XML is read because schtasks'
    plain text changes with the Windows language."""
    if not xml:
        return 'the watchman task is not registered'
    settings = re.search(r'<Settings>.*?</Settings>', xml, re.S | re.I)
    settings_text = settings.group(0) if settings else ''
    if re.search(r'<Enabled>\s*false', settings_text, re.I):
        return 'the watchman task is disabled'
    if str(core.HERE / 'rp_reaper.py').lower() not in xml.lower() or '--execute' not in xml:
        return 'the watchman task does not run this rp_reaper.py --execute'
    every = re.search(r'<Interval>PT(\d+)M</Interval>', xml)
    if not every or int(every.group(1)) * 60 > core.REAPER_PERIOD_S:
        return 'the watchman task does not run every five minutes'
    if any(not re.search(r'<%s>\s*false' % tag, settings_text, re.I)
           for tag in ('DisallowStartIfOnBatteries', 'StopIfGoingOnBatteries')):
        return 'the watchman task stops on battery power'        # Windows' default when a tag is absent
    cut = re.search(r'<ExecutionTimeLimit>PT(\d+)M<', settings_text)
    if not cut or not 1 <= int(cut.group(1)) <= 4:
        return 'a hung watchman pass is not ended within 4 minutes'
    if not re.search(r'<StartWhenAvailable>\s*true', settings_text, re.I):
        return 'the watchman task does not make up a missed start'
    return None


def heartbeat_problem(ctx, max_age=core.HEARTBEAT_MAX_S):
    try:
        beat = json.loads(ctx.heartbeat.read_text(encoding='utf-8'))
        age = (ctx.now() - core.parse(beat['finished_utc'])).total_seconds()
    except (OSError, ValueError, KeyError, TypeError):
        return 'the watchman has left no readable heartbeat'
    if not -30 <= age <= max_age:
        return 'the watchman heartbeat is not fresh'
    if beat.get('status') != 'ok' or beat.get('execute') is not True or beat.get('alert_failed'):
        return 'the last watchman pass was not ok'
    return None


def smoke_size_problem(spec, cfg):
    """What may call itself a smoke run."""
    if spec['minutes'] > cfg['smoke_max_minutes'] or spec['gpu_count'] > cfg['smoke_max_gpus']:
        return 'too long or too many GPUs for a smoke run (smoke_max_* in the limits file)'
    cmd = spec['command']
    if len(cmd) < 3 or cmd[:2] != ['python3', '-u'] or cmd[2] not in cfg['smoke_allowed_scripts']:
        return ('a smoke run\'s command is exactly python3 -u <script> with a script path of '
                'smoke_allowed_scripts in the limits file; everything else is not smoke')
    names = {cmd[2].rsplit('/', 1)[-1]}
    cap = cfg['smoke_max_items']
    if cmd[2] in FIRST_SCRIPTS:
        # pod_tier0.py and pod_reason.py ask every prompt unless told otherwise: a smoke of it names `--first N`, N within the cap,
        # and the launch expects exactly N replies (G-20261212-1300)
        first = cmd[4] if len(cmd) == 5 and cmd[3] == '--first' else ''
        if not (first.isascii() and first.isdigit() and 1 <= int(first) <= cap):
            return ('a pod_tier0 or pod_reason smoke run\'s command ends in exactly --first N with N from 1 to smoke_max_items in '
                    'the limits file')
        if spec.get('items_expected') != int(first):
            return 'a pod_tier0 or pod_reason smoke run expects exactly the N of its --first items'
    if not names & set(cfg.get('smoke_item_cap_exempt', ())) and \
            isinstance(spec.get('items_expected'), int) and spec['items_expected'] > cap:
        return 'too many items for a smoke run (smoke_max_items in the limits file)'
    return None


GOOD_ENDS = ('closed', 'pod_gone', 'exited')       # exited: the watchman saw the pod in the moment it ended by itself


def ended_well(ctx, launch_id, entry):
    """The smoke launch ran and ended by itself or by a plain close (not refused, stopped, overdue or too dear), and
    its work was done: a good RESULT.json, fetched."""
    return 'created' in entry and entry.get('closed', {}).get('reason') in GOOD_ENDS and \
        work.result_problem(ctx, launch_id, entry) is None and tier0_first_problem(ctx, launch_id, entry) is None


def tier0_first_problem(ctx, launch_id, entry):
    """A pod_tier0 smoke must have said, in its own fetched result, the `first` it was run with and that it equals the
    items its spec expected: a package older than --first writes no such file, and so never counts as smoke."""
    intent = entry['intent']
    if intent.get('command_head') not in FIRST_HEADS:
        return None
    try:
        got = json.loads((work.home(ctx, launch_id) / 'tier0_run.json').read_text(encoding='utf-8'))
        result = json.loads((work.home(ctx, launch_id) / 'RESULT.json').read_text(encoding='utf-8'))
        named = 'tier0_run.json' in result['files']
        ok = named and type(got['first']) is int and got['first'] == intent.get('items_expected')
    except (OSError, ValueError, KeyError, TypeError):
        return 'a pod_tier0 or pod_reason smoke left no readable tier0_run.json (an older package ignores --first)'
    return None if ok else 'the pod_tier0 smoke\'s tier0_run.json does not carry the first it expected'


def replies_match(record, launch_id):
    """The record is of THIS launch, and the replies it counted are still the same file."""
    try:
        found = hashlib.sha256(Path(record['replies_file']).read_bytes()).hexdigest()
    except OSError:
        return False
    return record['launch_id'] == launch_id and record['replies_sha256'] == found


def rows_match(record):
    """The replies the record says it counted are the rows of its replies file, counted again here."""
    if str(core.LOOP) not in sys.path:
        sys.path.append(str(core.LOOP))
    import smoke_gate
    try:
        return len(smoke_gate.load_replies(record['replies_file'])) == record['replies']
    except smoke_gate.Fault:
        return False


def command_form_problem(entry, spec):
    """A paid run's command starts with the same three words as its smoke's: the same interpreter, flag and script."""
    if entry['intent'].get('command_head') != spec['command'][:3]:
        return 'the paid run\'s command form (its first three words) is not the smoke launch\'s'
    return None


def smoke_problem(ctx, spec, launches, cfg):
    """RULES rule 32: why a run may not start without more smoke proof, or None."""
    if spec['kind'] == 'smoke':
        return smoke_size_problem(spec, cfg)
    lid = spec.get('smoke_launch_id')
    entry = launches.get(lid)
    if entry is None or not ended_well(ctx, lid, entry):
        return 'a paid run needs a smoke launch that ended well'
    if entry['intent'].get('kind') != 'smoke' or any(entry['intent'].get(k) != spec[k] for k in SAME_AS_SMOKE):
        return 'the smoke launch was not on the same GPU, image and workload'
    form = command_form_problem(entry, spec)
    if form:
        return form
    try:
        got = json.loads((ctx.dir / 'smoke' / (lid + '.json')).read_text(encoding='utf-8'))
        allowed = core.smoke_allowance(cfg, got.get('reply_form', 'json'), core.number(got['replies']),
                                       entry['intent'].get('command_head'))
        good =got['schema'] == 'smoke-gate-counts-v1' and got['status'] == 'PASS' and got['counts'] and all(
            n <= allowed.get(c, 0) for c, n in got['counts'].items()) and got['completeness_run'] is True
        enough = core.number(got['replies']) >= cfg['smoke_min_replies']
        same = replies_match(got, lid) and rows_match(got)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return 'a paid run needs a readable smoke record (rp_smoke.py)'
    if not good:
        return 'the smoke gate did not pass at the limits file\'s limits, completeness included'
    if not enough:
        return 'the smoke run has too few replies'
    return None if same else 'the smoke record is not of that launch\'s replies'


def spend_problem(ctx, cfg, launches, spec):
    """Why the hard limit does not allow this launch, or None."""
    limit, worst = cfg['hard_limit_usd'], worst_case(spec, cfg)
    if limit <= 0:
        return 'the hard spend limit is 0: the owner has not set it'
    if worst > spec['cost_cap_usd']:
        return 'the worst case %.2f USD is over this launch\'s cap %.2f USD' % (worst, spec['cost_cap_usd'])
    until = ctx.now() + timedelta(minutes=spec['minutes'], seconds=core.OVERRUN_S)
    have = core.committed_usd(ctx, cfg, launches, until)
    if have + spec['cost_cap_usd'] > limit:
        return 'spent and promised %.2f + cap %.2f is over the hard limit %.2f USD' % (have, spec['cost_cap_usd'], limit)
    return None


def stop_problem(ctx):
    return 'a stop is ordered (STOP_ALL)' if core.stop_ordered(ctx) else None


def open_problem(launches, cfg):
    if sum(core.is_open(e) for e in launches.values()) >= cfg['max_open_launches']:
        return 'as many launches as allowed are open'
    return None


def switch_problem(cfg):
    return None if core.starts_allowed(cfg) else \
        'starting is switched off (launches_enabled in config/runpod_limits.json)'


def local_problems(ctx, spec):
    """Every refusal that needs no contact with RunPod."""
    bad = check_spec(spec)
    if bad:
        return bad
    try:
        cfg, launches = core.limits(ctx), core.view(ctx)
    except (core.Refused, core.LedgerError) as exc:
        return [str(exc)]
    return [x for x in (switch_problem(cfg), stop_problem(ctx), open_problem(launches, cfg),
                        task_problem(ctx.task_xml()), heartbeat_problem(ctx), spend_problem(ctx, cfg, launches, spec),
                        core.trial_problem(ctx, cfg, launches, spec['cost_cap_usd']),
                        smoke_problem(ctx, spec, launches, cfg), card_problem(spec, launches),
                        work.package_problem(ctx, spec),
                        door.package_problem(ctx, spec), locked_problem(ctx, spec)) if x]


def live_problem(client, cfg, spec, launches):
    """(refusal or None, account id): what RunPod says now of its price, our account, its credit, and the volume
    it mounts when that volume's cost is not counted (the owner's other volumes are his, and only alerted)."""
    try:
        account, credit = client.account_id(), client.balance()
        price, volumes = client.price(spec['gpu']), client.network_volumes()
    except api.Unreadable as exc:
        return str(exc), None
    if any(e['intent'].get('account_id') != account for e in launches.values()):
        return 'the key belongs to another RunPod account than the ledger\'s launches', None
    if credit is not None and credit < spec['cost_cap_usd']:
        return 'the account\'s credit does not cover this launch\'s cap', None
    if price > spec['max_usd_per_gpu_hour']:
        return 'the live price %.4f is over the declared %.4f USD per GPU hour' % (
            price, spec['max_usd_per_gpu_hour']), None
    if (spec.get('network_volume') or {}).get('volumeId') in core.undeclared_volumes(cfg, volumes):
        return 'the network volume this launch mounts is not declared in the limits file', None
    return None, account


def body_of(spec, name, deadline, token_sha=None):
    body = dict(name=name, cloud='SECURE', image=spec['image'], disk=spec['disk_gb'],
                gpu={'id': spec['gpu'], 'count': spec['gpu_count']},
                env=dict(spec.get('env', {}), SHIMMER_DEADLINE_UTC=core.stamp(deadline)),
                stopAt=core.stamp(deadline), restarts={'policy': 'NEVER', 'terminateOnExit': True},
                entrypoint=['timeout', '--kill-after=60', str(spec['minutes'] * 60)], cmd=spec['command'])
    if spec.get('min_cuda'):
        body['gpu']['minCudaVersion'] = spec['min_cuda']
    if spec.get('network_volume'):
        body['cmd'] = work.pod_command(spec)
        body['mounts'] = {'network': [spec['network_volume']]}
    if token_sha:
        body['cmd'], body['ports'] = door.pod_command(spec), ['%d/http' % door.pod_door.PORT]
        body['env'][door.ENV_NAME] = token_sha
    if spec.get('data_center'):
        body['dataCenterIds'] = [spec['data_center']]
    if spec.get('ports'):
        body['ports'] = spec['ports']
    return body


def prior_launch(ctx, launch_id):
    """The ledger's entry for this id: the one-shot rule."""
    return core.view(ctx).get(launch_id)


def already(prior, sha):
    if not core.is_open(prior):
        return core.REFUSED, 'refused: this launch_id is closed; a new run needs a new launch_id'
    if prior['intent'].get('spec_sha256') != sha:
        return core.REFUSED, 'refused: this launch_id was launched with a different spec'
    return core.OK, 'already launched: pod %s' % prior.get('created', {}).get('pod_id', 'not confirmed, see rp_close.py')


def launch(ctx, client, spec):
    """(exit code, line). launch_one; when RunPod refuses its create because the card went out of stock (STOCK_GONE),
    the next tries, each a launch of its own (a new launch id, LAUNCH_ID-rN, and its own intent line, with every guard
    again): a pinned run (pinned) waits SAME_CARD_PAUSE_S and tries the same card type, at most SAME_CARD_TRIES
    times; any other run tries each card of its spec's fallback once, in order, re-priced at the live price and
    re-capped, never above the fallback's max_usd_per_gpu_hour."""
    fresh = not check_spec(spec) and prior_launch(ctx, spec['launch_id']) is None
    code, line = launch_one(ctx, client, spec)
    lines, last, n = [line], spec['launch_id'], 0
    if not fresh:
        return code, line
    for card in next_cards(spec):
        if not stock_refused(ctx, last):
            break
        lid = '%s-r%d' % (spec['launch_id'], n + 1)
        if not core.ID_RE.fullmatch(lid):
            lines.append('no further try: launch id %s is too long' % lid)
            break
        if card is None:
            ctx.sleep(SAME_CARD_PAUSE_S)
            nxt = dict(spec, launch_id=lid, retry_of=spec['launch_id'])
        else:
            nxt, why = repriced(ctx, client, spec, lid, card)
            if why:
                lines.append('%s not tried: %s' % (card, why))
                continue                # the last try's refusal stands; the next fallback card may fit
        code, line = launch_one(ctx, client, nxt)
        lines.append('%s on %s: %s' % (lid, nxt['gpu'], line))
        last, n = lid, n + 1
    return code, '; '.join(lines)


def next_cards(spec):
    """The card of each further try: None for the same card (a pinned run), else the fallback's in order."""
    return [None] * SAME_CARD_TRIES if pinned(spec) else list(spec.get('fallback', {}).get('gpus', []))


def stock_refused(ctx, launch_id):
    """RunPod refused this launch's create because no card of its type was left."""
    made = core.view(ctx).get(launch_id, {}).get('create_refused')
    return made is not None and made.get('status') == 400 and STOCK_GONE in str(made.get('why', '')).lower()


def above_fallback(price, spec):
    return price > spec['fallback']['max_usd_per_gpu_hour']


def repriced(ctx, client, spec, lid, card):
    """(spec of the try on `card`, None) or (None, why not): the live price with PRICE_MARGIN, under the fallback's
    max_usd_per_gpu_hour, and the cap the worst case at that price."""
    try:
        price = round(client.price(card) * PRICE_MARGIN, 4)
    except api.Unreadable as exc:
        return None, 'no live price (%s)' % exc
    if above_fallback(price, spec):
        return None, 'the live price %.4f is over the fallback\'s %.4f USD per GPU hour' % (
            price, spec['fallback']['max_usd_per_gpu_hour'])
    out = {k: v for k, v in spec.items() if k != 'fallback'}
    out.update(launch_id=lid, gpu=card, max_usd_per_gpu_hour=price, retry_of=spec['launch_id'])
    if 'SHIMMER_GPU' in out.get('env', {}):
        out['env'] = dict(out['env'], SHIMMER_GPU=card)
    out['cost_cap_usd'] = math.ceil(worst_case(out, core.limits(ctx)) * 100) / 100
    if over_approved(out['cost_cap_usd'], spec):
        return None, 'its cap %.2f is over the approved %.2f' % (out['cost_cap_usd'], spec['cost_cap_usd'])
    return out, None


def over_approved(cap, spec):
    """A further try never costs more than the spec that was approved."""
    return cap > spec['cost_cap_usd']


def launch_one(ctx, client, spec):
    """(exit code, line). One-shot rule, local guards, live guards, intent on disk, then the one create."""
    bad = check_spec(spec)
    if bad:
        return core.REFUSED, 'refused: ' + '; '.join(bad)
    lid, sha = spec['launch_id'], hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
    prior = prior_launch(ctx, lid)
    if prior:
        return already(prior, sha)
    problems, account = local_problems(ctx, spec), None
    if not problems:
        found, account = live_problem(client, core.limits(ctx), spec, core.view(ctx))
        problems = [found] if found else []
    if problems:
        return core.REFUSED, 'refused: ' + '; '.join(problems)
    with core.ledger_lock(ctx):
        prior = prior_launch(ctx, lid)
        if prior:
            return already(prior, sha)
        problems = local_problems(ctx, spec)                    # again, with the ledger held
        if problems:
            return core.REFUSED, 'refused: ' + '; '.join(problems)
        deadline = ctx.now().replace(microsecond=0) + timedelta(minutes=spec['minutes'])
        name = core.pod_name(lid, deadline)
        token_sha = door.new_token(ctx, lid) if spec.get('door') else None
        write_intent(ctx, lid, name=name, deadline_utc=core.stamp(deadline), spec_sha256=sha, kind=spec['kind'],
                     cost_cap_usd=spec['cost_cap_usd'], disk_usd_per_hour=disk_rate(spec, core.limits(ctx)),
                     max_usd_per_hour=spec['max_usd_per_gpu_hour'] * spec['gpu_count'], account_id=account,
                     volume_id=(spec.get('network_volume') or {}).get('volumeId'),
                     data_center=spec.get('data_center'), items_expected=spec.get('items_expected'),
                     restricted=spec.get('restricted', False), door=spec.get('door', False),
                     command_head=spec['command'][:3], retry_of=spec.get('retry_of'), reads_locked=spec.get('reads_locked'),
                     **{k: spec[k] for k in SAME_AS_SMOKE})
    try:
        return create(ctx, client, spec, lid, name, deadline, token_sha)
    except Exception as exc:  # noqa: BLE001 - a pod may be running: never let this read as a plain refusal
        ctx.alert('launch:' + lid, 'launch %s failed (%s) after its intent; a pod may be running until its deadline.'
                  % (lid, type(exc).__name__))
        return core.UNCONFIRMED, 'failed after the intent (%s); run rp_close.py for this launch_id' % type(exc).__name__


def write_intent(ctx, lid, **fields):
    core.append(ctx, 'intent', lid, **fields)


def note(ctx, event, lid, **fields):
    """A ledger line after the create. True when written; a failure alerts and never hides what RunPod did."""
    try:
        with core.ledger_lock(ctx):
            core.append(ctx, event, lid, **fields)
        return True
    except Exception as exc:  # noqa: BLE001
        ctx.alert('unrecorded:' + lid, 'the ledger line "%s" of launch %s could not be written (%s).' % (
            event, lid, type(exc).__name__))
        return False


def hourly(spec, pod):
    """The pod's rate, or the declared highest when RunPod's answer does not give one."""
    return pod['cost'] if pod['cost'] is not None else spec['max_usd_per_gpu_hour'] * spec['gpu_count']


def create(ctx, client, spec, lid, name, deadline, token_sha=None):
    try:
        status, pod = client.create(body_of(spec, name, deadline, token_sha))
    except Exception:  # noqa: BLE001 - the pod may exist: look for it, never repeat
        status, pod = None, None
    if status is not None and 400 <= status < 500 and status != 408:
        ctx.alert('create_refused:' + lid, 'RunPod refused launch %s (status %d).' % (lid, status))
        why = getattr(client, 'refusal', '')
        if note(ctx, 'create_refused', lid, status=status, why=why):
            return core.REFUSED, 'RunPod refused the create (status %d); nothing was started%s' % (
                status, ': ' + why if why else '')
        return core.UNCONFIRMED, 'RunPod refused the create (status %d), and the ledger could not record it' % status
    if status != 201 or pod is None:
        note(ctx, 'create_unknown', lid, status=status)
        try:
            found = [p for p in client.pods() if p['name'] == name and p['status'] != 'TERMINATED']
        except Exception:  # noqa: BLE001
            found = []
        if len(found) != 1:
            ctx.alert('create_unknown:' + lid, 'the create of launch %s had no clear answer and no single pod was '
                                               'found; the watchman holds its deadline.' % lid)
            return core.UNCONFIRMED, 'the create had no clear answer; run rp_close.py for this launch_id'
        pod = found[0]
    if not note(ctx, 'created', lid, pod_id=pod['id'], usd_per_hour=hourly(spec, pod)):
        left = core.terminate_and_confirm(ctx, client, [pod['id']])     # a pod that cannot be recorded does not run
        ctx.alert('unrecorded_pod:' + lid, 'a pod could not be recorded and was ended%s.' % (
            ' (NOT confirmed)' if left else ''))
        return core.UNCONFIRMED, 'the pod could not be recorded and was ended'
    if pod['cost'] is None:
        ctx.alert('rate_unknown:' + lid, 'RunPod gave no rate for launch %s; the declared rate is counted.' % lid)
    if rate_too_high(spec, pod):
        ctx.alert('too_dear:' + lid, 'launch %s costs more than declared and is being ended.' % lid)
        code, line = rp_close.close(ctx, client, lid, reason='rate_over_declared')
        return max(code, core.REFUSED), 'the pod costs more than declared: ' + line
    return core.OK, 'launched: pod %s, ends by %s' % (pod['id'], core.stamp(deadline))


def rate_too_high(spec, pod):
    return hourly(spec, pod) > spec['max_usd_per_gpu_hour'] * spec['gpu_count'] + 1e-9


def main(argv=None):
    ap = argparse.ArgumentParser(description='Start one RunPod pod, once')
    ap.add_argument('spec')
    ap.add_argument('--execute', action='store_true')
    a = ap.parse_args(argv)
    try:
        spec = json.loads(Path(a.spec).read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        print('refused: the spec cannot be read (%s)' % type(exc).__name__)
        return core.REFUSED
    ctx = core.Ctx()
    if not a.execute:
        bad = local_problems(ctx, spec)
        print('dry run, RunPod not contacted (price, credit and volumes not checked): ' +
              ('would refuse: ' + '; '.join(bad) if bad else 'the local guards allow it'))
        return core.REFUSED if bad else core.OK
    try:
        if switch_problem(core.limits(ctx)):
            raise core.Refused(switch_problem(core.limits(ctx)))        # before any key is read
        code, line = launch(ctx, api.real_client(ctx), spec)
    except (core.Refused, core.LedgerError) as exc:
        code, line = core.REFUSED, 'refused: %s' % exc
    print(line)
    return code


if __name__ == '__main__':
    sys.exit(main())
