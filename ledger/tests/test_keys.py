"""Step 1 test: the build stops and names the keys when the row list changes. Writes only in a temp folder."""
import json, os, subprocess, sys, tempfile, hashlib
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = json.load(open(f'{HERE}/data/row-keys.json'))['keys']
def digest(): return {f: hashlib.sha256(open(f'{HERE}/{f}', 'rb').read()).hexdigest() for f in ('index.html', 'rows.json', 'data/rows-index.json')}
def run(keys):
    with tempfile.TemporaryDirectory() as t:
        p = f'{t}/k.json'; json.dump({'schema': 1, 'keys': keys}, open(p, 'w'))
        r = subprocess.run([sys.executable, f'{HERE}/build.py'], capture_output=True, text=True, env={**os.environ, 'LEDGER_KEYS': p})
        return r.returncode, r.stdout + r.stderr
fails = 0
def check(name, ok):
    global fails; print(('PASS ' if ok else 'FAIL ') + name); fails += not ok
before = digest()
code, out = run(KEYS)
check('unchanged keys: build passes', code == 0 and 'row IDs: 280 keys, unchanged' in out)
gone = KEYS[5]
code, out = run(KEYS[:5] + KEYS[6:])
check('a row the frozen list lacks: build fails and prints ROW ADDED', code != 0 and f'ROW ADDED   {gone}' in out)
code, out = run(KEYS + ['ensdomains/example/not-a-row.sol'])
check('a frozen key with no row: build fails and prints ROW REMOVED', code != 0 and 'ROW REMOVED ensdomains/example/not-a-row.sol' in out)
check('a failed build writes nothing', digest() == before)
idx = json.load(open(f'{HERE}/data/rows-index.json'))
check('row index ids equal the frozen keys', sorted(r['id'] for r in idx['rows']) == sorted(KEYS))
check('every row has atlas finding IDs; report IDs empty', all(r['atlas_finding_ids'] and r['report_ids'] == [] for r in idx['rows']))
check('finding IDs over rows equal the findings that need new cryptography', sum(len(r['atlas_finding_ids']) for r in idx['rows']) == idx['need'])
sys.exit(1 if fails else 0)
