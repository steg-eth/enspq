"""Build ledger/rows.json for the enspq.eth ledger scaffold (task 1, 2026-12-15).

Reads the PRD section 4 sources in the audit repo. Writes nothing there.
One row per file (repo + path) with one or more findings that need new cryptography,
plus one row per public ENS website. The values follow build_v3.py: per file, the
audited commit with the latest date; among that commit's findings, the first step in
the atlas's order wins, and its Gate goes with it.

Run: python3 build.py   (writes rows.json and data/rows-index.json, fills index.html from template.html)
     python3 build.py --accept-keys   (only when the owner accepts a change to the row list; rewrites data/row-keys.json)
"""
import collections, json, os, re, sys

AUD = os.path.expanduser('~/Desktop/ens-pq-audit')
RX = f'{AUD}/review-explainer'
HERE = os.path.dirname(os.path.abspath(__file__))

# PRD 4 names update-path-v3z2.jsonl; build_v3.py reads v3z3 (decision 93: 6 unused findings out).
V3 = [json.loads(l) for l in open(f'{RX}/data/update-path-v3z4.jsonl')]
sys.path.insert(0, RX)
from classification import validate
validate(V3)
ASSIGNED = {}
for l in open(f'{RX}/data/assigned-v3y.jsonl'):
    r = json.loads(l); ASSIGNED[r['id']] = r
DATES = json.load(open(f'{RX}/data/commit-dates.json'))
CARDT = {k: v['title'] for k, v in json.load(open(f'{RX}/data/cards-v3y.json'))['cards'].items()}
CHEV = '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 2.5l3.5 3.5-3.5 3.5"/></svg>'
ARROW = '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 8.5l5-5M4.5 3.5h4v4"/></svg>'

# In use, planned, retired; the verify-unused overrides as in build_v3.py.
USE = {}
for l in open(f'{AUD}/update-path-check/inuse/result.jsonl'):
    o = json.loads(l); USE[o['id']] = o['use']
for l in open(f'{AUD}/update-path-check/inuse/verify-unused/result.jsonl'):
    o = json.loads(l)
    if o['verdict'] == 'published-only': USE[o['id']] = 'published'
    elif o['verdict'] == 'in-use': USE[o['id']] = 'in-use'
# Codex re-check of the 46 retired / not-yet-deployed labels (decisions 108 and 110): a finding whose label did not hold, or is unknown, has no label; same as build_v3.py.
for l in open(f'{AUD}/update-path-check/inuse/relabel46/result.jsonl'):
    o = json.loads(l)
    if o['verdict'] in ('in-use', 'unknown'): USE[o['id']] = o['verdict']
# Codex re-check of the 6 removed 'unused' findings (decisions 110b and 113): the 5 that return to the count carry the Published only chip; same as build_v3.py.
for l_ in open(f'{AUD}/update-path-check/inuse/unused6/result.jsonl'):
    o = json.loads(l_)
    if o['verdict'] != 'label-holds': USE[o['id']] = 'published'

# Gate, as in build_v3.py.
ROLE = {'the ENS DAO': 'ENS DAO', 'an ENS multisig': 'ENS multisig', 'an ENS-run service operator': 'service operator',
        'the deployer': 'Maintainers', 'the app maintainers': 'Maintainers'}
ONE = {'browsers and certificate authorities': 'Browsers and CAs', 'the DNS root': 'DNS root'}


def gate(s):
    w = s.get('waits_on')
    if w and w != 'nobody':
        if w in ONE: return ['o', ONE[w], w]
        if ',' in w or ' and ' in w: return ['o', 'Multi', w]
        return ['o', w[0].upper() + w[1:], w]
    r = s.get('ens_role')
    return ['r', ROLE.get(r, r or 'Maintainers'), None]


ORD = ['outside-only', 'user-wallet', 'dao-swappable', 'redeploy', 'app-release', 'operator-config']
SITES = 'Public ENS websites'

# The atlas's own table data: which cards list which file.
html = open(f'{RX}/card-v3.html').read()
dec = json.JSONDecoder()
CODE = dec.raw_decode(html, html.index(', CODE=') + len(', CODE='))[0]
LISTS = collections.defaultdict(set)   # (repo, path) -> cards
ATLAS = collections.defaultdict(list)  # (repo, path) -> (card, lv, g, td, st)
for card, c in CODE.items():
    for rp in c['repos']:
        for x in rp['rows']:
            LISTS[(rp['repo'], x['path'])].add(card)
            ATLAS[(rp['repo'], x['path'])].append((card, x['lv'][0], x['g'], x['td'], x.get('st')))

need = [r for r in V3 if r['needs_new_crypto'] == 'yes']
today = sum(1 for r in need if any(s.get('waits_on') == 'nobody' for s in r['sets']))

groups = collections.defaultdict(list)  # (repo, path) -> [(sha, finding, card)]
for r in need:
    a = ASSIGNED[r['id']]
    head = r['id'].split(':')[0]
    ct = 'T6' if (a['component'] == 'C1' and a['ctype'] == 'T3') else a['ctype']
    card = a['component'] + '-' + ct
    if '@' not in head:
        groups[(SITES, head)].append(('live', r, card)); continue
    short, sha = head.split('@')
    full = a['repo'] if '/' in (a['repo'] or '') else 'ensdomains/' + short
    groups[(full, a['path'])].append((sha, r, card))

rows = []
for (repo, path), fs in groups.items():
    latest = max({s for s, _, _ in fs}, key=lambda c: (DATES.get(f'{repo}@{c}') or '', c))
    # PRD 4: "If its findings have more than one update path, the row shows the first step" -> all the file's findings.
    td = any(any(x.get('waits_on') == 'nobody' for x in r['sets']) for s, r, _ in fs)
    if td:
        # Owner, 2026-12-19 ("fix obviously"): a row marked "ENS can start today" shows the path and gate of the set that can start (the first set that waits on nobody, as in Report table 7), not the first set of the finding, which may wait on someone else.
        first = lambda r: next(x for x in r['sets'] if x.get('waits_on') == 'nobody')
        at = [(first(r)['ens_action'], gate(first(r))) for s, r, _ in fs if any(x.get('waits_on') == 'nobody' for x in r['sets'])]
    else:
        at = [(r['sets'][0]['ens_action'], gate(r['sets'][0])) for s, r, _ in fs]
    # Ties on the same step: as build_v3.py, which sorts the JSON values, so an outside party ('o') comes before an ENS role ('r').
    act, gt = sorted(at, key=lambda v: (ORD.index(v[0]), json.dumps(list(v))))[0]
    u = {USE.get(r['id']) for _, r, _ in fs}
    st = {frozenset({'retired'}): 'retired', frozenset({'planned'}): 'planned', frozenset({'published'}): 'published'}.get(frozenset(u))
    own = {c for _, _, c in fs}
    listed = sorted(own & LISTS.get((repo, path), set())) if repo != SITES else sorted(own & LISTS.get((SITES, path), set()))
    rows.append({'repo': repo, 'path': path, 'sha': latest, 'act': act, 'g': gt, 'td': td, 'st': st,
                 'cards': listed, 'n': len(fs), 'fids': sorted(r['id'] for _, r, _ in fs)})

rows.sort(key=lambda x: (x['repo'] == SITES, x['repo'], x['path']))
nfiles = sum(1 for x in rows if x['repo'] != SITES)
nsites = len(rows) - nfiles
nrepos = len({x['repo'] for x in rows if x['repo'] != SITES})

# ---- checks ----
print(f'findings that need new cryptography: {len(need)}; can start today: {today}')
print(f'files: {nfiles} in {nrepos} repos; websites: {nsites}; rows: {len(rows)}')
print('findings covered by rows:', sum(x['n'] for x in rows))
print('status:', collections.Counter(x['st'] for x in rows))
print('update path:', collections.Counter(x['act'] for x in rows))
print('can-start rows:', sum(x['td'] for x in rows))
print('files with more than one update path:', sum(1 for fs in groups.values() if len({r['sets'][0]['ens_action'] for _, r, _ in fs}) > 1))
print('rows on more than one card:', sum(1 for x in rows if len(x['cards']) > 1), '| rows on no card:', [(x['repo'], x['path']) for x in rows if not x['cards']])
# Against the atlas: each card's row for the file should agree with the ledger row,
# except where the file sits on several cards and the ledger takes the first step.
diff = []
for x in rows:
    for card, lv, g, td, st in ATLAS.get((x['repo'], x['path']), []):
        if card not in x['cards']: continue
        if lv != x['act'] or g != x['g']:
            diff.append((x['repo'], x['path'], card, lv, g[1], '->', x['act'], x['g'][1]))
print('atlas card rows whose value differs from the ledger row:', len(diff))
for d in diff: print('   ', d)
multi = {(x['repo'], x['path']) for x in rows if len(x['cards']) > 1}
print('   of these, on files with more than one card:', sum(1 for d in diff if (d[0], d[1]) in multi))

# ---- render (atlas strings only: LBL, NOTE and the status chips are copied from card-v3.html) ----
from html import escape as esc
LBL = {'redeploy': 'contract redeploy', 'dao-swappable': 'DAO swap', 'operator-config': 'config change', 'app-release': 'app release',
       'user-wallet': 'wallet upgrade', 'outside-only': 'upstream fix'}
NOTE = {'redeploy': 'ENS deploys a new contract', 'dao-swappable': 'the DAO votes to replace this part', 'operator-config': 'the operator changes a setting',
        'app-release': 'the maintainers release a new version of the app', 'user-wallet': 'each holder moves to a post-quantum wallet; ENS changes no code',
        'outside-only': 'an outside party fixes it; ENS changes nothing'}
STX = {'retired': 'Retired', 'published': 'Published only', 'planned': 'Not yet deployed'}
STN = {'retired': 'ENS has replaced this contract, or no registry points to it.',
       'published': 'ENS publishes this code in an npm package. The check found no ENS use.',
       'planned': 'This code is not live yet. ENS plans to release it.'}
for k, v in LBL.items(): assert f"'{k}':'{v}'" in html, k
for k, v in NOTE.items(): assert f"'{k}':'{v}'" in html, k
for k in STX: assert STX[k] in html and STN[k] in html, k
assert 'ENS can start today.' in html and 'Waits on ' in html and 'Show ${total-LIM} more ${NN}' in html


def wb(t):
    return re.sub(r'([a-z0-9])([A-Z])', r'\1<wbr>\2', esc(t).replace('_', '_<wbr>'))


def path_html(p):
    i = p.rfind('/')
    if i < 0: return f'<span class="fn">{wb(p)}</span>'
    return '<span class="fd">' + '/<wbr>'.join(esc(p[:i + 1]).split('/')) + f'</span><span class="fn">{wb(p[i + 1:])}</span>'


def fold(cls, label, note, data=''):
    return (f'<span class="fw"><button type="button" class="chip {cls} fold" aria-expanded="false"{data}>{label}</button>'
            f'<span class="fs" role="note" hidden>{esc(note)}</span></span>')


def gate_html(g):
    t, l, full = g
    d = f' data-g="{esc(l)}"'
    if t == 'o' and full:
        return fold('gt-o', esc(l), f'Waits on {full}', d + f' title="Waits on {esc(full)}"')
    return f'<span class="chip gt-{t}"{d}>{esc(l)}</span>'


import itertools
XN = itertools.count(1)


LINKFIX = {f['old_url']: f['new_url'] for f in json.load(open(f'{RX}/data/link-fixes-2026-12-17.json'))}
# Ledger-only fixes (owner, 2026-12-19): two rows inside a contracts-v2 submodule, one withheld file name, one host that answers 404 at its root (new_url null = no link).
LINKFIX.update({f['old_url']: f['new_url'] for f in json.load(open(f'{HERE}/data/link-fixes-ledger-2026-12-19.json'))['fixes']})


def row_html(x, hid):
    site = x['repo'] == SITES
    href = f"https://{x['path']}/" if site else f"https://github.com/{x['repo']}/blob/{x['sha']}/{x['path']}"
    href = LINKFIX.get(href, href)  # the Atlas link fixes (owner, 2026-12-17): files inside git submodules link to the upstream repository
    if href: href = href.replace('[', '%5B').replace(']', '%5D')  # GitHub answers 404 for square brackets that are not percent-encoded (a [name] route folder)
    name = f'<code>{path_html(x["path"])}</code>'
    link = f'<a href="{esc(href)}" title="{esc(x["path"])}">{name}</a>' if href else f'<span title="{esc(x["path"])}">{name}</span>'
    dot = '<span class="tdm" aria-hidden="true"></span><span class="vh">ENS can start today. </span>' if x['td'] else ''
    st = ''
    if x['st']:
        st = ('<span class="fw st"><span class="vh">Status: </span><button type="button" class="chip c-st plain fold" aria-expanded="false">'
              f'{STX[x["st"]]}<span class="ar" aria-hidden="true">▸</span></button><span class="fs" role="note" hidden>{esc(STN[x["st"]])}</span></span>')
    # A chevron at the right edge of the file cell opens a row under it that lists the atlas cards of the file (owner, 2026-12-15); no card ID is shown, only the card title.
    xid = f'xp{next(XN)}'
    xb = (f'<button type="button" class="xb" aria-expanded="false" aria-controls="{xid}" aria-label="Show details for {esc(x["path"])}" title="Show details">{CHEV}</button>') if x['cards'] else ''
    xp = ''
    if x['cards']:
        items = ''.join(f'<li><a href="#" data-card="{c}">{esc(CARDT.get(c, ""))}{ARROW}</a></li>' for c in x['cards'])
        xp = f'<tr class="xp{" x" if hid else ""}" id="{xid}" hidden><td colspan="4"><div class="xi"><ul>{items}</ul></div></td></tr>'
    status = STX[x['st']] if x['st'] else 'not started'
    return (f'<tr role="row" data-p="{esc(x["repo"] + "/" + x["path"])}"{" class=\"x\"" if hid else ""}>'
            f'<td class="fc{" hostrow" if site else ""}">{dot}{link}{xb}{st}</td>'
            f'<td role="cell"><span class="vh">Update path: </span>{fold("plain", LBL[x["act"]], NOTE[x["act"]])}</td>'
            f'<td role="cell"><span class="vh">Gate: </span>{gate_html(x["g"])}</td>'
            f'<td role="cell"><span class="vh">Status: </span><span class="stv" data-status>{status}</span></td></tr>' + xp)


LIM = 10
ARCHIVED = {rp['repo'] for c in CODE.values() for rp in c['repos'] if rp.get('archived')}
# Six sections, the atlas's layers (NAV in card-v3.html, ids A to F, in that order).
# A row's layer is the first letter of its card IDs; the 2 rows with no card (ensdomains/ens) go under A.
NAV = dec.raw_decode(html, html.index('const NAV=') + len('const NAV='))[0]
LAYERS = [(L['id'], L['name']) for L in NAV]
assert [i for i, _ in LAYERS] == list('ABCDEF'), LAYERS
for x in rows:
    ls = {c[0] for c in x['cards']}
    assert len(ls) <= 1, (x['path'], x['cards'])
    x['layer'] = ls.pop() if ls else 'A'
print('rows per section:', {l: sum(1 for x in rows if x['layer'] == l) for l, _ in LAYERS}, '(A includes the 2 no-card rows)')

# ---- row IDs (mechanics step 1): key = repo/path, or the domain for a website. The keys are frozen in data/row-keys.json;
# the build stops when the row list changes, so no ID is minted or reused silently. ----
def rid(x): return x['path'] if x['repo'] == SITES else f"{x['repo']}/{x['path']}"
KEYS = os.environ.get('LEDGER_KEYS') or f'{HERE}/data/row-keys.json'   # the env override is for tests only
ids = [rid(x) for x in rows]
assert len(set(ids)) == len(ids), 'duplicate row ID'
frozen = json.load(open(KEYS))['keys'] if os.path.exists(KEYS) else []
added, removed = sorted(set(ids) - set(frozen)), sorted(set(frozen) - set(ids))
if added or removed:
    for k in added: print('ROW ADDED  ', k)
    for k in removed: print('ROW REMOVED', k)
    if '--accept-keys' not in sys.argv:
        sys.exit(f'row list changed: {len(added)} added, {len(removed)} removed. Run with --accept-keys only when the owner accepts the change.')
    json.dump({'schema': 1, 'note': 'Frozen row IDs. Change only with build.py --accept-keys.', 'keys': sorted(ids)}, open(KEYS, 'w'), indent=1)
    print(f'row-keys.json rewritten: {len(ids)} keys')
else: print(f'row IDs: {len(ids)} keys, unchanged')
BASE = {'retired': 'retired', 'planned': 'not_yet_deployed', 'published': 'published_only', None: None}
INDEX = [{'id': rid(x), 'repo': None if x['repo'] == SITES else x['repo'], 'path': x['path'], 'kind': 'website' if x['repo'] == SITES else 'file',
          'layer': x['layer'], 'update_path': x['act'], 'gate': {'kind': x['g'][0], 'name': x['g'][1], 'waits_on': x['g'][2]},
          'can_start': x['td'], 'baseline': BASE[x['st']], 'atlas_finding_ids': x['fids'], 'report_ids': []} for x in rows]
json.dump({'schema': 1, 'need': len(need), 'today': today, 'rows': INDEX}, open(f'{HERE}/data/rows-index.json', 'w'), indent=1)
for x in rows: x.pop('fids')
body = []
for lid, lname in LAYERS:
    lr = [x for x in rows if x['layer'] == lid]
    for gi, repo in enumerate(dict.fromkeys(x['repo'] for x in lr)):
        rs = [x for x in lr if x['repo'] == repo]
        nn = 'websites' if repo == SITES else 'files'
        head = esc(repo) if repo == SITES else f'<a href="https://github.com/{esc(repo)}">{esc(repo)}</a>'
        if repo in ARCHIVED: head += ' <span class="arch">archived</span>'
        b = [f'<tbody class="grp c" data-lv="{lid}"{"" if lid == "A" else " hidden"}><tr class="rh"><th colspan="4" scope="rowgroup"><button type="button" class="gb" aria-expanded="false" aria-label="{nn.capitalize()} in {esc(repo)}" title="Collapse or expand">{CHEV}</button>{head}</th></tr>']
        b += [row_html(x, i >= LIM) for i, x in enumerate(rs)]
        if len(rs) > LIM:
            more = f'Show {len(rs) - LIM} more {nn}'
            b.append(f'<tr class="mr"><td colspan="4"><button type="button" class="more" aria-expanded="false" data-more="{more}" data-less="Show fewer {nn}">{more}</button></td></tr>')
        body.append(''.join(b) + '</tbody>')
# The rail: the six layers as the atlas index headings; A is current at load (no counts).
RAIL = ''.join(f'<button type="button" class="lvb" data-id="{lid}"{" aria-current=\"true\"" if lid == "A" else ""}>{esc(lname)}</button>' for lid, lname in LAYERS)
# The Steg logo: the atlas's inline logo, copied as it is.
_bm = re.search(r'<a class="brand" href="#">.*?</a>', html, re.S)
assert _bm, 'brand'
BRAND = _bm.group(0)
LIVE = ''.join(f'<span>{k}: unavailable</span>' for k in ('in progress', 'merged', 'deployed', 'last update'))

json.dump({'need': len(need), 'today': today, 'rows': rows}, open(f'{HERE}/rows.json', 'w'), indent=0)
tpl = open(f'{HERE}/template.html').read()
for t in ('__DATA__', '__TBODY__', '__RAIL__', '__BRAND__', '__CURRENT__'): assert tpl.count(t) == 1, t  # head line and live-counts line removed (owner, 2026-12-15)
out = (tpl.replace('__TBODY__', '\n'.join(body))
       .replace('__RAIL__', RAIL).replace('__BRAND__', BRAND).replace('__CURRENT__', esc(LAYERS[0][1])).replace('__DATA__', json.dumps({'rows': rows}, separators=(',', ':')).replace('</', '<\\/')))
open(f'{HERE}/index.html', 'w').write(out)
print('index.html written:', out.count('<tr role="row"'), 'rows,', len(body), 'groups,', out.count('class="tdm"'), 'dots,', out.count('fw st'), 'status chips')
