"""Write data/block-index.json from data/code-blocks.jsonl: the compact form the Worker bundles.
Only blocks in ensdomains repositories (a pull request there can change them). Per block: row, header (first
non-empty line, trimmed), lines, norm_sha256 (SHA-256 of the block with all whitespace runs collapsed to one space).
Use: python3 tools/make_block_index.py"""
import json, os, collections
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = [json.loads(l) for l in open(f'{HERE}/data/code-blocks.jsonl')]
idx = collections.defaultdict(lambda: collections.defaultdict(list)); skipped = collections.Counter()
for b in B:
    if b['status'] != 'ok': skipped[b['status']] += 1; continue
    if not (b.get('repo') or '').startswith('ensdomains/'): skipped['not an ensdomains repository (submodule or npm)'] += 1; continue
    header = next((l.strip() for l in b['code'].split('\n') if l.strip()), '')
    # anchor: the lines that carry the exposed operation, as offsets from the block start (0 = first line)
    anchor = [x - b['start'] for x in (b.get('anchor') or {}).get('lines', [])]
    e = {'row': b['row'], 'id': b['id'], 'header': header, 'lines': b['lines'], 'norm_sha256': b['norm_sha256'], 'anchor': anchor, 'anchor_hash': (b.get('anchor') or {}).get('line_sha256_16', []), 'tokens': (b.get('anchor') or {}).get('tokens', []), 'masked': bool(b.get('masked'))}
    if e not in idx[b['repo']][b['path']]: idx[b['repo']][b['path']].append(e)
out = {'schema': 1, 'note': 'Generated from data/code-blocks.jsonl by tools/make_block_index.py. Do not edit by hand.',
       'since': '2026-12-15T00:00:00Z', 'repos': {r: dict(p) for r, p in sorted(idx.items())}}
json.dump(out, open(f'{HERE}/data/block-index.json', 'w'), indent=0, sort_keys=False)
n = sum(len(v) for p in idx.values() for v in p.values())
print(f'block-index.json: {n} blocks in {sum(len(p) for p in idx.values())} files, {len(idx)} repositories; skipped: {dict(skipped)}')
