"""Steps 6-7 test: the validator of the hand-edited files accepts the real files and rejects each kind of bad entry."""
import copy, json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{HERE}/tools'); from check_data import problems, NAMES
IX = json.load(open(f'{HERE}/data/rows-index.json')); D = {n: json.load(open(f'{HERE}/data/{n}.json')) for n in NAMES}
row = lambda f: next(r['id'] for r in IX['rows'] if f(r))
RD, WAL, APP = row(lambda r: r['update_path'] == 'redeploy'), row(lambda r: r['update_path'] == 'user-wallet'), row(lambda r: r['update_path'] == 'app-release')
chk = {'row': RD, 'approved_on': None, 'chain': 'mainnet', 'target_secret': 'CHECK_X', 'selector': '0x12345678', 'args': [{'type': 'uint8', 'value': 18}], 'expect': {'nonzero': True}, 'sentence': 'The oracle returns a verifier for algorithm 18.'}
def m(name, f):
    d = copy.deepcopy(D); f(d[name]); return d
cases = {
 'the real files': (D, True),
 'a good chain check': (m('chain-checks', lambda x: x['checks'].append(chk)), True),
 'chain check on an app-release row': (m('chain-checks', lambda x: x['checks'].append({**chk, 'row': APP})), False),
 'chain check with an address as target': (m('chain-checks', lambda x: x['checks'].append({**chk, 'target_secret': '0x' + 'ab' * 20})), False),
 'chain check with an address argument': (m('chain-checks', lambda x: x['checks'].append({**chk, 'args': [{'type': 'address', 'value': 1}]})), False),
 'chain check sentence with a link': (m('chain-checks', lambda x: x['checks'].append({**chk, 'sentence': 'See https://etherscan.io for the proof.'})), False),
 'mark on a wallet-upgrade row': (m('deployed-marks', lambda x: x['marks'].append({'row': WAL, 'marked_on': '2026-12-15', 'sentence': 'The owner saw it live.'})), False),
 'a good mark': (m('deployed-marks', lambda x: x['marks'].append({'row': APP, 'marked_on': '2026-12-15', 'sentence': 'The owner saw it live.'})), True),
 'confirm an unknown party': (m('trigger-confirm', lambda x: x['confirmed'].append({'party': 'Nobody', 'confirmed_on': '2026-12-15'})), False),
 'watch part with start and end': (m('triggers', lambda x: [t.update(url='https://example.org/p', part={'start': '<main>', 'end': '</main>'}) for t in x['triggers'] if t['party'] == 'GitHub']), True),
 'watch part missing end': (m('triggers', lambda x: [t.update(part={'start': '<main>'}) for t in x['triggers'] if t['party'] == 'GitHub']), False),
 'watch part empty marker': (m('triggers', lambda x: [t.update(part={'start': '', 'end': '</main>'}) for t in x['triggers'] if t['party'] == 'GitHub']), False),
 'watch several urls': (m('triggers', lambda x: [t.update(url=None, urls=[{'url': 'https://example.org/a'}, {'url': 'https://example.org/b', 'part': {'start': '<a>', 'end': '</a>'}}]) or t.pop('url', None) for t in x['triggers'] if t['party'] == 'Scroll']), True),
 'watch urls with a non-https url': (m('triggers', lambda x: [t.update(urls=[{'url': 'http://example.org/a'}]) or t.pop('url', None) for t in x['triggers'] if t['party'] == 'Scroll']), False),
 'watch urls and url together': (m('triggers', lambda x: [t.update(url='https://example.org/a', urls=[{'url': 'https://example.org/b'}]) for t in x['triggers'] if t['party'] == 'Scroll']), False),
 'confirm a known party': (m('trigger-confirm', lambda x: x['confirmed'].append({'party': 'Linea', 'confirmed_on': '2026-12-15'})), True),
 'watch url not https': (m('triggers', lambda x: x['triggers'][-1].__setitem__('url', 'http://example.com')), False),
 'EIP as text': (m('triggers', lambda x: x['triggers'][0].__setitem__('eip', '7702')), False),
}
fails = 0
for name, (d, want) in cases.items():
    p = problems(d, IX); ok = (not p) == want
    print(('PASS ' if ok else 'FAIL ') + f'{name}: {len(p)} problems'); fails += not ok
sys.exit(1 if fails else 0)
