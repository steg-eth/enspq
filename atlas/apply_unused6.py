"""Decisions 110b and 113: the Codex re-check of the 6 findings that apply_unused.py removed (update-path-check/inuse/unused6/).
1 holds as unused (ScrollVerifier) and stays out. The other 5 return to the count (owner, 2026-12-15, question tool), each with the "Published only" chip.
Reads data/update-path-v3z3.jsonl and v3z2.jsonl; writes only data/update-path-v3z4.jsonl."""
import json
R = '/Users/oakgroup/Desktop/ens-pq-audit/update-path-check/inuse/unused6/result.jsonl'
BACK = {json.loads(l)['id'] for l in open(R) if json.loads(l)['verdict'] != 'label-holds'}
assert len(BACK) == 5, len(BACK)
V2 = {json.loads(l)['id']: json.loads(l) for l in open('data/update-path-v3z2.jsonl')}
n = 0
with open('data/update-path-v3z4.jsonl', 'w') as f:
    for l in open('data/update-path-v3z3.jsonl'):
        r = json.loads(l)
        if r['id'] in BACK:
            assert r['needs_new_crypto'] == 'out-of-scope' and V2[r['id']]['needs_new_crypto'] == 'yes', r['id']
            r = V2[r['id']]; n += 1
        f.write(json.dumps(r) + '\n')
assert n == 5
print('v3z4 written; findings returned to the count:', n)
