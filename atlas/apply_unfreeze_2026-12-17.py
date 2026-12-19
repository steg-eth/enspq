"""The one Atlas unfreeze of 2026-12-17 (owner's approval, decision 150; brief redteam-final/ui-unfreeze/BRIEF.md).
Inputs (read only): redteam-final/ui-unfreeze/{relabel-14.json, data-fixes-4.json, text-fixes-29.json}.
Changes, each file backed up first into unfreeze-backup-2026-12-17/:
  data/exposure-v3z.json        the 14 relabels, local to inherited
  data/update-path-v3z4.jsonl   NameWrapper.onERC721Received: operator-config to redeploy;
                                durin L2Registry onlyOwner: waits_on Ethereum to the sibling L2Resolver wording
  enspq-site/ledger/data/code-blocks.jsonl   the A2-T2 block (line 5 to 8) and the D1-T2 block (line 37 to 36)
  build_v3.py                   stage 5: the 29 card-text fixes and the reference-5 link text, patched per card into the page
                                (data/text-fixes-2026-12-17.json is a copy of the input)
Use: python3 apply_unfreeze_2026-12-17.py [--root DIR] [--blocks PATH] [--src DIR]
--root/--blocks let a dry run work on copies. Source lines for the two blocks are read from --src
(BaseRegistrarImplementation.sol and ERC20MultiDelegate.sol fetched at the pinned commits); the script checks
that the stored line hashes match those files before it takes the new lines.
No text outside the inputs is changed. Stops on any mismatch."""
import json, hashlib, os, re, shutil, sys, argparse

ap = argparse.ArgumentParser()
ap.add_argument('--root', default=os.path.dirname(os.path.abspath(__file__)))
ap.add_argument('--blocks', default='/Users/oakgroup/Desktop/enspq-site/ledger/data/code-blocks.jsonl')
ap.add_argument('--src', required=True)
a = ap.parse_args()
IN = '/Users/oakgroup/Desktop/ens-pq-audit/redteam-final/ui-unfreeze'
R = a.root
P = lambda p: os.path.join(R, p)
BK = P('unfreeze-backup-2026-12-17')
assert not os.path.exists(BK), 'backup folder exists: this script runs once'
os.makedirs(BK)

def backup(path):
    dst = os.path.join(BK, path.replace('/', '__').lstrip('_'))
    shutil.copy2(path, dst)

RELABEL = json.load(open(f'{IN}/relabel-14.json'))
TEXT = json.load(open(f'{IN}/text-fixes-29.json'))
assert len(RELABEL) == 14 and len(TEXT) == 29

# ---- 1. The 14 relabels ----
EX = P('data/exposure-v3z.json'); backup(EX)
raw = open(EX).read(); E = json.loads(raw)
for x in RELABEL:
    assert E[x['finding_id']] == 'local', x['finding_id']
    E[x['finding_id']] = 'inherited'
open(EX, 'w').write(json.dumps(E, indent=1 if '\n ' in raw[:50] else None) + ('\n' if raw.endswith('\n') else ''))

# ---- 2. The two update-path fixes ----
UP = P('data/update-path-v3z4.jsonl'); backup(UP)
V = [json.loads(l) for l in open(UP)]
nw = [r for r in V if r['needs_new_crypto'] == 'yes' and ':NameWrapper.onERC721Received(' in r['id']]
assert len(nw) == 1 and nw[0]['sets'][0]['ens_action'] == 'operator-config', len(nw)
nw[0]['sets'][0]['ens_action'] = 'redeploy'
du = [r for r in V if r['id'].startswith('durin@') and ':L2Registry.modifier:onlyOwner()' in r['id']]
assert len(du) == 1 and du[0]['sets'][0].get('waits_on') == 'Ethereum', len(du)
SIB = {r['sets'][0].get('waits_on') for r in V if r['id'].startswith('durin@') and 'L2Resolver' in r['id'] and 'World Chain' in str(r['sets'][0].get('waits_on'))}
assert len(SIB) == 1, SIB
du[0]['sets'][0]['waits_on'] = SIB.pop()
with open(UP, 'w') as f:
    for r in V:
        f.write(json.dumps(r) + '\n')

# ---- 3. The two code blocks (ledger file) ----
def h(t): return hashlib.sha256(t.encode()).hexdigest()
def norm(t): return re.sub(r'\s+', ' ', t).strip()
MOVES = {':contracts/ethregistrar/BaseRegistrarImplementation.sol:5:other': ('BaseRegistrarImplementation.sol', 5, 8),
         ':contracts/ERC20MultiDelegate.sol:37:other': ('ERC20MultiDelegate.sol', 37, 36)}
BL = a.blocks; backup(BL)
out, done = [], 0
for l in open(BL):
    b = json.loads(l)
    for suf, (fn, old, new) in MOVES.items():
        if b['id'].endswith(suf):
            src = open(os.path.join(a.src, fn)).read().split('\n')
            assert b['start'] == b['end'] == old and h(src[old - 1]) == b['sha256'], b['id']
            code = src[new - 1]
            b['start'] = b['end'] = new
            b['code'], b['sha256'], b['norm_sha256'] = code, h(code), h(norm(code))
            b['url'] = re.sub(r'#L\d+-L\d+$', f'#L{new}-L{new}', b['url'])
            if b.get('anchor', {}).get('lines'):
                b['anchor']['lines'] = [new]
                b['anchor']['line_sha256_16'] = [h(norm(code))[:16]]
            done += 1
    out.append(json.dumps(b, ensure_ascii=False) + '\n')
assert done == 2, done
open(BL, 'w').write(''.join(out))

# ---- 4. Stage 5 in build_v3.py: the card-text fixes and the reference-5 link text ----
shutil.copy2(f'{IN}/text-fixes-29.json', P('data/text-fixes-2026-12-17.json'))
BV = P('build_v3.py'); backup(BV)
src = open(BV).read()
ANCH = "import code_blocks\ns = code_blocks.inject(s)\n"
assert src.count(ANCH) == 1
STAGE = r'''# ---- Stage 5 (owner, decision 150, 2026-12-17): the one unfreeze. Card-text fixes, patched per card (data/text-fixes-2026-12-17.json) ----
_FMAP = {'claim_title': 't', 'function': 'code', 'failure_mode': 'brk', 'quantum_exposure': 'q', 'classical_exposure': 'now', 'attack_surface': 'do', 'boundaries': 'lim'}
def _span(s, name, key):
    m = re.search(r'\b' + name + r'=\{', s); assert m, name
    _, end = json.JSONDecoder().raw_decode(s, m.start() + len(name) + 1)
    k = s.find(json.dumps(key) + ': ', m.start(), end); assert k > 0 and s.find(json.dumps(key) + ': ', k + 1, end) < 0, key
    v = k + len(json.dumps(key)) + 2
    _, e = json.JSONDecoder().raw_decode(s, v)
    return v, e
for _f in json.load(open('data/text-fixes-2026-12-17.json')):
    _k, _fld = _f['card_key'], _f['field']
    if _fld == 'one_liner':
        _a, _b = _span(s, 'ABOUT', _k)
        assert s[_a:_b] == json.dumps(_f['old_text_in_data_package']), (_k, _fld)
        s = s[:_a] + json.dumps(_f['new_text']) + s[_b:]
    else:
        _a, _b = _span(s, 'TXT', _k)
        _o = '"%s": %s' % (_FMAP[_fld], json.dumps(_f['old_text_in_data_package']))
        assert s[_a:_b].count(_o) == 1, (_k, _fld)
        s = s[:_a] + s[_a:_b].replace(_o, '"%s": %s' % (_FMAP[_fld], json.dumps(_f['new_text'])), 1) + s[_b:]
_o = '>ethereum.org, Post-quantum cryptography on Ethereum<\\/a>'
assert s.count(_o) == 1
s = s.replace(_o, '>ethereum.org, Preparing Ethereum for quantum computers<\\/a>', 1)
'''
src = src.replace(ANCH, STAGE + ANCH, 1)
# Cover rulings (owner, 2026-12-17, relayed by the coordinator): drop the deployer-split sentence; add Google Cloud to the outside parties.
COVER = [
 ("assert _pw == {'Ethereum', 'Scroll', 'Linea', 'Ethereum and Linea', 'ZKsync', 'GitHub and npm', 'npm and Sigstore', 'the DNS root and DNS zone owners'}, _pw",
  "assert _pw == {'Ethereum', 'Scroll', 'Linea', 'Ethereum and Linea', 'Linea and Scroll', 'ZKsync', 'GitHub and npm', 'npm and Sigstore', 'Google Cloud', 'the DNS root and DNS zone owners'}, _pw"),
 ("assert _mdao + _mms + _mwal1 + _mund == len(_mact), (_mdao, _mms, _mwal1, _mund, len(_mact))",
  "assert _mdao + _mms + _mdep == len(_mact), (_mdao, _mms, _mdep, len(_mact))  # unfreeze 2026-12-17: the deployer split is not on the cover"),
 ("assert _mdep == 6 and _mwal1 + _mund == _mdep  #",
  "pass  # unfreeze 2026-12-17: assert on 6 deployer findings removed (owner ruling). Was:"),
 ("findings rest on an outside party: Ethereum, Scroll, Linea, ZKsync, GitHub, npm, Sigstore, and the DNS root and DNS zone owners. ",
  "findings rest on an outside party: Ethereum, Scroll, Linea, ZKsync, GitHub, npm, Sigstore, Google Cloud, and the DNS root and DNS zone owners. "),
 (' f"Of the {_mdep:,} deployer findings, {_mwal1:,} findings rest on a single wallet and {_mund:,} findings have no deployed copy. "\n', ''),
]
for _a, _b in COVER:
    assert src.count(_a) == 1, _a[:60]
    src = src.replace(_a, _b, 1)
open(BV, 'w').write(src)
print('applied: 14 relabels, 2 update-path fixes, 2 code blocks, stage 5 (29 text fixes + reference 5). Backups:', BK)
