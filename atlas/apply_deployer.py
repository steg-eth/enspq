"""Owner lookup of the 13 findings whose owner role was "the deployer" (decision 75, 2026-12-15).
Reads data/*-v3y and update-path-check/ownerfn/deployer13-result.jsonl; writes only v3z files.
Owner rulings: change the role on 4 findings (ENS DAO) and 2 (ENS multisig); the BatchRegistrar finding
(owner renounced on every deployed copy, so the check can never pass) becomes "no"."""
import json, copy
R = {r['id']: r for r in map(json.loads, open('../update-path-check/ownerfn/deployer13-result.jsonl'))}
V = [json.loads(l) for l in open('data/update-path-v3y.jsonl')]
E = json.load(open('data/exposure-v3y.json'))
ROLE = {'ens-dao-timelock': 'the ENS DAO', 'ens-multisig': 'an ENS multisig'}
done = 0
for v in V:
    r = R.get(v['id'])
    if not r: continue
    done += 1
    k = r['holder_kind']; v['holder_kind'] = k
    if k in ROLE:
        for s in v['sets']:
            if s.get('ens_role') == 'the deployer': s['ens_role'] = ROLE[k]
        v['source'] = 'deployer-lookup'
    elif k == 'renounced':
        v['needs_new_crypto'] = 'no'
        v['sets'] = [{'label': None, 'ens_action': 'none-needed', 'waits_on': None, 'ens_role': None, 'note': None}]
        v['why'] = 'The owner is renounced on every deployed copy, so the owner-only check can never pass.'
        v['source'] = 'deployer-lookup'
        E.pop(v['id'], None)
assert done == 13 == len(R)
with open('data/update-path-v3z.jsonl', 'w') as f:
    for v in V: f.write(json.dumps(v) + '\n')
json.dump(E, open('data/exposure-v3z.json', 'w'))
print('v3z written; yes:', sum(1 for v in V if v['needs_new_crypto'] == 'yes'))
