"""Build the public data files: data/findings.csv, data/findings.json, data/ledger.csv, data/ledger.json, data/manifest.json.
Reads the audit data (read-only) and the built ledger. data/llms.txt, data/manifest.json. Writes only in data/.
Run: python3 tools/make_data_files.py            (stops with a message when a count does not match)
Rules: no code text, no address, no key, no priority, no deadline, no recommendation (PRD-ledger section 9)."""
import csv, hashlib, json, os, collections, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.expanduser('~/Desktop/ens-pq-audit')
RX = f'{AUD}/review-explainer'
OUT = f'{HERE}/data'
BUILT_ON = '2026-12-19'

def jl(p): return [json.loads(l) for l in open(p)]
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

V3 = jl(f'{RX}/data/update-path-v3z4.jsonl')
ASSIGNED = {r['id']: r for r in jl(f'{RX}/data/assigned-v3y.jsonl')}
CARDT = {k: v['title'] for k, v in json.load(open(f'{RX}/data/cards-v3y.json'))['cards'].items()}
EXPOSURE = json.load(open(f'{RX}/data/exposure-v3z.json'))
BLOCKS = {b['id']: b for b in jl(f'{HERE}/ledger/data/code-blocks.jsonl')}
ROWS = json.load(open(f'{HERE}/ledger/rows.json'))['rows']
INDEX = {r['id']: r for r in json.load(open(f'{HERE}/ledger/data/rows-index.json'))['rows']}
LINKFIX = {f['old_url']: f['new_url'] for f in json.load(open(f'{RX}/data/link-fixes-2026-12-17.json'))}
LINKFIX.update({f['old_url']: f['new_url'] for f in json.load(open(f'{HERE}/ledger/data/link-fixes-ledger-2026-12-19.json'))['fixes']})

# In use, planned, retired: the same derivation as ledger/build.py.
USE = {}
for o in jl(f'{AUD}/update-path-check/inuse/result.jsonl'): USE[o['id']] = o['use']
for o in jl(f'{AUD}/update-path-check/inuse/verify-unused/result.jsonl'):
    if o['verdict'] == 'published-only': USE[o['id']] = 'published'
    elif o['verdict'] == 'in-use': USE[o['id']] = 'in-use'
for o in jl(f'{AUD}/update-path-check/inuse/relabel46/result.jsonl'):
    if o['verdict'] in ('in-use', 'unknown'): USE[o['id']] = o['verdict']
for o in jl(f'{AUD}/update-path-check/inuse/unused6/result.jsonl'):
    if o['verdict'] != 'label-holds': USE[o['id']] = 'published'
STATUS = {'retired': 'retired', 'planned': 'not_yet_deployed', 'published': 'published_only'}

def card_key(a):
    ct = 'T6' if (a['component'] == 'C1' and a['ctype'] == 'T3') else a['ctype']
    return a['component'] + '-' + ct

def path_text(s):
    core = f"{s['ens_action']} > {s['waits_on']}"
    return f"{s['label']}: {core}" if s['label'] else core

need = sorted((r for r in V3 if r['needs_new_crypto'] == 'yes'), key=lambda r: r['id'])
findings = []
for r in need:
    a = ASSIGNED[r['id']]; head = r['id'].split(':')[0]; site = '@' not in head
    b = BLOCKS.get(r['id']); ok = bool(b and b['status'] == 'ok')
    first = r['sets'][0]
    findings.append({
        'id': r['id'], 'kind': 'website' if site else 'code',
        'repo': None if site else (a['repo'] if '/' in (a['repo'] or '') else 'ensdomains/' + head.split('@')[0]),
        'path': head if site else a['path'], 'commit': '' if site else head.split('@')[1],
        'symbol': a.get('symbol') or '', 'layer': a['layer_name'], 'component': a['component_name'],
        'card_id': card_key(a), 'card_title': CARDT.get(card_key(a), ''),
        'line_start': b['start'] if ok else None, 'line_end': b['end'] if ok else None, 'code_url': b['url'].replace('[', '%5B').replace(']', '%5D') if ok else '',
        'scope': EXPOSURE.get(r['id'], ''),
        'update_path_first': first['ens_action'], 'gate_first': first['waits_on'],
        'can_start_today': any(s.get('waits_on') == 'nobody' for s in r['sets']),
        'paths': [{'label': s['label'], 'update_path': s['ens_action'], 'waits_on': s['waits_on'], 'ens_role': s.get('ens_role')} for s in r['sets']],
        'status': STATUS.get(USE.get(r['id']), ''),
    })

# ---- ledger rows (as the Ledger page shows them) ----
by_row = collections.defaultdict(list)
for row in INDEX.values():
    for fid in row['atlas_finding_ids']: by_row[row['id']].append(fid)
FIND = {f['id']: f for f in findings}
LAYER = {a['layer']: a['layer_name'] for a in ASSIGNED.values()}
SITES = 'Public ENS websites'
ledger = []
for x in ROWS:
    site = x['repo'] == SITES
    rid = x['path'] if site else f"{x['repo']}/{x['path']}"
    ix = INDEX[rid]
    href = f"https://{x['path']}/" if site else f"https://github.com/{x['repo']}/blob/{x['sha']}/{x['path']}"
    href = LINKFIX.get(href, href)
    if href: href = href.replace('[', '%5B').replace(']', '%5D')  # GitHub answers 404 for square brackets that are not percent-encoded
    fs = [FIND[i] for i in ix['atlas_finding_ids']]
    allp = sorted({f"{p['update_path']} > {p['waits_on']}" for f in fs for p in f['paths']})
    ledger.append({
        'id': rid, 'kind': 'website' if site else 'file', 'repo': '' if site else x['repo'], 'path': x['path'],
        'layer': LAYER[x['layer']], 'update_path': x['act'], 'gate': x['g'][1], 'gate_kind': 'ens_role' if x['g'][0] == 'r' else 'outside_party', 'gate_waits_on': 'nobody' if x['g'][0] == 'r' else x['g'][2],
        'can_start_today': bool(x['td']), 'status': STATUS.get({'retired': 'retired', 'planned': 'planned', 'published': 'published'}.get(x['st'], ''), '') if x['st'] else '',
        'findings': x['n'], 'cards': [CARDT.get(c, '') for c in x['cards']], 'card_ids': x['cards'],
        'file_url': href or '', 'all_paths': allp,
    })
ledger.sort(key=lambda r: r['id'])

# ---- self-checks: the counts the report and the pages state ----
CL = collections.Counter(f['update_path_first'] for f in findings)
assert len(findings) == 483, len(findings)
assert sum(f['can_start_today'] for f in findings) == 234
assert dict(CL) == {'user-wallet': 211, 'operator-config': 160, 'redeploy': 45, 'dao-swappable': 23, 'outside-only': 22, 'app-release': 22}, dict(CL)
assert collections.Counter(f['scope'] for f in findings) == {'inherited': 305, 'local': 178}
assert all(r['gate_kind'] == 'ens_role' for r in ledger if r['can_start_today']), 'a can-start row has an outside gate'
assert all(r['gate_kind'] == 'outside_party' and r['gate_waits_on'] for r in ledger if not r['can_start_today']), 'a waiting row has no outside party'
assert len(ledger) == 280 and sum(r['can_start_today'] for r in ledger) == 156 and sum(r['findings'] for r in ledger) == 483
assert sorted(i for r in INDEX.values() for i in r['atlas_finding_ids']) == sorted(FIND), 'rows do not cover the findings once each'
assert all(f['code_url'] for f in findings if f['kind'] == 'code' and f['line_start']), 'url missing'

# ---- write ----
os.makedirs(OUT, exist_ok=True)
def w_csv(name, rows, cols, flat):
    with open(f'{OUT}/{name}', 'w', newline='', encoding='utf-8') as fh:
        wr = csv.writer(fh, lineterminator='\n'); wr.writerow(cols)
        for r in rows: wr.writerow([flat(r, c) for c in cols])
def cell(v):
    return 'true' if v is True else 'false' if v is False else '' if v is None else v
F_COLS = ['finding_id', 'kind', 'repo', 'path', 'commit', 'symbol', 'layer', 'component', 'card', 'line_start', 'line_end', 'code_url', 'scope', 'update_path_first', 'gate_first', 'can_start_today', 'paths', 'status']
def f_flat(r, c):
    if c == 'finding_id': return r['id']
    if c == 'card': return r['card_title']
    if c == 'paths': return ' | '.join(path_text(dict(label=p['label'], ens_action=p['update_path'], waits_on=p['waits_on'])) for p in r['paths'])
    return cell(r[c])
w_csv('findings.csv', findings, F_COLS, f_flat)
L_COLS = ['id', 'kind', 'repo', 'path', 'layer', 'update_path', 'gate', 'gate_kind', 'gate_waits_on', 'can_start_today', 'status', 'findings', 'cards', 'file_url', 'all_paths']
def l_flat(r, c):
    if c in ('cards', 'all_paths'): return ' | '.join(r[c])
    return cell(r[c])
w_csv('ledger.csv', ledger, L_COLS, l_flat)
def w_json(name, key, rows, note):
    json.dump({'schema': 1, 'built_on': BUILT_ON, 'note': note, 'count': len(rows), key: rows}, open(f'{OUT}/{name}', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(f'{OUT}/{name}', 'a').write('\n')
w_json('findings.json', 'findings', findings, 'One entry for each finding that needs new cryptography. update_path_first is the first update path of the finding (the class the report uses). can_start_today is true when any path waits on nobody. paths lists every path.')
w_json('ledger.json', 'rows', ledger, 'One entry for each file and each public ENS website, as the Ledger page shows it. update_path and gate are those of the path that can start today when the row can start (gate_kind ens_role, gate_waits_on nobody); otherwise gate_kind is outside_party and gate_waits_on names who acts first; all_paths lists every path of the findings of the file. status is the audit baseline; live progress is in status.json at the Worker.')

# ---- llms.txt: the same counts, taken from the data and checked against the report text ----
REPORT = open(f'{AUD}/report-v3.md', encoding='utf-8').read()
CT = collections.Counter(r['needs_new_crypto'] for r in V3)
assert (len(V3), CT['out-of-scope'], CT['yes'], CT['no'], CT['unassessed']) == (4150, 313, 483, 3352, 2), CT
assert all(t in REPORT for t in ('4,150', '313', '3,837', '31 ENS repositories at 42 commits and 12 ENS-run websites')), 'the report text and the counts differ'
n_wait = len(ledger) - sum(r['can_start_today'] for r in ledger)
import re
T2 = re.search(r'<div class="twx" id="table-2">.*?</table>', REPORT, re.S).group(0)
T2ROWS = {c[0]: c[1:] for c in ([re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)] for tr in re.findall(r'<tr>(.*?)</tr>', T2, re.S)) if len(c) == 3 and c[0] != 'Class'}
CLASS = {'user-wallet': 'W', 'operator-config': 'O', 'redeploy': 'R', 'dao-swappable': 'D', 'outside-only': 'U', 'app-release': 'A'}
assert set(CLASS.values()) == set(T2ROWS), T2ROWS
PATHS_TXT = '\n'.join(f"  - {k}: class {c} in the report, \"{T2ROWS[c][0]}\". {T2ROWS[c][1]}" for k, c in CLASS.items())
LLMS = f"""# ENS post-quantum audit

As of {BUILT_ON}. This is a record of what the audit found. It sets no priority and no deadline, and it makes no recommendation.

Scope: 31 ENS repositories at 42 commits and 12 ENS-run websites. 4,150 findings: 313 out of scope, 3,837 in scope. Of the 3,837 in scope, {CT['yes']} rely on cryptography that a cryptographically relevant quantum computer could break, {CT['no']:,} need no change and {CT['unassessed']} are unassessed.

## Files (in the same folder as this file)

- findings.csv, findings.json: the {len(findings)} findings that rely on breakable cryptography. One row for each finding.
- ledger.csv, ledger.json: {len(ledger)} rows, one for each file or website that holds at least one of those findings. {sum(r['can_start_today'] for r in ledger)} rows can start today. {n_wait} rows wait for a party outside ENS.
- manifest.json: the counts, the SHA-256 of each source and the SHA-256 of each file above.

## Fields

- update_path_first: the first update path of the finding. The report uses this as the class of the finding. The six values, with the name and meaning that the report gives each:
{PATHS_TXT}
- gate_first, gate_waits_on: the party that must act before ENS can act. The value nobody means ENS can start.
- can_start_today: true when at least one update path of the finding, or of a file, waits on nobody.
- paths: every update path of the finding, as label: update_path > waits_on.
- scope: local when ENS code checks a signature or holds the private key. inherited when ENS relies on another system for the check.
- status: empty, or retired, not_yet_deployed or published_only. This is the audit baseline.
- code_url: a link to the lines at the pinned commit. The files hold no code text.

## Live progress

Progress for each Ledger row is at https://pq-ledger.estmcmxci.co/status.json. It updates every 10 minutes. It has the same {len(ledger)} rows as ledger.csv.

## Licence

CC BY 4.0 for the report and the data files. Code excerpts that the report quotes keep the licence of their own repository.
"""
open(f'{OUT}/llms.txt', 'w', encoding='utf-8').write(LLMS)
man = {'schema': 1, 'name': 'ENS post-quantum audit, data files', 'built_on': BUILT_ON,
       'counts': {'findings': len(findings), 'findings_can_start_today': 234, 'ledger_rows': len(ledger), 'ledger_rows_can_start_today': 156},
       'sources': {k: sha(p) for k, p in {'report-v3.md': f'{AUD}/report-v3.md', 'atlas card-v3.html': f'{RX}/card-v3.html', 'update-path-v3z4.jsonl': f'{RX}/data/update-path-v3z4.jsonl', 'ledger rows-index.json': f'{HERE}/ledger/data/rows-index.json', 'ledger code-blocks.jsonl': f'{HERE}/ledger/data/code-blocks.jsonl'}.items()},
       'files': {n: sha(f'{OUT}/{n}') for n in ('findings.csv', 'findings.json', 'ledger.csv', 'ledger.json', 'llms.txt')},
       'license': 'CC BY 4.0', 'rules': 'No priority, no deadline and no recommendation. Live progress is at the Worker status.json.'}
json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=1); open(f'{OUT}/manifest.json', 'a').write('\n')
print(f'findings {len(findings)} (can start {sum(f["can_start_today"] for f in findings)}); ledger rows {len(ledger)} (can start {sum(r["can_start_today"] for r in ledger)}); files written in data/')
