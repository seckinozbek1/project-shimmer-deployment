"""Pre-push scan for a public push from the clean push clone (Seckin 12:21, 18 Nov: no push without a pre-push hook).

Git passes the refs being pushed on stdin, one line each: <local ref> <local sha> <remote ref> <remote sha>. For each
pushed commit this reads the lines it adds against the remote's commit (or the whole tree for a new ref) and refuses the
push on any key pattern: Anthropic, OpenAI, AWS and Google key shapes, and a long literal assigned to a credential-named
variable. A tag push is checked through the commit it points to. Since G-20261212-1300 item 8 it also refuses, from
config/public_pre_push.json: country names (the list is in the config), personal paths (a drive-letter, a git-bash
or a home-folder path with a user name), emails other than the allowed domains and noreply addresses, decision ids
(the letter D, a hyphen and digits) only in reader-facing text (the config's decision_id_paths: the readme, the results
page, the guides and the top of docs, never code, config, the changelog or the loop's own docs), and em and en dashes.
The key patterns run on every added line whatever the path; the other rules run on added lines and on the paths
themselves. A config list of exceptions, each a path, its reason and optionally the only rules it excepts (else every
rule but the key patterns), is applied to the paths it names. Prints counts and file:line only, never a matched
value; a path that itself hits is printed as "(path withheld)"; an unreadable config refuses the push.

Installed in the push clone as .git/hooks/pre-push:
    #!/bin/sh
    exec py -3.12 -X utf8 <main checkout>/tools/loop/public_pre_push.py "$@"
"""
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

ZERO = '0' * 40
CONFIG = Path(__file__).resolve().parents[2] / 'config' / 'public_pre_push.json'
MAX_LISTED = 100
# The prefixes are joined at run time so this file itself never matches the repository's own key scan.
SK, AWS, GOOGLE = 's' + 'k-', 'AK' + 'IA', 'AI' + 'za'
PATTERNS = (
    re.compile(SK + 'ant-' + r'[A-Za-z0-9_-]{8,}'),
    re.compile(SK + 'proj-' + r'[A-Za-z0-9_-]{8,}'),
    re.compile(r'\b' + SK + r'[A-Za-z0-9]{20,}'),
    re.compile(r'\b' + AWS + r'[A-Z0-9]{16}\b'),
    re.compile(r'\b' + GOOGLE + r'[A-Za-z0-9_-]{35}\b'),
    re.compile(r'''(?i)\b(api_key|secret|token|password)\s*[:=]\s*["'][A-Za-z0-9_\-]{16,}["']'''),
)


def no_window():
    """The child's creation flags through cloud_run_common.no_window (HIDDEN-A), read from this file's own tools/
    folder; the Windows no-window flag itself if it cannot be imported."""
    from pathlib import Path
    tools = str(Path(__file__).resolve().parents[1])
    try:
        sys.path.insert(0, tools)
        import cloud_run_common
        return cloud_run_common.no_window()
    except Exception:
        return 0x08000000 if sys.platform == 'win32' else 0
    finally:
        if sys.path and sys.path[0] == tools:
            sys.path.pop(0)


def git(*args):
    done = subprocess.run(['git'] + list(args), capture_output=True, text=True, encoding='utf-8', errors='replace',
                          creationflags=no_window())
    if done.returncode:
        raise SystemExit('public_pre_push: git %s failed; refusing the push' % ' '.join(args[:2]))
    return done.stdout


def load_config(path=None):
    """The scan's config, validated; SystemExit (the push is refused) when it cannot be read or is malformed."""
    try:
        cfg = json.loads(Path(path or CONFIG).read_text(encoding='utf-8'))
        assert isinstance(cfg['country_names'], list) and cfg['country_names'] and all(isinstance(n, str) for n in cfg['country_names'])
        for key in ('email_allowed_domains', 'email_allowed_local_parts_prefix', 'email_allowed_domain_suffixes',
                    'path_name_allowed', 'decision_id_paths'):
            assert isinstance(cfg[key], list)
        for item in cfg['allowed_exceptions']:
            assert isinstance(item['path'], str) and item['path'] and isinstance(item['reason'], str) and item['reason'].strip()
            assert item.get('rules') is None or (isinstance(item['rules'], list) and set(item['rules']) <= RULES)
    except (OSError, ValueError, KeyError, TypeError, AssertionError):
        raise SystemExit('public_pre_push: config/public_pre_push.json unreadable or malformed; refusing the push')
    return cfg


RULES = {'country', 'personal_path', 'email', 'decision_id', 'dash'}
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})')
EMAIL_LOCAL = re.compile(r'([A-Za-z0-9._%+-]+)@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')
PERSONAL_PATH = re.compile(r'(?:\b[A-Za-z]:[\\/]+Users[\\/]+|(?<![A-Za-z0-9_.])/[cC]/Users/|(?<![A-Za-z0-9_.])/home/)'
                           r'([^\\/\s<>%*"\'`:|?$(){}\[\]]+)')
DECISION_ID = re.compile(r'\bD-\d+')
DASHES = re.compile('[\u2014\u2013]')


def country_pattern(names):
    ordered = sorted(set(names), key=len, reverse=True)
    return re.compile(r'(?<![A-Za-z])(?:%s)(?![A-Za-z])' % '|'.join(re.escape(n) for n in ordered))


def exception_rules(path, cfg):
    """The rules the config excepts for this path: a set (empty when none), every non-key rule when the entry names
    none. A pattern is an exact path, a prefix ending in a slash, or an fnmatch pattern."""
    out = set()
    for item in cfg['allowed_exceptions']:
        pattern = item['path']
        if path == pattern or (pattern.endswith('/') and path.startswith(pattern)) or fnmatch.fnmatchcase(path, pattern):
            out |= set(item['rules']) if item.get('rules') else set(RULES)
    return out


def decision_scope(path, cfg):
    """True for a reader-facing path of decision_id_paths (an fnmatch pattern matches within its own folder depth)."""
    return any(fnmatch.fnmatchcase(path, pat) and path.count('/') == pat.count('/') for pat in cfg['decision_id_paths'])


def categories(path, line, cfg, countries):
    """The names of the rules an added line (or a path) breaks: key patterns always, the others unless the path's
    exceptions cover the rule."""
    found = ['key'] if any(p.search(line) for p in PATTERNS) else []
    skip = exception_rules(path, cfg)
    if 'country' not in skip and countries.search(line):
        found.append('country')
    if 'personal_path' not in skip and any(m.group(1) not in cfg['path_name_allowed'] for m in PERSONAL_PATH.finditer(line)):
        found.append('personal_path')
    if 'email' not in skip:
        for m in EMAIL.finditer(line):
            domain = m.group(1).lower()
            local = EMAIL_LOCAL.match(m.group(0)).group(1).lower()
            if (domain in cfg['email_allowed_domains'] or any(domain.endswith(s) for s in cfg['email_allowed_domain_suffixes'])
                    or any(local.startswith(p) for p in cfg['email_allowed_local_parts_prefix'])):
                continue
            found.append('email')
            break
    if 'decision_id' not in skip and DECISION_ID.search(line) and decision_scope(path, cfg):
        found.append('decision_id')
    if 'dash' not in skip and DASHES.search(line):
        found.append('dash')
    return found


_ESCAPES = {'a': 7, 'b': 8, 't': 9, 'n': 10, 'v': 11, 'f': 12, 'r': 13, '"': 34, '\\': 92}


def unquote(text):
    """A git C-quoted path ("...", octal and letter escapes) as text; an unquoted path as it is."""
    if len(text) < 2 or not (text.startswith('"') and text.endswith('"')):
        return text
    body, out, i = text[1:-1], bytearray(), 0
    while i < len(body):
        ch = body[i]
        if ch != '\\':
            out += ch.encode('utf-8')
            i += 1
        elif body[i + 1:i + 2] in _ESCAPES:
            out.append(_ESCAPES[body[i + 1]])
            i += 2
        elif re.fullmatch(r'[0-7]{3}', body[i + 1:i + 4]):
            out.append(int(body[i + 1:i + 4], 8))
            i += 4
        else:
            out += body[i].encode('utf-8')
            i += 1
    return out.decode('utf-8', errors='replace')


def parse_diff(diff):
    """[(path, line number, text)] of the added lines of a unified=0 diff. A file header is read only between a
    `diff --git` line and its first hunk, so an added line that itself begins with two plus signs is content."""
    items, path, number, in_hunk = [], None, 0, False
    for row in diff.splitlines():
        if not in_hunk and row.startswith('diff --git '):
            path = None
        elif not in_hunk and row.startswith('+++ '):
            name = unquote(row[4:].rstrip('\t'))
            path = name[2:] if name.startswith('b/') else None
        elif row.startswith('@@'):
            in_hunk = True
            m = re.match(r'@@ -\S+ \+(\d+)', row)
            number = int(m.group(1)) if m else 0
        elif row.startswith('diff --git '):
            in_hunk, path = False, None
        elif in_hunk and row.startswith('+'):
            items.append((path, number, row[1:]))
            number += 1
    return [i for i in items if i[0] is not None]


def parse_grep(output, local):
    """[(path, line number, text)] of `git grep -z -n` output (NUL after the name and after the number), so a path
    holding a colon or a quote is read whole."""
    items = []
    for row in output.split('\n'):
        parts = row.split('\0', 2)
        if len(parts) == 3 and parts[1].isdigit():
            name = parts[0][len(local) + 1:] if parts[0].startswith(local + ':') else parts[0]
            items.append((name, int(parts[1]), parts[2]))
    return items


def added_items(local, remote):
    """[(path, line number, text)] of the lines the push adds."""
    if remote == ZERO:
        # A new ref (a tag or branch): only what is not on the remote yet. A tag on a commit the remote already has
        # adds nothing; otherwise diff from the parent of the oldest new commit, or the whole tree for a root commit.
        new = git('rev-list', '--reverse', local, '--not', '--remotes=origin').split()
        if not new:
            return []
        parents = git('rev-list', '--parents', '-n', '1', new[0]).split()[1:]
        if not parents:
            return parse_grep(git('grep', '-I', '-n', '-z', '-e', '', local), local)
        remote = parents[0]
    return parse_diff(git('-c', 'core.quotepath=off', 'diff', '--unified=0', '--no-color', '--src-prefix=a/',
                          '--dst-prefix=b/', remote, local))


def changed_paths(local, remote):
    """The paths the push adds or changes (read NUL-separated, so no quoting), for the path scan."""
    if remote == ZERO:
        new = git('rev-list', '--reverse', local, '--not', '--remotes=origin').split()
        if not new:
            return []
        parents = git('rev-list', '--parents', '-n', '1', new[0]).split()[1:]
        if not parents:
            return [p for p in git('ls-tree', '-r', '--name-only', '-z', local).split('\0') if p]
        remote = parents[0]
    return [p for p in git('diff', '--name-only', '-z', '--diff-filter=AMRC', remote, local).split('\0') if p]


WITHHELD = '(path withheld)'


def scan(items, cfg, paths=()):
    """[(path or WITHHELD, line number, category)]: every rule an added line breaks, and every rule a path itself
    breaks (line 0, category path:<rule>). A path that hits is never returned by name, on any of its lines."""
    countries = country_pattern(cfg['country_names'])
    bad_paths = {}
    for path in sorted(set(p for p, _, _ in items) | set(paths)):
        found = categories(path, path, cfg, countries)
        if found:
            bad_paths[path] = found
    out = []
    for path in sorted(bad_paths):
        out += [(WITHHELD, 0, 'path:' + cat) for cat in bad_paths[path]]
    for path, number, text in items:
        shown = WITHHELD if path in bad_paths else path
        out += [(shown, number, cat) for cat in categories(path, text, cfg, countries)]
    return out


def main(stdin=None, config=None):
    cfg = load_config(config)
    refs = [l.split() for l in (stdin if stdin is not None else sys.stdin.read()).splitlines() if l.strip()]
    total = 0
    for local_ref, local, remote_ref, remote in refs:
        if local == ZERO:
            continue
        commit = git('rev-parse', local + '^{commit}').strip()
        base = git('rev-parse', remote + '^{commit}').strip() if remote != ZERO else ZERO
        items = added_items(commit, base)
        hits = scan(items, cfg, changed_paths(commit, base))
        keys = sum(1 for h in hits if h[2] == 'key')
        print('public_pre_push: %s: %d added lines scanned, %d key pattern hits' % (remote_ref, len(items), keys))
        if hits:
            counts = {}
            for _, _, cat in hits:
                counts[cat] = counts.get(cat, 0) + 1
            print('public_pre_push: %s: %d hits (%s)' % (remote_ref, len(hits), ', '.join(
                '%s %d' % (c, counts[c]) for c in sorted(counts))))
            for path, number, cat in hits[:MAX_LISTED]:
                print('public_pre_push:   %s:%d: %s' % (path, number, cat))
            if len(hits) > MAX_LISTED:
                print('public_pre_push:   ... %d more not listed' % (len(hits) - MAX_LISTED))
        total += len(hits)
    if total:
        print('public_pre_push: refused (%d hits); no value printed' % total)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
