"""Owner-only functions with no finding (red team 2, decision 74). Reads the v3x files and
update-path-check/ownerfn/proposed.json; writes only v3y files (update-path, exposure, assigned, claims).
Left out by owner ruling: ENSToken.setMerkleRoot (it can never succeed on the deployed token)."""
import json, copy
P = json.load(open('../update-path-check/ownerfn/proposed.json'))['proposed']
LEFT_OUT = 'ENSToken.setMerkleRoot(bytes32)'
P = [p for p in P if p['symbol'] != LEFT_OUT]
assert len(P) == 3, len(P)
V = [json.loads(l) for l in open('data/update-path-v3x.jsonl')]
E = json.load(open('data/exposure-v3x.json'))
A = [json.loads(l) for l in open('data/assigned-v3x.jsonl')]
CL = json.load(open('data/claims-v3x.json'))
have = {r['id'] for r in V}
for p in P:
    assert p['id'] not in have and p['needs_new_crypto'] == 'yes' and p['exposure'] == 'inherited'
    V.append({'id': p['id'], 'needs_new_crypto': 'yes', 'sets': p['sets'], 'why': p['why'], 'source': 'redteam2'})
    E[p['id']] = 'inherited'
    sib = next(r for r in A if r['component'] == p['component'] and r['ctype'] == p['ctype'])
    row = {k: sib[k] for k in ('layer', 'layer_name', 'component', 'component_name')}
    row.update({'id': p['id'], 'tier': 'redteam2', 'rank': None, 'slug': 'other', 'repo': p['repo'], 'path': p['path'], 'symbol': p['symbol'],
                'alg': p['alg'], 'what': p['what'], 'kind': 'redteam2: other', 'ctype': p['ctype']})
    A.append(row)
    c = next(c for c in CL if c['claim'] == p['component'] + '-' + p['ctype'])
    c['ids'].append(p['id']); c['n'] = len(c['ids'])
with open('data/update-path-v3y.jsonl', 'w') as f:
    for r in V: f.write(json.dumps(r) + '\n')
json.dump(E, open('data/exposure-v3y.json', 'w'))
with open('data/assigned-v3y.jsonl', 'w') as f:
    for r in A: f.write(json.dumps(r) + '\n')
json.dump(CL, open('data/claims-v3y.json', 'w'))
print('v3y written; findings added:', len(P))
