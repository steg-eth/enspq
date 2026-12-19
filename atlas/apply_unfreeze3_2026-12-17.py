"""The third Atlas unfreeze of 2026-12-17: 20 card-text fixes on 6 cards only (owner's approval; brief redteam-final/unfreeze3/BRIEF.md).
Input (read only): redteam-final/unfreeze3/text-fixes-20.json (card_key, field, old_text_on_the_page, new_text).
Changes, each file backed up first into unfreeze-backup3-2026-12-17/:
  build_v3.py   stage 7: the 20 fields, replaced whole, per card, in the page (data/text-fixes3-2026-12-17.json is a copy of the input)
                and the outputs it rebuilds: card-v3.html. FREEZE.sha256 and FREEZE-code-blocks.sha256 are backed up here and
                rewritten by hand only after the build passes.
No data file changes. No other text changes. Stops on any mismatch (the build asserts each old text before it replaces it).
Use: python3 apply_unfreeze3_2026-12-17.py"""
import json, os, shutil
R = os.path.dirname(os.path.abspath(__file__))
P = lambda p: os.path.join(R, p)
IN = '/Users/oakgroup/Desktop/ens-pq-audit/redteam-final/unfreeze3/text-fixes-20.json'
BK = P('unfreeze-backup3-2026-12-17')
assert not os.path.exists(BK), 'backup folder exists: this script runs once'
os.makedirs(BK)
for f in ('build_v3.py', 'card-v3.html', 'FREEZE.sha256', 'FREEZE-code-blocks.sha256'):
    shutil.copy2(P(f), os.path.join(BK, f))
FX = json.load(open(IN))
assert len(FX) == 20 and all(set(f) == {'card_key', 'field', 'old_text_on_the_page', 'new_text'} for f in FX)
shutil.copy2(IN, P('data/text-fixes3-2026-12-17.json'))
src = open(P('build_v3.py')).read()
ANCH = "import code_blocks\ns = code_blocks.inject(s)\n"
assert src.count(ANCH) == 1 and src.count('# ---- Stage 5 (owner, decision 150') == 1 and src.count('# ---- Stage 6 (owner, 2026-12-17)') == 1 and 'Stage 7' not in src
STAGE = r'''# ---- Stage 7 (owner, 2026-12-17): the third unfreeze. 20 card-text fields replaced whole, by card key and field name only (data/text-fixes3-2026-12-17.json) ----
for _f in json.load(open('data/text-fixes3-2026-12-17.json')):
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
src = src.replace(ANCH, STAGE + ANCH, 1)
open(P('build_v3.py'), 'w').write(src)
print('applied: stage 7 (20 text fixes). Backups:', BK)
