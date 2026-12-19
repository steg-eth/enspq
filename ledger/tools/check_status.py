"""Step 3 check: a status file against status.schema.json and the ledger rules.
Use: python3 tools/check_status.py FILE   (exit 1 on any problem). Standard library only."""
import json, os, re, sys, datetime
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{HERE}/tools'); from scan import scan
ST = ['not_started', 'in_progress', 'merged', 'deployed', 'retired', 'not_yet_deployed', 'published_only']
BASELINE = {'retired', 'not_yet_deployed', 'published_only'}
PR = re.compile(r'^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/pull/[1-9][0-9]*$')
EVENT = re.compile(r'^https://(eips\.ethereum\.org/EIPS/eip-[0-9]+|www\.iana\.org/assignments/[A-Za-z0-9/_.-]+)$')
def when(s):
    try: return datetime.datetime.fromisoformat(str(s).replace('Z', '+00:00')).tzinfo is not None
    except ValueError: return False
def problems(doc, index):
    p = []; rows_ix = {r['id']: r for r in index['rows']}
    if not isinstance(doc, dict): return ['not an object']
    extra = set(doc) - {'schema', 'generated_at', 'sample', 'counts', 'rows'}
    if extra: p.append(f'unknown top-level fields {sorted(extra)}')
    if doc.get('schema') != 1: p.append('schema must be 1')
    if not when(doc.get('generated_at')): p.append('generated_at must be an ISO time with a zone')
    rows = doc.get('rows')
    if not isinstance(rows, dict): return p + ['rows must be an object']
    unknown = sorted(set(rows) - set(rows_ix)); missing = sorted(set(rows_ix) - set(rows))
    if unknown: p.append(f'{len(unknown)} row IDs not in the row list, first: {unknown[0]}')
    if missing: p.append(f'{len(missing)} rows missing, first: {missing[0]}')
    tally = dict.fromkeys(ST, 0)
    for rid, r in rows.items():
        at = f'row {rid}'
        if not isinstance(r, dict) or set(r) - {'status', 'evidence', 'trigger'} or 'status' not in r or not isinstance(r.get('evidence'), dict):
            p.append(f'{at}: needs status and evidence, nothing else but trigger'); continue
        s, ev = r['status'], r['evidence']; ix = rows_ix.get(rid, {})
        if s not in ST: p.append(f'{at}: unknown status'); continue
        tally[s] += 1
        if set(ev) - {'prs', 'deployed', 'audit'}: p.append(f'{at}: unknown evidence fields')
        prs = ev.get('prs', [])
        if not isinstance(prs, list): p.append(f'{at}: prs must be a list'); prs = []
        for x in prs:
            if not (isinstance(x, dict) and set(x) == {'url', 'state', 'counted_by'} and PR.match(str(x['url'])) and x['state'] in ('open', 'merged') and x['counted_by'] in ('opened', 'reviewed', 'approved', 'merged')):
                p.append(f'{at}: bad pull request entry')
            elif x['state'] == 'merged' and x['counted_by'] != 'merged': p.append(f'{at}: a merged pull request counts by "merged"')
        has_open = any(isinstance(x, dict) and x.get('state') == 'open' for x in prs)
        has_merged = any(isinstance(x, dict) and x.get('state') == 'merged' for x in prs)
        dep = ev.get('deployed')
        # A status shows only when its evidence exists (PRD 6).
        if s == 'not_started' and (prs or dep or ev.get('audit')): p.append(f'{at}: not_started carries evidence')
        if s == 'not_started' and ix.get('baseline'): p.append(f'{at}: baseline {ix["baseline"]} shown as not_started')
        if s == 'in_progress' and not has_open: p.append(f'{at}: in_progress needs an open counted pull request')
        if s == 'in_progress' and has_merged: p.append(f'{at}: has a merged pull request, so it is at least merged')
        if s in ('merged', 'deployed') and not has_merged: p.append(f'{at}: {s} needs a merged pull request')
        if s == 'merged' and dep: p.append(f'{at}: has deployed evidence but shows merged')
        if s == 'deployed':
            if not (isinstance(dep, dict) and set(dep) == {'by', 'sentence', 'checked_at'} and dep['by'] in ('chain_check', 'owner_mark') and 10 <= len(str(dep['sentence'])) <= 240 and when(dep['checked_at'])):
                p.append(f'{at}: deployed needs evidence: by, sentence, checked_at')
            if isinstance(dep, dict) and re.search(r'https?://|www\.', str(dep.get('sentence'))): p.append(f'{at}: the deployed sentence carries no link (decision 123b)')
            if ix.get('update_path') == 'user-wallet': p.append(f'{at}: a wallet-upgrade row never shows deployed (decision 99)')
            if isinstance(dep, dict) and dep.get('by') == 'chain_check' and ix.get('update_path') not in ('redeploy', 'dao-swappable', 'operator-config'):
                p.append(f'{at}: a chain check sets deployed only on contract redeploy, DAO swap and config rows (decision 99)')
        if s in BASELINE:
            if ix.get('baseline') != s: p.append(f'{at}: {s} is not this row\'s audit baseline')
            if ev.get('audit') is not True or prs or dep: p.append(f'{at}: a baseline status carries only audit evidence')
        elif ev.get('audit'): p.append(f'{at}: audit evidence on a live status')
        t = r.get('trigger')
        if t is not None:
            if not (isinstance(t, dict) and t.get('state') == 'fired' and t.get('source') in ('eip', 'iana', 'owner') and set(t) <= {'state', 'source', 'link'}):
                p.append(f'{at}: bad trigger')
            elif ix.get('gate', {}).get('kind') != 'o': p.append(f'{at}: trigger on a row whose Gate is not an outside party')
            elif t['source'] == 'owner' and t.get('link') is not None: p.append(f'{at}: an owner-confirmed trigger shows no link (PRD 9)')
            elif t['source'] in ('eip', 'iana') and not EVENT.match(str(t.get('link'))): p.append(f'{at}: trigger link must be an EIP or IANA page')
    counts = doc.get('counts')
    if not isinstance(counts, dict) or set(counts) != set(ST): p.append('counts must have exactly the seven statuses')
    elif counts != tally: p.append(f'counts differ from the row statuses: file {counts}, rows {tally}')
    hits = scan(json.dumps(doc))
    if hits: p.append(f'forbidden values: {hits}')
    return p
if __name__ == '__main__':
    index = json.load(open(f'{HERE}/data/rows-index.json'))
    doc = json.load(open(sys.argv[1]))
    p = problems(doc, index)
    for x in p: print('PROBLEM', x)
    print(f'{os.path.basename(sys.argv[1])}: {len(doc.get("rows", {}))} rows, {len(p)} problems'); sys.exit(1 if p else 0)
