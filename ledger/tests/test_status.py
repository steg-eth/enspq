"""Step 3 test: the checker passes the sample and fails each broken copy of it."""
import copy, json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{HERE}/tools'); from check_status import problems
IX = json.load(open(f'{HERE}/data/rows-index.json')); BY = {r['id']: r for r in IX['rows']}
S = json.load(open(f'{HERE}/../site/status-sample.json'))
def first(pred): return next(k for k, v in S['rows'].items() if pred(k, v))
def m(f):
    d = copy.deepcopy(S); f(d); return d
ns = first(lambda k, v: v['status'] == 'not_started' and BY[k]['update_path'] != 'user-wallet')
wal = first(lambda k, v: v['status'] == 'not_started' and BY[k]['update_path'] == 'user-wallet')
ip = first(lambda k, v: v['status'] == 'in_progress'); dp = first(lambda k, v: v['status'] == 'deployed')
bl = first(lambda k, v: v['status'] == 'retired')
dep = {'prs': [{'url': 'https://github.com/example/example/pull/9', 'state': 'merged', 'counted_by': 'merged'}], 'deployed': {'by': 'owner_mark', 'sentence': 'The owner marked it live.', 'checked_at': '2026-12-15T12:00:00Z'}}
def setrow(d, k, r, frm):
    d['rows'][k] = r; d['counts'][frm] -= 1; d['counts'][r['status']] += 1
cases = {
 'sample passes': (S, True),
 'a count off by one': (m(lambda d: d['counts'].__setitem__('merged', d['counts']['merged'] + 1)), False),
 'a row ID not in the row list': (m(lambda d: d['rows'].__setitem__('ensdomains/x/y.sol', {'status': 'not_started', 'evidence': {}})), False),
 'a row missing': (m(lambda d: d['rows'].pop(ns)), False),
 'in_progress with no pull request': (m(lambda d: d['rows'][ip].__setitem__('evidence', {})), False),
 'deployed with no deployed evidence': (m(lambda d: d['rows'][dp]['evidence'].pop('deployed')), False),
 'deployed sentence with a link': (m(lambda d: d['rows'][dp]['evidence']['deployed'].__setitem__('sentence', 'See https://etherscan.io/tx/1 for it.')), False),
 'deployed on a wallet-upgrade row': (m(lambda d: setrow(d, wal, {'status': 'deployed', 'evidence': dep}, 'not_started')), False),
 'deployed by owner mark on a config row': (m(lambda d: setrow(d, ns, {'status': 'deployed', 'evidence': dep}, 'not_started')), BY[ns]['update_path'] != 'user-wallet'),
 'retired on a row whose baseline is not retired': (m(lambda d: setrow(d, ns, {'status': 'retired', 'evidence': {'audit': True}}, 'not_started')), False),
 'a baseline row shown as not_started': (m(lambda d: setrow(d, bl, {'status': 'not_started', 'evidence': {}}, 'retired')), False),
 'an address in a field': (m(lambda d: d['rows'][dp]['evidence']['deployed'].__setitem__('sentence', 'Live at 0x' + 'ab' * 20 + ' now.')), False),
 'a trigger link that is not EIP or IANA': (m(lambda d: d['rows'][first(lambda k, v: 'trigger' in v)].__setitem__('trigger', {'state': 'fired', 'source': 'eip', 'link': 'https://example.com/news'})), False),
 'an EIP trigger link': (m(lambda d: d['rows'][first(lambda k, v: 'trigger' in v)].__setitem__('trigger', {'state': 'fired', 'source': 'eip', 'link': 'https://eips.ethereum.org/EIPS/eip-1'})), True),
 'a trigger on an ENS-role row': (m(lambda d: d['rows'][first(lambda k, v: v['status'] == 'not_started' and BY[k]['gate']['kind'] == 'r')].__setitem__('trigger', {'state': 'fired', 'source': 'owner', 'link': None})), False),
 'generated_at with no zone': (m(lambda d: d.__setitem__('generated_at', '2026-12-15T12:00:00')), False),
 'wrong schema version': (m(lambda d: d.__setitem__('schema', 2)), False),
}
fails = 0
for name, (doc, ok_want) in cases.items():
    p = problems(doc, IX); ok = (not p) == ok_want
    print(('PASS ' if ok else 'FAIL ') + f'{name}: {len(p)} problems' + ('' if ok else f' {p[:2]}')); fails += not ok
sys.exit(1 if fails else 0)
