"""Decision 87(a)/93: the refutation check (update-path-check/inuse/verify-unused/) confirmed 6 of the 10 'unused' findings as unused.
Reads data/update-path-v3z2.jsonl; writes only data/update-path-v3z3.jsonl. The 6 findings become out-of-scope (the same value the earlier scope reviews used).
The other 4 (2 in use, 2 published only) are not changed."""
import json
G = '/Users/oakgroup/Desktop/ens-pq-audit/update-path-check/inuse/verify-unused/result.jsonl'
OUT = {json.loads(l)['id'] for l in open(G) if json.loads(l)['verdict'] == 'confirmed-unused'}
assert len(OUT) == 6, len(OUT)
n = 0
with open('data/update-path-v3z3.jsonl', 'w') as f:
    for l in open('data/update-path-v3z2.jsonl'):
        r = json.loads(l)
        if r['id'] in OUT:
            assert r['needs_new_crypto'] == 'yes', r['id']
            r['needs_new_crypto'] = 'out-of-scope'; n += 1
        f.write(json.dumps(r) + '\n')
assert n == 6
print('v3z3 written; findings set out-of-scope:', n)
