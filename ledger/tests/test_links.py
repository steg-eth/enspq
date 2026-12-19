"""Step 2 test: the link validator accepts a good file and rejects each kind of bad entry."""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{HERE}/tools'); from check_links import problems
KEYS = set(json.load(open(f'{HERE}/data/row-keys.json'))['keys']); K = sorted(KEYS)[0]
good = {'row': K, 'pr': 'https://github.com/ensdomains/ens-contracts/pull/1', 'counts_by': 'merged', 'linked_on': '2026-12-15'}
cases = {
  'the real file': (json.load(open(f'{HERE}/data/pr-links.json')), 0),
  'one good link': ({'schema': 1, 'links': [good]}, 0),
  'unknown row': ({'schema': 1, 'links': [{**good, 'row': 'ensdomains/x/y.sol'}]}, 1),
  'not a PR URL (issue)': ({'schema': 1, 'links': [{**good, 'pr': 'https://github.com/ensdomains/ens-contracts/issues/1'}]}, 1),
  'not GitHub': ({'schema': 1, 'links': [{**good, 'pr': 'https://example.com/pull/1'}]}, 1),
  'bad counts_by': ({'schema': 1, 'links': [{**good, 'counts_by': 'liked'}]}, 1),
  'bad date': ({'schema': 1, 'links': [{**good, 'linked_on': 'today'}]}, 1),
  'duplicate': ({'schema': 1, 'links': [good, good]}, 1),
  'extra field with an address': ({'schema': 1, 'links': [{**good, 'note': '0x' + 'ab' * 20}]}, 2),
  'wrong schema': ({'schema': 2, 'links': []}, 1),
}
fails = 0
for name, (doc, want) in cases.items():
    got = len(problems(doc, KEYS)); ok = (got == 0) == (want == 0)
    print(('PASS ' if ok else 'FAIL ') + f'{name}: {got} problems'); fails += not ok
sys.exit(1 if fails else 0)
