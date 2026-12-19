"""The fourth and last Atlas unfreeze of 2026-12-17 (owner's approval; brief redteam-final/unfreeze4/BRIEF.md).
Inputs (read only): redteam-final/unfreeze4/text-fixes-34.json and link-fixes-36.json.
Changes, each file backed up first into unfreeze-backup4-2026-12-17/:
  build_v3.py   stage 8: file links into git submodules of contracts-v2 point at the upstream repository at the revision
                contracts-v2 pins (data/link-fixes-2026-12-17.json). Only the href changes; link text and title stay.
                stage 9: 34 card-text fields replaced whole, by card key and field name only (data/text-fixes4-2026-12-17.json).
  enspq-site/ledger/build.py   row_html: the same link map, for the Ledger's file rows.
  Outputs rebuilt afterwards: card-v3.html; ledger index.html (rows.json, rows-index.json stay byte-identical).
  FREEZE.sha256 and FREEZE-code-blocks.sha256 are backed up here and rewritten only after the build passes.
Not changed, by owner ruling: B6-T1 failure_mode, quantum_exposure, attack_surface, boundaries.
Use: python3 apply_unfreeze4_2026-12-17.py"""
import json, os, shutil
R = os.path.dirname(os.path.abspath(__file__))
P = lambda p: os.path.join(R, p)
IN = '/Users/oakgroup/Desktop/ens-pq-audit/redteam-final/unfreeze4'
LB = '/Users/oakgroup/Desktop/enspq-site/ledger/build.py'
BK = P('unfreeze-backup4-2026-12-17')
assert not os.path.exists(BK), 'backup folder exists: this script runs once'
os.makedirs(BK)
for f in ('build_v3.py', 'card-v3.html', 'FREEZE.sha256', 'FREEZE-code-blocks.sha256'):
    shutil.copy2(P(f), os.path.join(BK, f))
shutil.copy2(LB, os.path.join(BK, 'ledger_build.py'))

TX = json.load(open(f'{IN}/text-fixes-34.json'))
assert len(TX) == 34 and all({'card_key', 'field', 'old_text_on_the_page', 'new_text'} <= set(f) for f in TX)
HELD = {('B6-T1', x) for x in ('failure_mode', 'quantum_exposure', 'attack_surface', 'boundaries')}
assert not HELD & {(f['card_key'], f['field']) for f in TX}, 'a held B6-T1 field is in the input'
LX = json.load(open(f'{IN}/link-fixes-36.json'))
assert len(LX) == 36
shutil.copy2(f'{IN}/text-fixes-34.json', P('data/text-fixes4-2026-12-17.json'))
shutil.copy2(f'{IN}/link-fixes-36.json', P('data/link-fixes-2026-12-17.json'))

src = open(P('build_v3.py')).read()
ANCH = "import code_blocks\ns = code_blocks.inject(s)\n"
assert src.count(ANCH) == 1 and src.count('# ---- Stage 7 (owner, 2026-12-17)') == 1 and 'Stage 8' not in src
STAGE = r'''# ---- Stage 8 (owner, 2026-12-17): the fourth unfreeze. File links into git submodules of contracts-v2 point at the upstream repository
# at the revision contracts-v2 pins (data/link-fixes-2026-12-17.json). Only the href changes; the link text and title stay.
_LF = {}
for _f in json.load(open('data/link-fixes-2026-12-17.json')):
    assert _LF.setdefault(_f['old_url'], _f['new_url']) == _f['new_url']
_o = "<a href=\"${x.latest==='live'?'https://'+x.path+'/':'https://github.com/'+r.repo+'/blob/'+x.latest+'/'+x.path}\""
assert s.count(_o) == 1
s = s.replace(_o, "<a href=\"${x.latest==='live'?'https://'+x.path+'/':(u=>LINKFIX[u]||u)('https://github.com/'+r.repo+'/blob/'+x.latest+'/'+x.path)}\"", 1)
assert s.count(', CODE=') == 1 and 'LINKFIX=' not in s
s = s.replace(', CODE=', ', LINKFIX=' + json.dumps(_LF, sort_keys=True).replace('</', '<\\/') + ', CODE=', 1)
# ---- Stage 9 (owner, 2026-12-17): the fourth unfreeze. 34 card-text fields replaced whole, by card key and field name only (data/text-fixes4-2026-12-17.json) ----
for _f in json.load(open('data/text-fixes4-2026-12-17.json')):
    _k, _fld = _f['card_key'], _f['field']
    if _fld == 'one_liner':
        _a, _b = _span(s, 'ABOUT', _k)
        assert s[_a:_b] == json.dumps(_f['old_text_on_the_page']), (_k, _fld)
        s = s[:_a] + json.dumps(_f['new_text']) + s[_b:]
    else:
        _a, _b = _span(s, 'TXT', _k)
        _o = '"%s": %s' % (_FMAP[_fld], json.dumps(_f['old_text_on_the_page']))
        assert s[_a:_b].count(_o) == 1, (_k, _fld)
        s = s[:_a] + s[_a:_b].replace(_o, '"%s": %s' % (_FMAP[_fld], json.dumps(_f['new_text'])), 1) + s[_b:]
'''
open(P('build_v3.py'), 'w').write(src.replace(ANCH, STAGE + ANCH, 1))

ls = open(LB).read()
old = '''    href = f"https://{x['path']}/" if site else f"https://github.com/{x['repo']}/blob/{x['sha']}/{x['path']}"\n'''
assert ls.count(old) == 1 and 'LINKFIX' not in ls
ls = ls.replace(old, old + "    href = LINKFIX.get(href, href)  # the Atlas link fixes (owner, 2026-12-17): files inside git submodules link to the upstream repository\n", 1)
a = "def row_html(x, hid):\n"
assert ls.count(a) == 1
ls = ls.replace(a, "LINKFIX = {f['old_url']: f['new_url'] for f in json.load(open(f'{RX}/data/link-fixes-2026-12-17.json'))}\n\n\n" + a, 1)
open(LB, 'w').write(ls)
print('applied: stage 8 (36 links), stage 9 (34 texts), Ledger LINKFIX. Backups:', BK)
