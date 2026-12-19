#!/usr/bin/env python3
"""Extract the code block of each atlas finding from the pinned commit.
Input: ids.json ([{id,row}]). Output: blocks.jsonl. Read-only on the repos (git show only).
Usage: python3 extract.py ids.json blocks.jsonl CACHE_DIR  (fetches pinned files over HTTPS: GitHub raw, jsDelivr for npm/)
"""
import json, re, subprocess, sys, hashlib, os

IDS, OUT, REPOS = sys.argv[1], sys.argv[2], sys.argv[3]

import urllib.request, urllib.parse
CACHE = REPOS  # third argument: cache directory
os.makedirs(CACHE, exist_ok=True)
def http(url):
    key = os.path.join(CACHE, hashlib.sha256(url.encode()).hexdigest())
    if os.path.exists(key):
        t = open(key, encoding='utf-8', errors='replace').read()
        return (None if t == '\x00MISSING' else t)
    req = urllib.request.Request(url, headers={'User-Agent': 'enspq-ledger-blocks'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: t = r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        if e.code == 404: open(key, 'w').write('\x00MISSING'); return None
        raise
    open(key, 'w', encoding='utf-8').write(t); return t
def gh(path):
    r = subprocess.run(['gh', 'api', path], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None
_full = {}
def full_commit(owner_repo, commit):
    if len(commit) == 40: return commit
    k = owner_repo + '@' + commit
    if k not in _full:
        j = gh(f'repos/{owner_repo}/commits/{commit}'); _full[k] = j['sha'] if j else None
    return _full[k]
_sub = {}
def resolve_submodule(owner_repo, commit, path):
    """If path sits inside a submodule, return (owner_repo2, commit2, path2, prefix)."""
    parts = path.split('/')
    for i in range(len(parts) - 1, 0, -1):
        pre = '/'.join(parts[:i]); k = (owner_repo, commit, pre)
        if k not in _sub:
            j = gh(f'repos/{owner_repo}/contents/{urllib.parse.quote(pre)}?ref={commit}')
            _sub[k] = (j.get('submodule_git_url'), j.get('sha')) if isinstance(j, dict) and j.get('type') == 'submodule' else None
        if _sub[k]:
            url, sha = _sub[k]
            m = re.search(r'github\.com[:/]([^/]+/[^/.]+?)(\.git)?$', url or '')
            if m: return m.group(1), sha, '/'.join(parts[i:]), pre
    return None
def fetch(name, commit, path):
    """Return (text, owner_repo, commit, path, source)."""
    m = re.match(r'npm/((?:@[^/]+/)?[^/@]+)@([^/]+)/(.+)$', path)
    if m:
        t = http(f'https://cdn.jsdelivr.net/npm/{m.group(1)}@{m.group(2)}/{m.group(3)}')
        return t, None, None, path, f'npm {m.group(1)}@{m.group(2)}'
    owner_repo = 'ensdomains/' + name
    full = full_commit(owner_repo, commit)
    if not full: return None, owner_repo, commit, path, 'commit-unknown'
    t = http(f'https://raw.githubusercontent.com/{owner_repo}/{full}/{path}')
    if t is not None: return t, owner_repo, full, path, 'github'
    s = resolve_submodule(owner_repo, full, path)
    if s:
        r2, c2, p2, pre = s
        t = http(f'https://raw.githubusercontent.com/{r2}/{c2}/{p2}')
        return t, r2, c2, p2, f'submodule {pre}'
    return None, owner_repo, full, path, 'github'

def lang(path):
    e = path.rsplit('.', 1)[-1].lower()
    return {'sol': 'solidity', 'ts': 'ts', 'tsx': 'ts', 'js': 'js', 'mjs': 'js', 'cjs': 'js', 'jsx': 'js', 'go': 'go', 'rs': 'rust', 'py': 'python'}.get(e, e)

def strip_noise(line, state):
    """Remove strings and comments from one line for brace counting. state: in block comment."""
    out = []; i = 0; n = len(line)
    while i < n:
        if state['bc']:
            j = line.find('*/', i)
            if j < 0: return ''.join(out)
            state['bc'] = False; i = j + 2; continue
        c = line[i]
        if line.startswith('//', i): break
        if line.startswith('/*', i): state['bc'] = True; i += 2; continue
        if c in '"\'`':
            q = c; i += 1
            while i < n and line[i] != q:
                i += 2 if line[i] == '\\' else 1
            i += 1; continue
        out.append(c); i += 1
    return ''.join(out)

def block_end(lines, start, maxsig=20):
    """From the header line, find the matching closing brace. Returns (end, kind)."""
    state = {'bc': False}; depth = 0; opened = False
    for k in range(start, len(lines)):
        s = strip_noise(lines[k], state)
        if not opened:
            bi, si = s.find('{'), s.find(';')
            if si >= 0 and (bi < 0 or si < bi): return k, 'declaration'
            if bi < 0:
                if k - start > maxsig: return start, 'header-only'
                continue
            opened = True; s = s[bi:]
        for ch in s:
            if ch == '{': depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0: return k, 'block'
    return len(lines) - 1, 'unclosed'

def func_end(lines, start, lg, maxsig=150):
    """Function-aware end: skip the parameter list (it may hold braces), then match the body braces.
    Returns (end, kind). Falls back to block_end when the header has no parameter list before its first brace."""
    state = {'bc': False}; stream = []
    for k in range(start, min(len(lines), start + 4000)):
        for ch in strip_noise(lines[k], state): stream.append((ch, k))
        stream.append(('\n', k))
    chars = [c for c, _ in stream]
    try: p = chars.index('(')
    except ValueError: return block_end(lines, start)
    if '{' in chars[:p] or ';' in chars[:p] or stream[p][1] - start > maxsig: return block_end(lines, start)
    d = 0; i = p
    while i < len(chars):
        if chars[i] == '(': d += 1
        elif chars[i] == ')':
            d -= 1
            if d == 0: break
        i += 1
    if i >= len(chars): return len(lines) - 1, 'unclosed'
    pd = 0; ad = 0; j = i + 1
    while j < len(chars):
        c = chars[j]
        if c == '(': pd += 1
        elif c == ')': pd -= 1
        elif lg in ('ts', 'js') and c == '<': ad += 1
        elif lg in ('ts', 'js') and c == '>' and chars[j - 1] != '=': ad = max(0, ad - 1)
        elif c == ';' and pd == 0 and ad == 0: return stream[j][1], 'declaration'
        elif c == '{' and pd == 0 and ad == 0: break
        elif pd < 0: return stream[j][1], 'expression'
        if stream[j][1] - start > maxsig: return start, 'header-only'
        j += 1
    if j >= len(chars): return len(lines) - 1, 'unclosed'
    d = 0
    for m in range(j, len(chars)):
        if chars[m] == '{': d += 1
        elif chars[m] == '}':
            d -= 1
            if d == 0: return stream[m][1], 'block'
    return len(lines) - 1, 'unclosed'

def nparams(sig):
    inner = sig[sig.find('(') + 1: sig.rfind(')')].strip()
    if not inner: return 0
    d = 0; n = 1
    for ch in inner:
        if ch in '([': d += 1
        elif ch in ')]': d -= 1
        elif ch == ',' and d == 0: n += 1
    return n

def header_regexes(name, lg):
    n = re.escape(name)
    r = [rf'\bfunction\s*\*?\s*{n}\s*[(<]']
    if lg == 'go': r = [rf'^\s*func\s+(\([^)]*\)\s*)?{n}\s*[(\[]']
    elif lg in ('ts', 'js'):
        r += [rf'^\s*(export\s+)?(default\s+)?(public\s+|private\s+|protected\s+|static\s+|readonly\s+|async\s+|override\s+|get\s+|set\s+)*{n}\s*(<[^>]*>)?\s*\(',
              rf'\b(const|let|var)\s+{n}\s*(:[^=]+)?=\s*(async\s*)?(\(|function|[A-Za-z_$][\w$]*\s*=>)',
              rf'^\s*{n}\s*:\s*(async\s*)?(\(|function)']
    elif lg == 'solidity':
        r += [rf'\bmodifier\s+{n}\b', rf'\bconstructor\s*\(' if name == 'constructor' else r'(?!x)x', rf'\b(receive|fallback)\s*\(' if name in ('receive', 'fallback') else r'(?!x)x']
    elif lg == 'rust': r = [rf'\bfn\s+{n}\s*[(<]']
    elif lg == 'python': r = [rf'^\s*(async\s+)?def\s+{n}\s*\(']
    return [re.compile(x) for x in r]

def param_count_at(lines, k):
    txt = ' '.join(lines[k:k + 15]); i = txt.find('(')
    if i < 0: return -1
    d = 0
    for j in range(i, len(txt)):
        if txt[j] == '(': d += 1
        elif txt[j] == ')':
            d -= 1
            if d == 0: return nparams(txt[i:j + 1])
    return -1

def find_function(lines, name, lg, want_n=None, hint=None):
    rx = header_regexes(name, lg)
    hits = [k for k, l in enumerate(lines) if any(x.search(l) for x in rx)]
    if want_n is not None and len(hits) > 1:
        m = [k for k in hits if param_count_at(lines, k) == want_n]
        hits = m or hits
    if hint is not None and hits:
        hits.sort(key=lambda k: (k > hint, abs(hint - k)))
    return hits

def find_decl(lines, name):
    n = re.escape(name)
    rx = re.compile(rf'(\b{n}\b\s*(=|;|:)|\bmapping\b.*\b{n}\b|\b(const|let|var|type|interface|struct|enum|event|error)\s+{n}\b)')
    return [k for k, l in enumerate(lines) if rx.search(l) and not l.lstrip().startswith(('//', '*'))]

HEADER_ANY = re.compile(r'(=>|\bfunction\b|\bmodifier\b|\bconstructor\s*\(|^\s*func\s|\bfn\s+\w|^\s*(async\s+)?def\s|=>\s*\{|^\s*(export\s+)?(public\s+|private\s+|protected\s+|static\s+|async\s+)*[A-Za-z_$][\w$]*\s*\([^;]*\)\s*(:\s*[^={;]+)?\{)')

def enclosing(lines, line_idx, lg=None):
    best = None
    for k in range(line_idx, max(-1, line_idx - 400), -1):
        if HEADER_ANY.search(lines[k]):
            e, kind = func_end(lines, k, lg)
            if kind == 'block' and e >= line_idx:
                best = (k, e); break
    return best

def extract(fid):
    repo_c, rest = fid.split(':', 1)
    name, commit = repo_c.split('@', 1)
    parts = rest.split(':')
    path, slug = parts[0], parts[-1]
    sym = ':'.join(parts[1:-1])
    hint = None
    m = re.search(r'#L(\d+)$', slug)
    if m: hint = int(m.group(1)) - 1
    # submodule paths: sub/<org>/<repo>@<short>/<path>
    sm = re.match(r'sub/[^/]+/([^/@]+)@([0-9a-f]{6,40})/(.+)$', path)
    if sm: name, commit, path = sm.group(1), sm.group(2), sm.group(3)
    src, orepo, full, fpath, source = fetch(name, commit, path)
    base = {'id': fid, 'repo': orepo, 'commit': full or commit, 'path': fpath, 'symbol': sym, 'slug': slug, 'source': source}
    if src is None: return {**base, 'status': 'file-missing'}
    lines = src.split('\n'); lg = lang(path)
    s = e = None; method = None
    if sym.isdigit():
        li = int(sym) - 1
        enc = enclosing(lines, li, lg) if 0 <= li < len(lines) else None
        if enc: (s, e), method = enc, 'line-enclosing'
        elif 0 <= li < len(lines): s, e, method = max(0, li - 3), min(len(lines) - 1, li + 3), 'line-window'
    else:
        want = nparams(sym) if '(' in sym else None
        fn = sym.split('(')[0].split('.')[-1].strip()
        if ':' in fn: fn = fn.split(':')[-1]          # Contract.modifier:name()
        if '.modifier:' in sym or sym.startswith('modifier:'): fn = sym.split('modifier:')[1].split('(')[0]
        hits = find_function(lines, fn, lg, want, hint) if fn else []
        pre = sym.split('(')[0].split('.')
        if hits and len(pre) >= 2 and pre[-2] not in ('modifier',):
            # prefer a hit inside the named contract, class or object (Contract.fn, obj.method)
            px = re.compile(rf'\b(contract|abstract\s+contract|library|interface|class|const|let|var|function)\s+{re.escape(pre[-2])}\b')
            spans = []
            for k, l in enumerate(lines):
                if px.search(l):
                    e2, _ = block_end(lines, k, maxsig=60); spans.append((k, e2))
            inside = [h for h in hits if any(a0 <= h <= b0 for a0, b0 in spans)]
            if inside: hits = inside
        if hits:
            s = hits[0]; e, kind = func_end(lines, s, lg)
            method = 'function' if kind == 'block' else 'function-' + kind
        else:
            dh = find_decl(lines, fn) if fn else []
            if hint is not None and dh: dh.sort(key=lambda k: abs(hint - k))
            if dh:
                s = dh[0]; e, kind = block_end(lines, s, maxsig=30)
                if kind not in ('block', 'declaration'): e = s
                method = 'declaration'
            elif hint is not None and 0 <= hint < len(lines):
                enc = enclosing(lines, hint, lg)
                (s, e), method = (enc, 'hint-enclosing') if enc else ((max(0, hint - 3), min(len(lines) - 1, hint + 3)), 'hint-window')
    if s is None: return {**base, 'status': 'symbol-not-found', 'lang': lg}
    # include doc comments / decorators directly above? no: the block starts at its header
    code = '\n'.join(lines[s:e + 1])
    norm = re.sub(r'\s+', ' ', code).strip()
    return {**base, 'status': 'ok', 'method': method, 'lang': lg, 'start': s + 1, 'end': e + 1, 'lines': e - s + 1,
            'sha256': hashlib.sha256(code.encode()).hexdigest(), 'norm_sha256': hashlib.sha256(norm.encode()).hexdigest(),
            'url': (f'https://github.com/{orepo}/blob/{full}/{fpath}#L{s + 1}-L{e + 1}' if orepo else f'https://cdn.jsdelivr.net/{fpath}'), 'code': code}

ids = json.load(open(IDS))
with open(OUT, 'w') as f:
    for x in ids:
        if '@' not in x['id']:
            r = {'id': x['id'], 'status': 'no-code (website finding)'}
        else:
            try: r = extract(x['id'])
            except Exception as ex: r = {'id': x['id'], 'status': 'error: ' + type(ex).__name__}
        r['row'] = x['row']; f.write(json.dumps(r) + '\n')
