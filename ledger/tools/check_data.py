"""Checks the hand-edited mechanics files: chain-checks, deployed-marks, triggers, trigger-confirm (and pr-links via check_links).
Use: python3 tools/check_data.py [DATA_DIR]   (exit 1 on any problem)."""
import json, os, re, sys, datetime
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{HERE}/tools'); from scan import scan; from check_links import problems as link_problems
CHAIN_PATHS = {'redeploy', 'dao-swappable', 'operator-config'}
def date(s):
    try: datetime.date.fromisoformat(str(s)); return True
    except ValueError: return False
def problems(d, index):
    rows = {r['id']: r for r in index['rows']}; p = []
    p += [f'pr-links: {x}' for x in link_problems(d['pr-links'], set(rows))]
    for i, c in enumerate(d['chain-checks'].get('checks', [])):
        at = f'chain-checks[{i}]'; r = rows.get(c.get('row'))
        if not r: p.append(f'{at}: unknown row'); continue
        if r['update_path'] not in CHAIN_PATHS: p.append(f'{at}: update path {r["update_path"]} takes no chain check (decision 99)')
        if c.get('approved_on') is not None and not date(c['approved_on']): p.append(f'{at}: approved_on must be a date or null')
        if c.get('chain') != 'mainnet': p.append(f'{at}: chain must be mainnet')
        if not re.fullmatch(r'[A-Z][A-Z0-9_]{2,60}', str(c.get('target_secret'))): p.append(f'{at}: target_secret must be a secret NAME')
        if not re.fullmatch(r'0x[0-9a-f]{8}', str(c.get('selector'))): p.append(f'{at}: selector must be 4 bytes of hex')
        for a in c.get('args', []):
            if not (isinstance(a, dict) and re.fullmatch(r'bool|uint(8|16|32|64|128|256)', str(a.get('type')))): p.append(f'{at}: args are uint or bool only')
        e = c.get('expect', {})
        if not (e == {'nonzero': True} or (set(e) == {'equals'} and re.fullmatch(r'[0-9]+', str(e['equals'])))): p.append(f'{at}: expect is {{"nonzero": true}} or {{"equals": "<integer>"}}')
        if not (10 <= len(str(c.get('sentence', ''))) <= 240) or re.search(r'https?://|www\.', str(c.get('sentence'))): p.append(f'{at}: sentence: 10 to 240 characters, no link')
    for i, m in enumerate(d['deployed-marks'].get('marks', [])):
        at = f'deployed-marks[{i}]'; r = rows.get(m.get('row'))
        if not r: p.append(f'{at}: unknown row'); continue
        if r['update_path'] == 'user-wallet': p.append(f'{at}: a wallet-upgrade row never shows deployed')
        if not date(m.get('marked_on')): p.append(f'{at}: marked_on must be a date')
        if not (10 <= len(str(m.get('sentence', ''))) <= 240) or re.search(r'https?://|www\.', str(m.get('sentence'))): p.append(f'{at}: sentence: 10 to 240 characters, no link')
    parties = set()
    for i, t in enumerate(d['triggers'].get('triggers', [])):
        at = f'triggers[{i}]'; parties.add(t.get('party'))
        k = t.get('kind')
        if k == 'eip' and not (t.get('eip') is None or (isinstance(t['eip'], int) and t['eip'] > 0)): p.append(f'{at}: eip is a number or null')
        elif k == 'iana' and not all(re.fullmatch(r'[A-Za-z0-9-]+', str(x)) for x in t.get('mnemonics', [])): p.append(f'{at}: mnemonics are plain algorithm names')
        elif k == 'watch' and not (t.get('url') is None or re.fullmatch(r'https://[^\s"]+', str(t['url']))): p.append(f'{at}: url is https or null')
        elif k == 'watch' and 'urls' in t and not (isinstance(t['urls'], list) and t['urls'] and 'url' not in t and all(isinstance(u, dict) and re.fullmatch(r'https://[^\s"]+', str(u.get('url'))) and set(u) <= {'url', 'part'} and ('part' not in u or (isinstance(u['part'], dict) and set(u['part']) == {'start', 'end'} and all(isinstance(v, str) and v for v in u['part'].values()))) for u in t['urls'])): p.append(f'{at}: urls is a list of {{url, part?}} with https urls, and no url beside it')
        elif k == 'watch' and 'part' in t and not (isinstance(t['part'], dict) and set(t['part']) == {'start', 'end'} and all(isinstance(v, str) and v for v in t['part'].values())): p.append(f'{at}: part is {{start, end}}, two non-empty strings')
        elif k not in ('eip', 'iana', 'watch'): p.append(f'{at}: kind is eip, iana or watch')
    for i, c in enumerate(d['trigger-confirm'].get('confirmed', [])):
        at = f'trigger-confirm[{i}]'
        if c.get('party') not in parties: p.append(f'{at}: party is not in triggers.json')
        if not date(c.get('confirmed_on')): p.append(f'{at}: confirmed_on must be a date')
    for k, v in d.items():
        if v.get('schema') != 1: p.append(f'{k}: schema must be 1')
        hits = scan(json.dumps(v))
        if hits: p.append(f'{k}: forbidden values {hits}')
    return p
NAMES = ('pr-links', 'chain-checks', 'deployed-marks', 'triggers', 'trigger-confirm')
if __name__ == '__main__':
    dd = sys.argv[1] if len(sys.argv) > 1 else f'{HERE}/data'
    d = {n: json.load(open(f'{dd}/{n}.json')) for n in NAMES}
    p = problems(d, json.load(open(f'{HERE}/data/rows-index.json')))
    for x in p: print('PROBLEM', x)
    print(f'data files: {len(p)} problems'); sys.exit(1 if p else 0)
