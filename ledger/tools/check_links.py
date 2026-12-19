"""Step 2 check: data/pr-links.json. Use: python3 tools/check_links.py [FILE]   (exit 1 on any problem)."""
import json, os, re, sys, datetime
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{HERE}/tools'); from scan import scan
PR = re.compile(r'^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/pull/[1-9][0-9]*$')
ACTIONS = {'opened', 'reviewed', 'approved', 'merged'}
def problems(doc, keys):
    p = []
    if doc.get('schema') != 1: p.append('schema must be 1')
    links = doc.get('links')
    if not isinstance(links, list): return p + ['links must be a list']
    seen = set()
    for i, l in enumerate(links):
        at = f'links[{i}]'
        if not isinstance(l, dict): p.append(f'{at}: not an object'); continue
        extra = set(l) - {'row', 'pr', 'counts_by', 'linked_on'}
        if extra: p.append(f'{at}: unknown fields {sorted(extra)}')
        if l.get('row') not in keys: p.append(f'{at}: row is not a frozen row ID')
        if not PR.match(str(l.get('pr', ''))): p.append(f'{at}: pr is not a GitHub pull request URL')
        if l.get('counts_by') not in ACTIONS: p.append(f'{at}: counts_by must be one of {sorted(ACTIONS)}')
        try: datetime.date.fromisoformat(str(l.get('linked_on')))
        except ValueError: p.append(f'{at}: linked_on must be a date YYYY-MM-DD')
        k = (l.get('row'), l.get('pr'))
        if k in seen: p.append(f'{at}: duplicate row and pr')
        seen.add(k)
    hits = scan(json.dumps(doc))
    if hits: p.append(f'forbidden values: {hits}')
    return p
if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else f'{HERE}/data/pr-links.json'
    keys = set(json.load(open(f'{HERE}/data/row-keys.json'))['keys'])
    p = problems(json.load(open(f)), keys)
    for x in p: print('PROBLEM', x)
    print(f'{os.path.basename(f)}: {len(json.load(open(f))["links"])} links, {len(p)} problems'); sys.exit(1 if p else 0)
