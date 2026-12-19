"""Decision 76(a) (owner, 2026-12-15): AbstractVerifier.setGatewayURLs gets two value sets, split by owner.
Reads data/update-path-v3z.jsonl; writes only data/update-path-v3z2.jsonl (exposure, assigned and claims do not change)."""
import json
V = [json.loads(l) for l in open('data/update-path-v3z.jsonl')]
n = 0
for v in V:
    if v['id'].startswith('unruggable-gateways@') and 'AbstractVerifier.setGatewayURLs' in v['id'] and v['needs_new_crypto'] == 'yes':
        assert len(v['sets']) == 1 and v['sets'][0]['waits_on'] == 'nobody' and v['sets'][0]['ens_role'] == 'the deployer'
        v['sets'][0]['label'] = 'OP, Base and Arbitrum One'
        v['sets'].append({'label': 'Scroll and Linea', 'ens_action': 'outside-only', 'waits_on': 'the owners of the Scroll and Linea verifiers', 'ens_role': None, 'note': None})
        v['source'] = 'deployer-lookup'
        n += 1
assert n == 1, n
with open('data/update-path-v3z2.jsonl', 'w') as f:
    for v in V: f.write(json.dumps(v) + '\n')
print('v3z2 written; records changed:', n)
