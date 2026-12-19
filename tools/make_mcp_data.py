"""Write ledger/data/mcp-items.json, the data that the MCP server of the ledger Worker serves.
Use: python3 -I tools/make_mcp_data.py   (from ~/Desktop/enspq-site; reads only, writes one file).
Sources (read only): ledger/data/rows-index.json, data/findings.json, data/ledger.json,
the field why of ~/Desktop/ens-pq-audit/review-explainer/data/update-path-v3z4.jsonl (the reason of a finding),
and the Atlas cards in ~/Desktop/ens-pq-audit/review-explainer/data/cards-v3y.json (frozen).
The output holds links and line ranges only, no code text. All text is copied word for word."""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
AUDIT = os.path.expanduser('~/Desktop/ens-pq-audit/review-explainer/data')
SRC = {
    'ledger rows-index.json': os.path.join(SITE, 'ledger/data/rows-index.json'),
    'findings.json': os.path.join(SITE, 'data/findings.json'),
    'ledger.json': os.path.join(SITE, 'data/ledger.json'),
    'update-path-v3z4.jsonl': os.path.join(AUDIT, 'update-path-v3z4.jsonl'),
    'cards-v3y.json': os.path.join(AUDIT, 'cards-v3y.json'),
}
OUT = os.path.join(SITE, 'ledger/data/mcp-items.json')
ADDR = re.compile(r'0x[0-9a-fA-F]{40}(?![0-9a-fA-F])')


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def fail(msg):
    print('make_mcp_data: ' + msg)
    sys.exit(1)


def main():
    index = load(SRC['ledger rows-index.json'])
    findings = load(SRC['findings.json'])['findings']
    ledger = {r['id']: r for r in load(SRC['ledger.json'])['rows']}
    cards = load(SRC['cards-v3y.json'])
    why = {}
    with open(SRC['update-path-v3z4.jsonl'], encoding='utf-8') as f:
        for line in f:
            if line.strip():
                u = json.loads(line)
                why[u['id']] = u.get('why')
    fby = {x['id']: x for x in findings}
    if len(fby) != len(findings):
        fail('duplicate finding ids')

    rows, used, card_ids = [], set(), set()
    for ix in index['rows']:
        lg = ledger.get(ix['id'])
        if lg is None:
            fail('row %s is not in ledger.json' % ix['id'])
        # The two row lists must agree; the MCP serves the public ledger.json values.
        if lg['update_path'] != ix['update_path'] or lg['can_start_today'] != ix['can_start'] or lg['gate'] != ix['gate']['name']:
            fail('row %s differs between rows-index.json and ledger.json' % ix['id'])
        if (lg['status'] or None) != ix['baseline']:
            fail('row %s: baseline status differs' % ix['id'])
        fs = []
        for fid in ix['atlas_finding_ids']:
            x = fby.get(fid)
            if x is None:
                fail('finding %s of row %s is not in findings.json' % (fid, ix['id']))
            if fid in used:
                fail('finding %s is on two rows' % fid)
            used.add(fid)
            card_ids.add(x['card_id'])
            fs.append({
                'id': x['id'], 'symbol': x['symbol'] or None,
                'line_start': x['line_start'], 'line_end': x['line_end'], 'code_url': x['code_url'] or None,
                'scope': x['scope'], 'status': x['status'] or None, 'card_id': x['card_id'], 'can_start_today': x['can_start_today'],
                'paths': x['paths'], 'reason': why.get(fid) or None,
            })
        if len(fs) != lg['findings']:
            fail('row %s: %d findings, ledger.json says %d' % (ix['id'], len(fs), lg['findings']))
        rows.append({
            'id': ix['id'], 'kind': ix['kind'], 'repo': ix['repo'], 'path': ix['path'], 'layer': lg['layer'],
            'update_path': lg['update_path'],
            'gate': {'kind': lg['gate_kind'], 'name': lg['gate'], 'waits_on': lg['gate_waits_on']},
            'can_start_today': lg['can_start_today'], 'baseline_status': lg['status'] or None,
            'file_url': lg['file_url'], 'card_ids': lg['card_ids'], 'card_titles': lg['cards'], 'findings': fs,
        })
    if used != set(fby):
        fail('%d findings are on no row' % len(set(fby) - used))
    rows.sort(key=lambda r: r['id'])
    for c in card_ids:
        if c not in cards['cards']:
            fail('card %s is not in the Atlas' % c)
    out_cards = {}
    for c in sorted(card_ids):
        prefix = c.split('-')[0]
        out_cards[c] = dict(cards['cards'][c], group=cards['group'].get(prefix))

    n_f = sum(len(r['findings']) for r in rows)
    doc = {
        'schema': 1,
        'note': 'Data of the MCP server of the ledger Worker. Made by tools/make_mcp_data.py. Links and line ranges only, no code text. Text is copied word for word from the sources.',
        'sources': {k: sha(v) for k, v in SRC.items()},
        'counts': {
            'rows': len(rows), 'rows_can_start_today': sum(r['can_start_today'] for r in rows),
            'findings': n_f, 'findings_can_start_today': sum(fby[f['id']]['can_start_today'] for r in rows for f in r['findings']),
            'findings_with_reason': sum(1 for r in rows for f in r['findings'] if f['reason']),
            'cards': len(out_cards),
        },
        'rows': rows, 'cards': out_cards,
    }
    text = json.dumps(doc, ensure_ascii=False, separators=(',', ':'), sort_keys=False)
    if ADDR.search(text):
        fail('an address in the output')
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(text + '\n')
    print('make_mcp_data: wrote %s (%d bytes): %s' % (os.path.relpath(OUT, SITE), len(text.encode('utf-8')) + 1, json.dumps(doc['counts'])))


if __name__ == '__main__':
    main()
