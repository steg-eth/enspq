"""Writes ../site/status-sample.json: a test status file that uses every status at least once.
Its pull request links point at github.com/example/example, so no link names a real ENS pull request.
The sample is for tests only; leave it out of any publish."""
import json, os, collections
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ix = json.load(open(f'{HERE}/data/rows-index.json'))['rows']
T = '2026-12-15T12:00:00Z'
rows = {r['id']: ({'status': r['baseline'], 'evidence': {'audit': True}} if r['baseline'] else {'status': 'not_started', 'evidence': {}}) for r in ix}
free = [r for r in ix if not r['baseline']]
def pick(path, n=0): return [r for r in free if r['update_path'] == path][n]['id']
pr = lambda n, st, by: {'url': f'https://github.com/example/example/pull/{n}', 'state': st, 'counted_by': by}
rows[pick('operator-config')] = {'status': 'in_progress', 'evidence': {'prs': [pr(1, 'open', 'reviewed')]}}
rows[pick('app-release')] = {'status': 'in_progress', 'evidence': {'prs': [pr(2, 'open', 'opened')]}}
rows[pick('dao-swappable')] = {'status': 'merged', 'evidence': {'prs': [pr(3, 'merged', 'merged')]}}
rows[pick('user-wallet')] = {'status': 'merged', 'evidence': {'prs': [pr(4, 'merged', 'merged')]}}
rows[pick('redeploy')] = {'status': 'deployed', 'evidence': {'prs': [pr(5, 'merged', 'merged')], 'deployed': {'by': 'chain_check', 'sentence': 'Sample: the contract returns a verifier for the new algorithm.', 'checked_at': T}}}
rows[pick('app-release', 1)] = {'status': 'deployed', 'evidence': {'prs': [pr(6, 'merged', 'merged')], 'deployed': {'by': 'owner_mark', 'sentence': 'Sample: the owner marked the release as live.', 'checked_at': T}}}
o = [r for r in free if r['gate']['kind'] == 'o']
rows[o[0]['id']]['trigger'] = {'state': 'fired', 'source': 'owner', 'link': None}
counts = dict.fromkeys(['not_started', 'in_progress', 'merged', 'deployed', 'retired', 'not_yet_deployed', 'published_only'], 0)
for r in rows.values(): counts[r['status']] += 1
doc = {'schema': 1, 'generated_at': T, 'sample': True, 'counts': counts, 'rows': rows}
json.dump(doc, open(f'{HERE}/../site/status-sample.json', 'w'), indent=1)
print('site/status-sample.json:', counts)
