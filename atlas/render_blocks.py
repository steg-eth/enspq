"""Render the code blocks of the atlas (coordinator, 2026-12-15; owner's decision 142).
Input : enspq-site/ledger/data/code-blocks.jsonl (the ledger agent's final file; read only).
Output: data/code-blocks-rendered.json  {src_sha256, pygments, blocks: {row: [{s,a,b,c,u,m,l}]}}
Run with a Python that has Pygments 2.21.0:  <venv>/bin/python3 render_blocks.py
The page text of each line is the `code` field as stored (masked values stay masked); only CRLF line ends become LF.
No block is changed, cut or reordered. Rows with status other than "ok" get no block."""
import json, hashlib, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pygments
import hl
SRC = '/Users/oakgroup/Desktop/enspq-site/ledger/data/code-blocks.jsonl'
raw = open(SRC, 'rb').read()
rows = {}
n = 0
for line in raw.decode('utf8').splitlines():
    x = json.loads(line)
    if x['status'] != 'ok':
        continue
    code = x['code'].replace('\r\n', '\n').replace('\r', '\n')
    lines = hl.lines(code, x['lang'], x['path'])
    assert len(lines) == code.count('\n') + 1 and len(lines) == x['lines'], (x['id'][-40:], len(lines), x['lines'])
    sym = str(x['symbol'])
    m = re.search(r'/blob/([0-9a-f]{7,40})/', x['url'] or '')
    sha = m.group(1) if m else ''
    rows.setdefault(x['row'], []).append({
        's': '' if sym.isdigit() else sym,
        'a': x['start'], 'b': x['end'],
        'c': sha[:7], 'u': x['url'] or '',
        'm': 1 if x.get('masked') else 0,
        'l': lines})
    n += 1
out = {'src_sha256': hashlib.sha256(raw).hexdigest(), 'pygments': pygments.__version__, 'blocks': rows}
open('data/code-blocks-rendered.json', 'w', encoding='utf8').write(json.dumps(out, ensure_ascii=True, separators=(',', ':')))
print('blocks', n, 'rows', len(rows), 'pygments', pygments.__version__, 'src', out['src_sha256'][:12])
