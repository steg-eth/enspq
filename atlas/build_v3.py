"""Build card-v3.html: the atlas on the judged v3 values (data/update-path-v3j.jsonl).

Reads build_card.py and build_card2.py as text and runs patched copies. Writes only
data/card-base-v3.html and card-v3.html. card.html and card2.html are not changed.
"""
import json, re

import os
V3F = 'data/update-path-v3z4.jsonl'
V3 = [json.loads(l) for l in open(V3F)]
from classification import validate
validate(V3)
EXPO = json.load(open('data/exposure-v3z.json'))
ROLE = {'the ENS DAO': 'ENS DAO', 'an ENS multisig': 'ENS multisig', 'an ENS-run service operator': 'service operator',
        'the deployer': 'Maintainers', 'the app maintainers': 'Maintainers'}
ONE = {'browsers and certificate authorities': 'Browsers and CAs', 'the DNS root': 'DNS root'}


def gate(s):
    w = s.get('waits_on')
    if w and w != 'nobody':
        if w in ONE: return ('o', ONE[w], w)
        if ',' in w or ' and ' in w: return ('o', 'Multi', w)
        return ('o', w[0].upper() + w[1:], w)
    r = s.get('ens_role')
    return ('r', ROLE.get(r, r or 'Maintainers'), None)


# id -> (action, today, gate)
V3VAL = {}
for r in V3:
    n = r['needs_new_crypto']
    if n in ('out-of-scope', 'unassessed'): V3VAL[r['id']] = None; continue
    if n != 'yes' or not r['sets']: V3VAL[r['id']] = ('none-needed', False, ('n', 'no gate', None)); continue
    s = r['sets'][0]
    V3VAL[r['id']] = (s['ens_action'], any(t.get('waits_on') == 'nobody' for t in r['sets']), gate(s))

# ---- row status for the Code tables (decision 87, 2026-12-15): label a row only when ALL its "yes" findings are retired, or all are planned ----
_use = {}
for _l in open('/Users/oakgroup/Desktop/ens-pq-audit/update-path-check/inuse/result.jsonl'):
    _o = json.loads(_l); _use[_o['id']] = _o['use']
for _l in open('/Users/oakgroup/Desktop/ens-pq-audit/update-path-check/inuse/verify-unused/result.jsonl'):
    _o = json.loads(_l)
    if _o['verdict'] == 'published-only': _use[_o['id']] = 'published'
    elif _o['verdict'] == 'in-use': _use[_o['id']] = 'in-use'
# Codex re-check of the 46 retired / not-yet-deployed labels (decision 108, 2026-12-15): a finding whose label did not hold is unlabeled. 'unknown' is unlabeled too (owner, decision 110).
for _l in open('/Users/oakgroup/Desktop/ens-pq-audit/update-path-check/inuse/relabel46/result.jsonl'):
    _o = json.loads(_l)
    if _o['verdict'] in ('in-use', 'unknown'): _use[_o['id']] = _o['verdict']
# Codex re-check of the 6 removed 'unused' findings (decisions 110b and 113): 1 holds (stays out); the other 5 return to the count with the Published only chip (owner, question tool).
for _l in open('/Users/oakgroup/Desktop/ens-pq-audit/update-path-check/inuse/unused6/result.jsonl'):
    _o = json.loads(_l)
    if _o['verdict'] != 'label-holds': _use[_o['id']] = 'published'
_rowfind = {}
for _l in open('data/assigned-v3y.jsonl'):
    _r = json.loads(_l)
    if '@' not in _r['id'] or not V3VAL.get(_r['id']) or V3VAL[_r['id']][0] == 'none-needed': continue
    _ct = 'T6' if (_r['component'] == 'C1' and _r['ctype'] == 'T3') else _r['ctype']
    _full = _r['repo'] if '/' in (_r['repo'] or '') else 'ensdomains/' + _r['id'].split(':')[0].split('@')[0]
    _rowfind.setdefault((_r['component'] + '-' + _ct, _full, _r['path']), []).append(_r['id'])
_ST = {}
for _k, _ids in _rowfind.items():
    _u = {_use.get(_i) for _i in _ids}
    if _u == {'retired'}: _ST[_k] = 'retired'
    elif _u == {'planned'}: _ST[_k] = 'planned'
    elif _u == {'published'}: _ST[_k] = 'published'
_cov = {'retired': 0, 'planned': 0, 'published': 0}
for _k, _st in _ST.items(): _cov[_st] += len(_rowfind[_k])
print('row labels:', {v: sum(1 for x in _ST.values() if x == v) for v in ('retired', 'planned', 'published')}, '| findings covered:', _cov, '| findings in the result:', {u: sum(1 for x in _use.values() if x == u) for u in ('retired', 'planned', 'published')})

# ---- stage 1: build_card.py, patched ----
src = open('build_card.py').read()
src = src.replace("open('data/cards.json')", "open('data/cards-v3y.json')")
assert "data/cards-v3y.json" in src
# Text fixes on load (owner, 2026-12-15; data/cards-v3y.json stays unchanged): 'public key..' gets one period (A7-T6);
# '(N uses here)' reads '(1 use here)' when N is 1 (E2-T8, F1-T8). The note keys are built from the loaded text, so they follow.
_cd = "json.loads(open('data/cards-v3y.json').read().replace('6 December 2026', 'December 6, 2026'))"
assert src.count(_cd) == 1 and src.count("import json, collections\n") == 1
src = src.replace("import json, collections\n", "import json, collections, re\n")
src = src.replace(_cd, "json.loads(re.sub(r'\\((\\d+) uses? here\\)', lambda m: '(%s %s here)' % (m.group(1), 'use' if m.group(1) == '1' else 'uses'), open('data/cards-v3y.json').read().replace('6 December 2026', 'December 6, 2026').replace('public key..', 'public key.')))")
assert "uses? here" in src
# Cards C2-T1 and C2-T2 return to the page (owner, 2026-12-15, decision 138). A check against the code at the audited commit found
# 7 text problems; the owner approved the replacements (decision 139). data/cards-v3y.json and titles.py stay unchanged.
_C2FIX = [
    ("Some checkers skip proofs and accept L2 state signed by one configured secp256k1 signer. Their owner can change the signers and gateway addresses.",
     "Some checkers accept an L2 state root signed by any configured secp256k1 signer, with no proof of the root. Their owner can change the signers and gateway addresses."),
    ("Someone could work out the signer's key and sign any L2 state.",
     "Someone could work out a signer's key, or the owner's key, and sign any L2 state."),
    ("The signer's public key is visible once it has signed. The findings do not say which names use these checkers.",
     "The signer's public key is visible once it has signed. No production instance of these checkers was found."),
    ("Point a checker to a gateway the attacker runs; most checkers would still check proofs, so this mainly blocks answers.",
     "Point a checker to a gateway the attacker runs. Where the checker verifies proofs, this only blocks answers. On the trusted checker, replace the signers or hooks, and ENS accepts false records."),
]
_raw = open('data/cards-v3y.json').read()
for _o, _n in _C2FIX: assert _raw.count(_o) == 1, _o
_tail = ".replace('public key..', 'public key.')))"
assert src.count(_tail) == 1
src = src.replace(_tail, ".replace('public key..', 'public key.')" + ''.join('.replace(%r, %r)' % (_o, _n) for _o, _n in _C2FIX) + "))")
_ti = "from titles import TITLES, ABOUT"
assert src.count(_ti) == 1
src = src.replace(_ti, _ti + "\nTITLES.update({'C2-T1': 'LazyTrustedVerifier', 'C2-T2': 'LazyOwnable'})"
                        "\nABOUT.update({'C2-T1': 'The checkers that accept an L2 state root signed by any configured signer, with no proof of that root. Signers are secp256k1 keys.'})")
# Section order on every card (owner, 2026-12-15): Failure mode moves above Quantum exposure, so the quantum and classical sections sit together.
_ho = "['q','Quantum exposure'],['brk','Failure mode']"
assert src.count(_ho) == 1
src = src.replace(_ho, "['brk','Failure mode'],['q','Quantum exposure']")
a = src.index("# Final values (owner approved 2026-12-13)")
b = src.index("rows = [json.loads(l) for l in open('data/assigned.jsonl')]")
src = src[:a] + "UP = {}\nTODAY = {}\nEXR = collections.defaultdict(set)\nYESCARD = set()\n" + src[b:]
src = src.replace("""        vals = per[(full, r['path'])][sha]
        if r['id'] in UP: vals.add(UP[r['id']])
        if r['id'] in TODAY: tdy[(full, r['path'], sha)].add(TODAY[r['id']])""",
"""        if V3VAL.get(r['id']) is None: continue
        act, td, gt = V3VAL[r['id']]
        per[(full, r['path'])][sha].add(json.dumps([act, gt]))
        if td: tdy[(full, r['path'], sha)].add('yes')
        if act != 'none-needed': EXR[(key, full, r['path'], sha)].add(EXPO.get(r['id'], 'inherited' if ty in ('T2', 'T3') else 'local'))
        if act != 'none-needed': YESCARD.add(key)""")
assert 'V3VAL' in src
_r = "for k in comp: comp[k] = [x[2] for x in sorted(comp[k])]"
assert _r in src
src = src.replace(_r, _r + "\nfor k in comp: comp[k] = [c for c in comp[k] if c not in ('A6-T9', 'B5-T7', 'B5-T3', 'B6-T5', 'C1-T3')]")
_l = "rows = [json.loads(l) for l in open('data/assigned.jsonl')]"
assert src.count(_l) == 1
src = src.replace(_l, _l + "\nfor _x in rows:\n    if _x['component'] == 'C1' and _x['ctype'] == 'T3': _x['ctype'] = 'T6'  # owner 2026-12-14: testnet-only card removed")
_t = "from titles import TITLES, ABOUT"
assert _t in src
_HOSTOLD = "if r['component'] != cid or r['ctype'] != ty or '@' not in r['id']: continue\n        short, sha = r['id'].split(':')[0].split('@')\n        full = r['repo'] if '/' in (r['repo'] or '') else 'ensdomains/' + short\n"
_HOSTNEW = "if r['component'] != cid or r['ctype'] != ty: continue\n        if '@' not in r['id']:\n            if key != 'F4-T7' or (V3VAL.get(r['id']) or ('x',))[0] == 'none-needed': continue\n            sha, full, r = 'live', 'Public ENS websites', dict(r, path=r['id'].split(':')[0])  # owner 2026-12-14: list the websites\n        else:\n            short, sha = r['id'].split(':')[0].split('@')\n            full = r['repo'] if '/' in (r['repo'] or '') else 'ensdomains/' + short\n"
assert src.count(_HOSTOLD) == 1
src = src.replace(_HOSTOLD, _HOSTNEW)
src = src.replace(_t, _t + """
TITLES.update({'F1-T0': 'rasterize.ts', 'E1-T4': 'issueRhinestoneAccessToken.ts, push.ts and auth/index.ts'})
ABOUT.update({'F1-T0': 'The service code that calls a private image-rendering service with an identity token that Google Cloud signs.', 'E1-T4': "The server code that signs an access token for Rhinestone and the app's web-push identity, and that checks a user's sign-in signature."})
ABOUT.update({
 'B5-T7': 'The live registration script. It uses API keys for the Circle and Rhinestone services, read from the environment. This is not a quantum risk.',
 'C1-T7': "durin's verify and gateway scripts. They use block-explorer API keys, an RPC key and the GitHub workflow token, supplied when they run. This is not a quantum risk.",
 'F3-T7': 'The workflows that use Slack webhooks, Cloudflare and GitHub tokens and other secrets, supplied when they run. This is not a quantum risk.',
 'F3-T3': 'The workflows that act with GitHub workflow tokens and Cloudflare deploy tokens, supplied when they run.',
 'B7-T3': "The copied packages' own deploy code. It works out where contracts will be deployed.",
 'B6-T3': 'About 160 v1-to-v2 migration and setup steps. They run from deployer and admin wallets, controlled by secp256k1 keys.',
 'A7-T7': 'The shared config files. They build the Infura web address with an access key read from the environment. This is not a quantum risk.',
 'A5-T7': 'The prover scripts that read blockchain data through RPC services. Their access keys, read from the environment, go in the web address. This is not a quantum risk.',
 'B6-T7': 'The scripts that call Codecov, The Graph and Etherscan. They use API keys and tokens, read from the environment. This is not a quantum risk.',
 'E1-T7': 'The app and server code that uses login-session tokens (HS256) and API keys for The Graph, SendGrid, Rhinestone and others. Most are read from the environment. This is not a quantum risk.',
 'F1-T7': "The image and data services' Infura and OpenSea keys, allowed-website lists and webhook secrets, supplied when they run. This is not a quantum risk.",
 'F2-T7': "The services' MoonPay key and HMAC signing secret, Alchemy key and sign-in client secret, supplied when they run. This is not a quantum risk.",
 'C2-T7': 'The gateway config files and scripts. They use Alchemy and dRPC RPC keys and explorer API keys, supplied when they run. This is not a quantum risk.'})
TITLES.update({"B8-T3": "rocketh/config.ts", "C1-T3": "DeployL1Resolver.sh and DeployL2Contracts.sh", "B6-T3": "migration.ts and migrate.ts", "C2-T3": "deploy.ts and serve.ts"})
ABOUT.update({"A1-T3": "The scripts that created the registry and the root. They ran mainly from one deployer wallet, controlled by one secp256k1 key.", "B8-T3": "The config file that sets ENSv2's deployer accounts. Those accounts are wallets, controlled by secp256k1 keys.", "A2-T2": "The contracts that hold each .eth name as a token and decide who may register it. Name owners' wallets are controlled by secp256k1 keys. The contracts' owners lead to the DAO timelock.", "D1-T2": "The governance contracts where delegates vote, the timelock carries out proposals and single owners run the token stream and multi-delegate. Where a delegate or owner is a wallet, a secp256k1 key controls it.", "A2-T3": "The scripts that installed the .eth registrar and its controllers. Most steps ran from one deployer wallet, controlled by one secp256k1 key.", "B6-T3": "About 140 v1-to-v2 migration and setup steps. They run from deployer and admin wallets, controlled by secp256k1 keys.", "C2-T3": "The scripts that deploy the proof checkers, and a server that signs L2 state roots. Both use secp256k1 keys.", "A7-T3": "The scripts that deploy contracts. They send transactions from deployer wallets, controlled by secp256k1 keys.", "A4-T3": "The scripts that installed the public, owned and extended DNS resolvers. Most steps ran from one deployer wallet, controlled by one secp256k1 key."})""")
_c = "CRQC = sorted(k for k, v in CARDS.items() if not (v['q'].startswith('Barely') or v['q'].startswith('It is not')))"
assert _c in src
src = src.replace(_c, "CRQC = sorted(k for k, v in CARDS.items() if (k in YESCARD or k not in CODE or k in ('A5-T0', 'A7-T6', 'B5-T6', 'E1-T9')) and not (v['q'].startswith('Barely') or v['q'].startswith('It is not')))")
# One value per file: the step that must happen first wins; its gate goes with it.
a = src.index("    inh = ty in ('T2', 'T3')")
b = src.index("    CODE[key] = {'expo'")
src = src[:a] + """    inh = ty in ('T2', 'T3') or (ty in ('T0', 'T6') and CARDS[key]['q'] == K1Q)
    ORD = ['outside-only', 'user-wallet', 'dao-swappable', 'redeploy', 'app-release', 'operator-config', 'none-needed']
    for rp, rs in repos.items():
        for x in rs:
            vals = [json.loads(v) for v in x['lv']]
            act, gt = sorted(vals, key=lambda v: ORD.index(v[0]) if v[0] in ORD else 9)[0]
            x['lv'] = [act]; x['g'] = gt
            if act == 'none-needed': x['td'] = False
            ee = EXR[(key, rp, x['path'], x['latest'])]
            x['e'] = 'local' if 'local' in ee else ('inherited' if 'inherited' in ee else 'none')
            x['st'] = _ST.get((key, rp, x['path']))
""" + src[b:]
src = src.replace("latest = max(bysha, key=lambda c: DATES.get(f'{full}@{c}') or '')", "latest = max(bysha, key=lambda c: (DATES.get(f'{full}@{c}') or '', c))")
src = src.replace("open('data/card-base.html', 'w')", "open('data/card-base-v3.html', 'w')")
src = src.replace("import runpy; runpy.run_path('build_card2.py')", "")
src = src.replace("open('data/assigned.jsonl')", "open('data/assigned-v3y.jsonl')").replace("open('data/claims.json')", "open('data/claims-v3y.json')")
assert 'assigned-v3y' in src and 'claims-v3y' in src
exec(compile(src, 'build_card_v3', 'exec'), {'V3VAL': V3VAL, 'EXPO': EXPO, '_ST': _ST, '__name__': '__v3__'})

# ---- stage 2: build_card2.py, patched ----
src = open('build_card2.py').read()
src = src.replace("open('data/card-base.html')", "open('data/card-base-v3.html')")
_d = "at block 26,550,814 (December 3, 2026).</p>"
assert _d in src
src = src.replace(_d, "at block 26,550,814 (December 3, 2026). We read the owners and role holders of the deployed contracts on December 14 and 15, 2026.</p>")
assert 'Broken by a quantum computer' in src
src = src.replace('Broken by a quantum computer', 'Broken by a CRQC')
src = src.replace('#a3272a', 'var(--red)')
_w = "lists every file we flagged"
assert _w in src
src = src.replace(_w, "lists the files we flagged")
src = src.replace("open('card.html', 'w').write(s)\nopen('card2.html', 'w').write(s)", "open('card-v3.html', 'w').write(s)")
src = src.replace("print('card.html written (card2.html kept as a copy)')", "print('card-v3.html written')")
a = src.index("_F = [json.loads(l) for l in open('data/update-path-final.jsonl')]")
b = src.index("assert '__NNEED__' not in s")
src = src[:a] + """_need = [r for r in V3 if r['needs_new_crypto'] == 'yes']
_td = sum(1 for r in _need if any(x.get('waits_on') == 'nobody' for x in r['sets']))
_ins = sum(1 for r in V3 if r['needs_new_crypto'] != 'out-of-scope')
s = s.replace('Of the 4,147 findings,', f'Of the {_ins:,} findings in production code,')
s = s.replace('__NNEED__', f"{len(_need):,}").replace('__NTODAY__', f"{_td:,}")
def _site(i):
    h = i.split(':')[0]
    return i.split('@')[0] + ':' + i.split(':', 1)[1] if '@' in h else i
_ns = len({_site(r['id']) for r in _need})
_nloc = sum(1 for r in _need if EXPO.get(r['id']) != 'inherited')
_nact = sum(1 for r in _need if EXPO.get(r['id']) == 'inherited' and any(x.get('waits_on') == 'nobody' for x in r['sets']))
_nwait = len(_need) - _nloc - _nact  # owner 2026-12-14: provisional wording, to be revisited
_nwal = sum(1 for r in _need if EXPO.get(r['id']) == 'inherited' and not any(x.get('waits_on') == 'nobody' for x in r['sets']) and r['sets'][0].get('ens_action') == 'user-wallet')
_nout = _nwait - _nwal  # red team 2 (decision 68): not all of them wait on user wallets
assert _nwal + _nout == _nwait
_pw = {r['sets'][0].get('waits_on') for r in _need if EXPO.get(r['id']) == 'inherited' and not any(x.get('waits_on') == 'nobody' for x in r['sets']) and r['sets'][0].get('ens_action') != 'user-wallet'}
assert _pw == {'Ethereum', 'Scroll', 'Linea', 'Ethereum and Linea', 'Linea and Scroll', 'ZKsync', 'GitHub and npm', 'npm and Sigstore', 'Google Cloud', 'the DNS root and DNS zone owners'}, _pw  # the cover names these parties (v3z4: the 5 returned findings bring ZKsync and Ethereum and Linea back; decision 113)
_tw = " ENS can start on __NTODAYV__ of them today;"
_old = f" ENS can start on {_td:,} of them today;"
assert _old in s
s = s.replace(f"that require new cryptography to survive a quantum computer.</b>{_old}",
    f"that require new cryptography to survive a quantum computer.</b> ({_ns:,} distinct places in the code; a place audited at several commits counts once for each commit.) Within each repository and audited commit, each exposure counts once, at the code that signs or checks. Of these, {_nloc:,} are ENS code or keys that need new cryptography. {_nact:,} rest on an owner key, and ENS can act on at least one owner today (for example, a key the ENS DAO holds). {_nwal:,} rest on user wallets only, which ENS cannot upgrade. {_nout:,} rest only on outside parties: Ethereum, Scroll, Linea, GitHub, npm, Sigstore, and the DNS root and DNS zone owners.{_old}")
assert 'distinct places in the code' in s
""" + src[b:]
assert "open('card-v3.html', 'w')" in src
exec(compile(src, 'build_card2_v3', 'exec'), {'V3': V3, 'EXPO': EXPO, '__name__': '__v3__'})

# ---- stage 3: v3 labels, Gate column, and the kept mock elements ----
s = open('card-v3.html').read()
LBL = "const LBL={'redeploy':'contract redeploy','dao-swappable':'DAO swap','operator-config':'config change','app-release':'app release','user-wallet':'wallet upgrade','outside-only':'upstream fix','none-needed':'none needed'};"
s, n = re.subn(r"const LBL=\{[^}]*\};", LBL, s, count=1); assert n == 1
_H = [
 ('<a href="https://github.com/${r.repo}">${esc(r.repo)}</a>', '${r.repo===\'Public ENS websites\'?esc(r.repo):`<a href="https://github.com/${r.repo}">${esc(r.repo)}</a>`}'),
 ('<a href="https://github.com/${r.repo}/blob/${x.latest}/${x.path}"', '<a href="${x.latest===\'live\'?\'https://\'+x.path+\'/\':\'https://github.com/\'+r.repo+\'/blob/\'+x.latest+\'/\'+x.path}"'),
 ('<th>File</th>', '<th>${NN==\'sites\'?\'Website\':\'File\'}</th>'),
 ('<td class="fc">${x.td', '<td class="fc${x.latest===\'live\'?\' hostrow\':\'\'}">${x.td'),
 ('let seen=0;const LIM=10,', 'let seen=0;const NN=code&&code.repos[0].rows[0].latest===\'live\'?\'sites\':\'files\';const LIM=10,'),
 ("this.textContent=o?'Show fewer files':'Show ${total-LIM} more files'", "this.textContent=o?'Show fewer ${NN}':'Show ${total-LIM} more ${NN}'"),
 ('">Show ${total-LIM} more files</button>', '">Show ${total-LIM} more ${NN}</button>'),
 ('</style>', '.callout td.hostrow .fn{overflow-wrap:anywhere}</style>'),
]
for _o, _n in _H:
    assert s.count(_o) >= 1, _o
    s = s.replace(_o, _n, 1)
NOTE = "const NOTE={'redeploy':'ENS deploys a new contract','dao-swappable':'the DAO votes to replace this part','operator-config':'the operator changes a setting','app-release':'the maintainers release a new version of the app','user-wallet':'each holder moves to a post-quantum wallet; ENS changes no code','outside-only':'an outside party fixes it; ENS changes nothing','none-needed':'a quantum computer barely weakens this hash'};"
s, n = re.subn(r"const NOTE=\{[^}]*\};", NOTE, s, count=1); assert n == 1
# Gate column
a = '<th>Update path</th></tr></thead>'
assert s.count(a) == 1, s.count(a)
s = s.replace(a, '<th>Update path</th><th>Gate</th></tr></thead>')
s = s.replace('<th colspan="3" scope="rowgroup">', '<th colspan="4" scope="rowgroup">')
a = '<span class="vh">Update path: </span>${vs(x.lv)}</td>'
assert s.count(a) == 1, s.count(a)
s = s.replace(a, a + '<td role="cell"><span class="vh">Gate: </span>${gc(x.g)}</td>')
k = s.rindex('<script>') + len('<script>')
s = s[:k] + """const gc=g=>{if(!g)return '';const [t,l,full]=g;if(t==='o'&&full)return `<span class="fw"><button type="button" class="chip gt-o fold" aria-expanded="false" title="Waits on ${esc(full)}">${esc(l)}</button><span class="fs" role="note" hidden>Waits on ${esc(full)}</span></span>`;return `<span class="chip gt-${t}">${esc(l)}</span>`};""" + s[k:]
s = s.replace('<section><h2>Update path</h2> <p>We’ve identified four update paths: upstream, redeployment, DAO-owned, or operator config.</p></section>',
 '<section><h2>Update path</h2> <p>Contract redeploy, DAO swap, config change, app release, wallet upgrade, upstream fix, or none needed. Wallet upgrade: a holder can already move a name to a contract wallet with a post-quantum check. Most holders will wait for their wallet to support post-quantum signatures.</p></section><section><h2>Gate</h2> <p>Who moves first: the outside party the change waits on, or, when it waits on nobody, the ENS role that acts.</p></section>')
s = s.replace('with its exposure and update path.', 'with its exposure, update path and gate.')
s = s.replace('the rest wait on Ethereum, the DNS root, the OP Stack, Arbitrum, Linea, Scroll, browsers and certificate authorities, the Web Push standard or Rhinestone.</p></section>', 'the rest wait on Ethereum, an L2, the DNS root, browsers and certificate authorities, or an outside service.</p></section>')
_m = 'or an outside service.</p></section>'
assert s.count(_m) == 1
s = s.replace(_m, _m + '<section><h2>Verification</h2> <div class="vsteps"><p>Two AI models, Codex and Claude Sonnet, each read all 4,021 findings and applied the same written rule set (RULES-v3, published in the report; the final version, RULES-v3.1, adds three rulings on counting each exposure once). They disagreed on 309.</p><p>Two more AI agents (Claude Opus and Claude Sonnet) read each of the 309 against the code, and a third (Claude Opus) decided the 59 where those two differed. That review moved 119 findings out of scope because they are not production code (testnet-only scripts and developer tools), which leaves 3,902.</p><p>Compared with the decided values, Codex was wrong on 3.4% of the 4,021 findings and Claude Sonnet on 1.4%. A finding counts as wrong when it misjudged either of two things: whether the code needs new cryptography, or whether ENS can begin its post-quantum change without waiting for another party. Findings where both models agreed were not reviewed in that step.</p><p>A red team by another AI model then tested the atlas against the code and its sources, and Claude Opus read each finding it challenged again against the code.</p><p>Then Claude Opus read a random sample of 299 findings that no judge had read, without seeing their values, and 549 more findings that matched the kinds of error that sample found; a second Claude Opus agent judged each disagreement against the code. These checks moved 49 more findings out of scope (mostly testnet-only scripts), which leaves 3,853, and changed 63 other findings.</p><p>Claude Opus then re-read the findings that matched three counting patterns (RULES-v3.1, section 8), and mapped every exposure that a finding records so that, within each repository and audited commit, it counts once, at the code that signs or checks. A Claude Opus judge decided each change against the code. This removed 265 double counts and added 17 exposures that no finding counted. Together, these two steps moved 15 more findings out of scope, which leaves 3,838 in production code.</p><p>Then Codex read a random sample of 200 findings that no judge had read, without seeing their values. A Codex judge ruled on the 28 where its reading and the audit differed. On six, the judge ruled the audit wrong. A Claude Opus judge ruled the audit right on all six. The owner settled each one against the written rules, and the audit\'s value stood in every case. The measured error is 0 of 200 (95% upper bound: about 1.8%). The sample covers findings that are not hash-only. Hash-only findings measured about 1% error in an earlier sample.</p><p>A second red team by the same model then tested the finished atlas against the code. It refuted 15 claims and challenged 5 premises. Claude Opus and Codex each judged all 20 against the code, and the owner settled the two where they differed. The fixes: the exposure label on three findings, the split of the user-wallet group on the cover, four hash sentences and the wording of two sentences. Four findings that need new cryptography sat on cards that said "This is not a quantum risk"; they now have their own cards. The red team also found a CI script that only uploads test coverage; its three findings moved out of scope with its card. It also found three owner-only functions with no finding; Claude Opus read each, and three findings were added. That leaves ' + format(sum(1 for r in V3 if r['needs_new_crypto'] != 'out-of-scope'), ',') + ' in production code.</p><p>AI agents set the exposure of each finding that needs new cryptography, from the definitions below; Claude Opus found one error in a sample of 100. The atlas shows the corrected values.</p></div></section>')
_e = '<section><h2>Exposure</h2> <p>PQ vulnerability is flagged as either inherited or local.</p></section>'
assert s.count(_e) == 1
s = s.replace(_e, '<section><h2>Exposure</h2> <p>Inherited: the code trusts an Ethereum account, and Ethereum checks that account’s signature. Local: ENS code checks the signature or holds the key itself. Exposure tells where the weakness comes from. It does not tell whether ENS must wait; the gate tells that.</p></section>')
CSS = """<style id="v3">
.c-app-release{color:#3f5f86}.c-user-wallet{color:#7a5c48}.c-outside-only{color:var(--purple)}
.chip.gt-r{background:var(--g8);color:var(--g0);border-color:var(--g8)}
.chip.gt-o{color:var(--g6);border-color:var(--g5);background:transparent}
.chip.gt-n{color:var(--g5);border-style:dashed}
</style>"""
s = s.replace('</head>', CSS + '</head>', 1)
# Kept mock elements: index panel, stamp, margin notes, title block, square tick, layer font.
m = open('card-mock-v3.html').read()
keep = re.search(r'<style id="mock2">.*?</style>', m, re.S).group(0) + re.search(r'<style id="mock3">.*?</style>', m, re.S).group(0)
js = re.search(r'<script id="mock3js">.*?</script>', m, re.S).group(0)
js = js.replace("['e-title','Title block'],", '')
_t = js.index('tb.innerHTML=`'); _u = js.index('`;', _t)
js = js[:_t] + 'tb.innerHTML=`<span>${m?m[1]:\'\'}</span><span>Card ${m?m[2]+\' of \'+m[3]:\'\'}</span>`;' + js[_u+2:]
js = js.replace("if(pos)tb.querySelector('.kp').appendChild(pos.cloneNode(true));", '')
js = js.replace('"e-stamp","e-margin","e-tick"', '"e-stamp","e-margin","e-title","e-tick"')
keep = keep + '<style>html.e-title #card .tb,html #card .tb{display:flex!important;justify-content:space-between;gap:1rem;margin:1.75rem 0 .75rem;padding:0;border:0;font-family:var(--sans);font-size:.8125rem;line-height:1.5;color:var(--g6);font-variant-numeric:tabular-nums} html #card>.pos{margin-top:0} html #card aside.callout{position:relative;margin:2.5rem calc(var(--pad) * -.5) 0;padding:1.25rem 1.5rem 1rem;background:#fff;border:1px solid var(--g1);border-top:1px solid var(--g1);border-radius:6px;box-shadow:0 1px 1px rgb(16 35 67 / .04),0 4px 8px -2px rgb(16 35 67 / .07),0 16px 32px -12px rgb(16 35 67 / .14)} html #card aside.callout table{margin:0} html #card aside.callout tr:last-child td{border-bottom:0} @media (max-width:1400px){html.e-margin #card .sn sup{position:static;margin-right:.3rem}} @media (max-width:600px){html #card .callout td.fc{position:relative;padding-left:1.1rem!important}html #card .callout td.fc>.tdm{left:.15rem}} :root[data-theme=mythic] #card aside.callout{background:var(--g0)} html #card .chip.c-plain,html #card .chip.c-none-needed,html #card .chip.gt-n{border-color:transparent!important;border-style:solid!important;background:none!important;color:var(--g6)} html #card .pos a.q,html #card .pos a.q.cur{background:var(--red);border-color:var(--red)} html #card .pos a.cur{outline:2px solid var(--g9);outline-offset:2px} html.e-tick #tree a.card.crqc-k::before,html.e-tick #tree a.card.crqc-k.on::before{background:var(--red)} html.e-tick #tree a.card.crqc-k.on::before{outline:1.5px solid var(--g9);outline-offset:1.5px} html #card .tdm{width:9px;height:9px;border-radius:1.5px;background:var(--red)} html #card .callout td.fc>.tdm{position:absolute;left:.1rem;top:50%} html #card .tdm::after{content:"";position:absolute;inset:0;margin:auto;width:3px;height:3px;border-radius:50%;background:var(--g0)} html #card .callout td.fc>.tdm{margin-top:-4.5px} html #card .callout td.fc{padding-left:1.35rem} html section{border-top:0;padding:1.15rem 0} html .atlas li{border-top:0} html .lg{border-top:0} html.e-title #card .tb .rv td{border-bottom:0} html p.about,html .cv p.about{font-size:1.1875rem} html #card .sn,html.e-margin #card .sn,html #card .sn a,html #card .callout th a{font-size:.8125rem} html details.pv summary,html details.pv summary.on,html a.intro,html a.intro.on,html .pager a{font-size:.8125rem} html .pager a{font-size:1rem} html .pp,html .tb dt,html section h2,html #card .callout thead th,html.e-title #card .tb small,html.e-tabs #tree details.lv>summary{letter-spacing:.08em;font-weight:600;font-size:.6875rem}html #card .callout thead th+th{text-align:center} html.e-tabs #tree details.lv>summary,html #tree details.lv>summary{color:var(--g9);font-weight:650} html #card .callout code .fd{color:var(--g6)} html #card .callout code .fn{color:var(--g9);white-space:nowrap} html .vsteps p{margin:0 0 .75rem} html .vsteps p:last-child{margin-bottom:0} html body{background-image:none!important} html .pos a,html .lg i,html .sq a,html #card .tdm,html.e-tick #tree a.card.crqc-k::before{border-radius:2px} html .chip,html .arch,html .srb,html .srch input,html .fw .fs,html nav summary,html .intro{border-radius:4px} html #card,html .wrap>nav,html #card aside.callout,html .pop{border-radius:8px} html .cv section.lay{position:relative;margin:2rem calc(var(--pad) * -.5) 0;padding:1.25rem 1.5rem 1rem;background:#fff;border:1px solid var(--g1);border-radius:8px;box-shadow:0 1px 1px rgb(16 35 67 / .04),0 4px 8px -2px rgb(16 35 67 / .07),0 16px 32px -12px rgb(16 35 67 / .14)} :root[data-theme=mythic] .cv section.lay{background:var(--g0)} html .lay>h2{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;margin:0} html .atlas li{grid-template-columns:14rem minmax(0,1fr)} html .lg{padding-left:15.25rem;margin-top:1rem} @media (max-width:760px){html .atlas li{grid-template-columns:1fr} html .lg{padding-left:0}} @media (min-width:901px){html .wrap>nav{position:relative;top:auto;align-self:stretch;height:auto;max-height:none;overflow:visible} html .wrap>nav>.nin{position:sticky;top:.75rem;max-height:calc(100vh - 1.5rem);overflow:auto} html .wrap>main{align-self:stretch;display:flex;flex-direction:column} html .wrap>main>.cardbox{flex:1 0 auto} html .wrap>nav{contain:size;overflow:hidden} html .wrap>nav>.nin{max-height:min(calc(100vh - 1.5rem),100%)}} html .cardbox{--pad:clamp(1.5rem,3.2vw,2.75rem);background:var(--g0);border:1px solid var(--g3);border-radius:8px} html .cardbox>#card{background:none;border:0;border-radius:0;padding-bottom:1.25rem} html #pager{display:none} html .cardbox>#card{padding-bottom:var(--pad)} html.e-title #card .tb,html #card .tb{display:none!important} html #card>.pos{margin-top:1.75rem} html.e-margin #card .sn{padding-left:1.5rem} html.e-margin #card .sn sup{left:.6rem;top:.05rem} html nav a.card{border-left:0;margin-left:1.35rem;padding-left:15px} html.e-tick #tree a.card.crqc-k::before{left:0;top:calc(.25rem + .4em)} html #card .callout td .chip:not(.gt-r):not(.c-plain):not(.c-none-needed):not(.gt-n){color:var(--g8);border-color:var(--g5);background:transparent} html #card .callout td .chip.gt-r{background:#0080BC;border-color:#0080BC;color:#fff} html #card .callout td[role=cell]{width:1%;white-space:nowrap} html #card .callout td[role=cell] .chip{display:block;text-align:center;box-sizing:border-box} html #card .callout td[role=cell] .fw{display:block} html #card .callout td[role=cell] .chip.c-plain,html #card .callout td[role=cell] .chip.c-none-needed,html #card .callout td[role=cell] .chip.gt-n{padding-left:.45rem} html #card .callout td.fc>.tdm{top:calc(.55rem + .5lh);margin-top:-4.5px} html #card .callout table{width:100%;max-width:100%} html #card .callout td.fc .fd,html #card .callout td.fc .fn{white-space:normal;overflow-wrap:normal;word-break:keep-all} html #card .callout td[role=cell] .chip{width:100%;margin:0;font:inherit;font-family:var(--sans);font-size:.6875rem;line-height:1;padding:.28rem .45rem .3rem;vertical-align:top} html #card .callout td[role=cell] .chip:not(.gt-r):not(.gt-o){border-color:transparent!important;background:none!important} html #card .callout td .chip.gt-o{background:#4A5C63!important;border-color:#4A5C63!important;color:#fff!important} html #card .callout td .chip[data-g="ENS DAO"]{background:#007C23!important;border-color:#007C23!important;color:#fff!important} html #card .callout td .chip[data-g="Ethereum"]{background:#011A25!important;border-color:#011A25!important;color:#fff!important} html #card .callout td .chip[data-g="Multi"]{background:#674D49!important;border-color:#674D49!important;color:#fff!important} html nav a.card{overflow-wrap:break-word;min-width:0} @media (max-width:600px){html #card .callout td[role=cell]{width:auto;white-space:normal} html #card .callout td[role=cell] .chip{display:inline-block;width:auto;text-align:left} html #card .callout td[role=cell] .fw{display:inline}} :root[data-theme=mythic] #card .callout td .chip[data-g="Ethereum"]{border-color:var(--g5)!important} html .tbtn{display:inline-flex;align-items:center;gap:.15rem} html:root[data-theme=mythic]{--g0:#121212;--g1:#000;--g2:#1c1c1c;--g3:#2b2b2b;--g5:#5a5a5a;--g6:#a0a0a0;--g8:#d6d6d6;--g9:#f2f2f2;--edge:#5a5a5a} html #rbar{position:fixed;top:0;left:0;right:0;height:2px;background:var(--g9);transform:scaleX(0);transform-origin:0 50%;z-index:100;pointer-events:none} html .chip.gt-n,html .c-none,html .chip.c-none-needed{color:var(--g6)} html .srb[aria-expanded=true]:focus-visible,html .srb:focus-visible,html .sq a:focus-visible,html .fold:focus-visible,html a:focus-visible,html button:focus-visible{outline:2px solid var(--purple);outline-offset:2px} html .srch input:focus-visible{outline:2px solid var(--purple);outline-offset:2px}</style>'
s = s.replace('</head>', keep + '</head>', 1).replace('</body>', js + '</body>', 1)
_e = '<span class="chip c-expo">${code.expo}</span>'
assert _e in s, 'expo cell'
s = s.replace(_e, '<span class="chip c-expo${(x.e||code.expo)===\'none\'?\' c-plain\':\'\'}">${x.e||code.expo}</span>')
s = s.replace('#a3272a', 'var(--red)')
_p = "<code>${esc(x.path).replace(/\\//g,'/<wbr>')}</code>"
assert _p in s, 'path cell'
s = s.replace(_p, '<code>${(()=>{const i=x.path.lastIndexOf(\'/\');return i<0?`<span class="fn">${esc(x.path).replace(/_/g,\'_<wbr>\').replace(/([a-z0-9])([A-Z])/g,\'$1<wbr>$2\')}</span>`:`<span class="fd">${esc(x.path.slice(0,i+1)).split(\'/\').join(\'/<wbr>\')}</span><span class="fn">${esc(x.path.slice(i+1)).replace(/_/g,\'_<wbr>\').replace(/([a-z0-9])([A-Z])/g,\'$1<wbr>$2\')}</span>`})()}</code>')
assert '<article id="card"></article><div class="pager" id="pager"></div>' in s
s = s.replace('<article id="card"></article><div class="pager" id="pager"></div>', '<div class="cardbox"><article id="card"></article><div class="pager" id="pager"></div></div>')
assert s.count('<nav id="nav" aria-label="Protocol map">') == 1 and s.count('</nav>') == 1
s = s.replace('<nav id="nav" aria-label="Protocol map">', '<nav id="nav" aria-label="Protocol map"><div class="nin">').replace('</nav>', '</div></nav>')
s = s.replace('</body>', "<script>(()=>{const fix=()=>{const ns=[...document.querySelectorAll('#card .sn')];ns.forEach(n=>n.style.transform='');if(!document.documentElement.classList.contains('e-margin')||innerWidth<=1400)return;let last=-1e9;ns.forEach(n=>{if(getComputedStyle(n).position!=='absolute')return;const r=n.getBoundingClientRect();const d=last+16-r.top;if(d>0){n.style.transform=`translateY(${d}px)`;last=r.bottom+d}else last=r.bottom})};const c=document.getElementById('card');new MutationObserver(()=>requestAnimationFrame(fix)).observe(c,{childList:true});addEventListener('resize',fix);addEventListener('load',fix)})()</script>" + '</body>')
_g1 = 'class="chip gt-o fold" aria-expanded="false" title="Waits on ${esc(full)}"'
_g2 = 'return `<span class="chip gt-${t}">${esc(l)}</span>`}'
assert s.count(_g1) == 1 and s.count(_g2) == 1
s = s.replace(_g1, _g1 + ' data-g="${esc(l)}"').replace(_g2, 'return `<span class="chip gt-${t}" data-g="${esc(l)}">${esc(l)}</span>`}')
_t = ">${esc(TITLES[k]||TXT[k].t)}</a>`).join('')}</details>"
assert s.count(_t) == 1
s = s.replace(_t, ">${esc(TITLES[k]||TXT[k].t).replace(/([a-z])([A-Z])/g,'$1<wbr>$2').replace(/([a-z])[.]/g,'$1.<wbr>')}</a>`).join('')}</details>")
assert s.count('<div id="tree"></div>') == 1
s = s.replace('</body>', '<div id="rbar" aria-hidden="true"></div><script>(()=>{const b=document.getElementById(\'rbar\');const up=()=>{const c=document.getElementById(\'card\');if(!c)return;const r=c.getBoundingClientRect();const t=r.height-innerHeight;const f=t<=0?1:Math.min(1,Math.max(0,-r.top/t));b.style.transform=\'scaleX(\'+f+\')\'};addEventListener(\'scroll\',up,{passive:true});addEventListener(\'resize\',up);addEventListener(\'hashchange\',()=>setTimeout(up,50));document.addEventListener(\'click\',()=>setTimeout(up,50));addEventListener(\'load\',up)})()</script>' + '</body>', 1)
assert s.count('const on=JSON.parse(localStorage.getItem(\'mk6\')||\'["e-stamp","e-margin","e-title","e-tick","e-tabs"]\');') == 1 and s.count("addEventListener('DOMContentLoaded',()=>document.body.appendChild(p));") == 1
s = s.replace('const on=JSON.parse(localStorage.getItem(\'mk6\')||\'["e-stamp","e-margin","e-title","e-tick","e-tabs"]\');', "const on=['e-stamp','e-margin','e-title','e-tick','e-tabs'];")
s = s.replace("addEventListener('DOMContentLoaded',()=>document.body.appendChild(p));", '')  # owner 2026-12-14: settings panel removed, all options kept on
assert s.count('<button type="button" class="srb" id="srb"') == 1
s = s.replace('<button type="button" class="srb" id="srb"', '<span class="tbtn">' + '<button type="button" class="srb thb" id="thb" aria-label="Dark mode" aria-pressed="false"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/></svg></button>' + '<button type="button" class="srb" id="srb"', 1)
_k = s.find('</button>', s.find('id="srb"')) + len('</button>')
s = s[:_k] + '</span>' + s[_k:]
s = s.replace('</head>', "<script>(()=>{const r=document.documentElement,q=matchMedia('(prefers-color-scheme: dark)');const get=()=>{try{return localStorage.getItem('pq-theme')}catch(e){return null}};const dark=()=>{const t=get();return t?t==='dark':q.matches};const ap=()=>{const d=dark();d?r.setAttribute('data-theme','mythic'):r.removeAttribute('data-theme');const b=document.getElementById('thb');if(b){b.setAttribute('aria-pressed',d);b.setAttribute('aria-label',d?'Light mode':'Dark mode')}};document.addEventListener('click',e=>{if(!e.target.closest('#thb'))return;try{localStorage.setItem('pq-theme',dark()?'light':'dark')}catch(x){}ap()});q.addEventListener('change',ap);ap();document.addEventListener('DOMContentLoaded',ap)})()</script>" + '</head>', 1)
# ---- Method paragraph (owner text pass, 2026-12-15): rewritten from the data, one sentence per group ----
_mn = [r for r in V3 if r['needs_new_crypto'] == 'yes']
_mins = sum(1 for r in V3 if r['needs_new_crypto'] != 'out-of-scope')
def _msite(i):
    h = i.split(':')[0]
    return i.split('@')[0] + ':' + i.split(':', 1)[1] if '@' in h else i
_mns = len({_msite(r['id']) for r in _mn})
_can = lambda r: any(x.get('waits_on') == 'nobody' for x in r['sets'])
_mloc = [r for r in _mn if EXPO.get(r['id']) != 'inherited']
_mact = [r for r in _mn if EXPO.get(r['id']) == 'inherited' and _can(r)]
_mrest = [r for r in _mn if not _can(r)]
_mwal = [r for r in _mrest if EXPO.get(r['id']) == 'inherited' and r['sets'][0].get('ens_action') == 'user-wallet']
_mout = [r for r in _mrest if EXPO.get(r['id']) == 'inherited' and r['sets'][0].get('ens_action') != 'user-wallet']
_role = lambda r: {x.get('ens_role') for x in r['sets'] if x.get('waits_on') == 'nobody'}
_mdao = sum(1 for r in _mact if _role(r) == {'the ENS DAO'})
_mms = sum(1 for r in _mact if _role(r) == {'an ENS multisig'})
_mdep = sum(1 for r in _mact if _role(r) == {'the deployer'})
_hk = lambda r: r.get('holder_kind')
_mwal1 = sum(1 for r in _mact if _role(r) == {'the deployer'} and _hk(r) == 'single-wallet')
_mund = sum(1 for r in _mact if _role(r) == {'the deployer'} and _hk(r) == 'none-deployed')
assert _mdao + _mms + _mdep == len(_mact), (_mdao, _mms, _mdep, len(_mact))  # unfreeze 2026-12-17: the deployer split is not on the cover
assert len(_mloc) + len(_mact) + len(_mwal) + len(_mout) == len(_mn)
_mlocn = sum(1 for r in _mloc if _can(r))
_mtd = _mlocn + len(_mact)
assert len(_mn) - _mtd == len(_mrest)
_m2 = [r for r in _mact if any(x.get('waits_on') != 'nobody' for x in r['sets'])]
_m2w = [r for r in _m2 if any(x.get('ens_action') == 'user-wallet' for x in r['sets'])]
_m2o = [r for r in _m2 if any(x.get('ens_action') == 'outside-only' for x in r['sets'])]
assert len(_m2w) + len(_m2o) == len(_m2) and len(_m2o) == 1, (len(_m2), len(_m2w), len(_m2o))
pass  # unfreeze 2026-12-17: assert on 6 deployer findings removed (owner ruling). Was: v3z4: the 3 deployer findings with no deployed copy are back (decision 113)
assert len(_mloc) + len(_mact) + len(_mwal) + len(_mout) == len(_mn) and len(_mact) + len(_mwal) + len(_mout) == len(_mn) - len(_mloc)
_new = (f"Agents read each file and recorded every function or line of code that signs, verifies a signature, hashes, or holds a key or secret. "
 f"Of the {_mins:,} findings in production code, <b>we found {len(_mn):,} findings that require new cryptography to survive a quantum computer</b> "
 f"({_mns:,} distinct functions, lines of code or websites). "
 f"</p><p>{len(_mloc):,} of the {len(_mn):,} findings are local and {len(_mact) + len(_mwal) + len(_mout):,} findings are inherited. "
 f"Of the {len(_mact) + len(_mwal) + len(_mout):,} inherited findings, {len(_mact):,} findings rest on a role that ENS controls, {len(_mwal):,} findings rest on a user's own wallet, and {len(_mout):,} findings rest on an outside party: Ethereum, Scroll, Linea, ZKsync, GitHub, npm, Sigstore, Google Cloud, and the DNS root and DNS zone owners. "
 f"The ENS role is the ENS DAO for {_mdao:,} of the {len(_mact):,} findings, an ENS multisig for {_mms:,} findings, and the deployer for {_mdep:,} findings. "
 f"</p><p>ENS can start its post-quantum migration on {_mtd:,} of the {len(_mn):,} findings today: the {len(_mact):,} findings above, and {_mlocn:,} of the {len(_mloc):,} local findings. "
 f"In {len(_m2):,} of the {len(_mact):,} findings, a second part of the finding waits on someone outside ENS: in {len(_m2w):,} findings, the same check also protects names that users hold, and those names wait on Ethereum; in {len(_m2o):,} finding, the Scroll and Linea verifiers wait on their owners.")
_pat = re.compile(r'(<section><h2>Method</h2> )<p>(.*?)(</p></section><section><h2>Verification</h2>)', re.S)
assert len(_pat.findall(s)) == 1
assert '`' not in _new and '${' not in _new
s = _pat.sub(lambda m: m.group(1) + '<div class="vsteps jm"><p>' + _new + '</p></div></section><section><h2>Verification</h2>', s, count=1)
assert s.count('</head>') == 1
s = s.replace('</head>', '<style>html .jm p{text-align:justify}</style></head>', 1)
# ---- Verification block (decision 79, owner 2026-12-15): the full text moves to the report (PRD-report.md 8a); the cover keeps two sentences ----
_vnew = ("Two AI models, Codex and Claude, each read the findings and decided, by the same written rules, whether each finding needs new cryptography and whether ENS can start the post-quantum migration. "
         "They disagreed on 309 findings. On 59 of those, two more agents disagreed with each other, and a third agent decided on those 59 findings. "
         "A blind sample of 200 findings in which the code does more than hash measured an error of 0 of 200 (95% upper bound: about 1.8%); the full method is in the report.")
_vpat = re.compile(r'(<section><h2>Verification</h2>\s*<div class="vsteps">)(.*?)(</div></section>)', re.S)
assert len(_vpat.findall(s)) == 1
assert '`' not in _vnew and '${' not in _vnew
s = _vpat.sub(lambda m: m.group(1).replace('class="vsteps"', 'class="vsteps jm"') + '<p>' + _vnew + '</p>' + m.group(3), s, count=1)
# ---- Exposure block (owner text pass, 2026-12-15) ----
_enew = ("The exposure of ENS code is either inherited or local. "
         "If ENS code compares an address, and Ethereum checks the signature of the account at that address, the exposure is inherited. "
         "If ENS code checks the signature itself, or holds the private key, the exposure is local. "
         "Exposure does not show who must act first: when ENS controls the account at that address, the exposure is inherited and ENS can start now. "
         "The Gate shows who moves first.")
_epat = re.compile(r'(<section><h2>Exposure</h2>\s*)<p>(.*?)</p>(</section>)', re.S)
assert len(_epat.findall(s)) == 1
assert '`' not in _enew and '${' not in _enew
s = _epat.sub(lambda m: m.group(1) + '<p>' + _enew + '</p>' + m.group(3), s, count=1)
# ---- Update path block (owner text pass, 2026-12-15) ----
_unew = ("We identified several migration paths, including contract redeploy, DAO swap, config change, app release, wallet upgrade, and upstream fix. "
         "Wallet upgrade means that each user moves to a wallet that checks a post-quantum signature. "
         "Most users will wait until their wallet supports post-quantum signatures.")
_upat = re.compile(r'(<section><h2>Update path</h2>\s*)<p>(.*?)</p>(</section>)', re.S)
assert len(_upat.findall(s)) == 1
assert '`' not in _unew and '${' not in _unew
s = _upat.sub(lambda m: m.group(1) + '<p>' + _unew + '</p>' + m.group(3), s, count=1)
# ---- Gate block (owner text pass, 2026-12-15) ----
_gnew = ("The Gate determines whether ENS can start the post-quantum migration on a function or line of code today. "
         "If someone outside ENS must act first, the Gate names that party, such as Ethereum, an L2, the DNS root, or browsers and certificate authorities. "
         "If nobody outside ENS must act, the Gate names the ENS role that makes the change, such as the ENS DAO or an ENS multisig.")
_gpat = re.compile(r'(<section><h2>Gate</h2>\s*)<p>(.*?)</p>(</section>)', re.S)
assert len(_gpat.findall(s)) == 1
assert '`' not in _gnew and '${' not in _gnew
s = _gpat.sub(lambda m: m.group(1) + '<p>' + _gnew + '</p>' + m.group(3), s, count=1)
# ---- Status chip in the File cell (decision 87): "Retired" or "Not yet deployed", with a note that opens like the update-path chips ----
_old = '</code></a></td><td role="cell"><span class="vh">Exposure: </span>'
assert s.count(_old) == 1
_chip = ("</code></a>${x.st?`<span class=\"fw st\"><span class=\"vh\">Status: </span><button type=\"button\" class=\"chip c-plain fold\" aria-expanded=\"false\">"
         "${x.st==='retired'?'Retired':x.st==='published'?'Published only':'Not yet deployed'}<span class=\"ar\" aria-hidden=\"true\">\u25b8</span></button>"
         "<span class=\"fs\" role=\"note\" hidden>${x.st==='retired'?'ENS has replaced this contract, or no registry points to it.':x.st==='published'?'ENS publishes this code in an npm package. The check found no ENS use.':'This code is not live yet. ENS plans to release it.'}</span></span>`:''}"
         "</td><td role=\"cell\"><span class=\"vh\">Exposure: </span>")
s = s.replace(_old, _chip, 1)
assert s.count('</head>') == 1
s = s.replace('</head>', '<style>html #card .callout td.fc .fw.st{display:block;margin-top:.15rem}</style></head>', 1)
# ---- Justified text on every cover block (owner, 2026-12-15); Method and Verification already carry the class on an inner div ----
for _h in ('CRQC', 'Cards', 'Code', 'Exposure', 'Update path', 'Gate'):
    _t = '<section><h2>%s</h2>' % _h
    assert s.count(_t) == 1, (_h, s.count(_t))
    s = s.replace(_t, '<section class="jm"><h2>%s</h2>' % _h, 1)
# ---- Stage 4 (owner, decision 142, 2026-12-15): the code block of each finding, quoted from the pinned commit (data/code-blocks-rendered.json) ----
# ---- Stage 5 (owner, decision 150, 2026-12-17): the one unfreeze. Card-text fixes, patched per card (data/text-fixes-2026-12-17.json) ----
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
# ---- Stage 6 (owner, 2026-12-17): the second unfreeze. 7 card-text fields replaced whole (data/text-fixes2-2026-12-17.json) ----
for _f in json.load(open('data/text-fixes2-2026-12-17.json')):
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
# ---- Stage 7 (owner, 2026-12-17): the third unfreeze. 20 card-text fields replaced whole, by card key and field name only (data/text-fixes3-2026-12-17.json) ----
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
# ---- Stage 8 (owner, 2026-12-17): the fourth unfreeze. File links into git submodules of contracts-v2 point at the upstream repository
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
# ---- Stage 10 (owner, 2026-12-17): the fifth unfreeze. The 4 held B6-T1 fields replaced whole, by card key and field name only (data/text-fixes5-2026-12-17.json) ----
for _f in json.load(open('data/text-fixes5-2026-12-17.json')):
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
# Scoped review, 2026-12-18: presentation only; canonical unassessed records stay unassessed.
_review = json.load(open('data/presentation-2026-12-18.json'))
for _name, _new in _review['website_text'].items():
    _a, _b = _span(s, _name, 'F4-T7')
    s = s[:_a] + json.dumps(_new) + s[_b:]
_a, _b = _span(s, 'CODE', _review['hca']['target_card'])
_c = json.loads(s[_a:_b]); _c['findings'] = [_review['hca']['finding']]
s = s[:_a] + json.dumps(_c) + s[_b:]
_m = re.search(r'\bCODE=\{', s)
_all_code, _end = json.JSONDecoder().raw_decode(s, _m.start() + len('CODE='))
assert _review['hca']['source_card'] in _all_code
del _all_code[_review['hca']['source_card']]
s = s[:_m.start() + len('CODE=')] + json.dumps(_all_code) + s[_end:]
# Add the presentation finding under Function, matching the approved preview.
_old = "</p>${note?`<aside"
_new = "</p>${f==='code' && code?.findings ? code.findings.map(x=>`<p><a href=\"${esc(x.href)}\" target=\"_blank\" rel=\"noopener noreferrer\">${esc(x.label)}</a>. ${fmt(x.text)}</p>`).join(''):''}${note?`<aside"
assert s.count(_old) == 1
s = s.replace(_old, _new, 1)
_intro = '<div class="vsteps jm"><p class="about">The ENS Post-Quantum Atlas organizes 3,837 findings across 117 cards, six protocol layers and 25 components. Each card describes the cryptographic exposure of a contract, library or service and identifies its migration paths and dependencies.</p><p class="about">For the audit’s scope, methodology and verification process, see <a href="#report-scope-method" style="text-decoration:underline;text-underline-offset:.16em">Scope and methodology</a>.</p></div>'
_pat = r'<section><h2>Method</h2>.*?</div></section><section><h2>Verification</h2>.*?</div></section>'
assert len(re.findall(_pat, s, re.S)) == 1
s = re.sub(_pat, lambda _: _intro, s, count=1, flags=re.S)
# Stable machine-readable totals replace the report's dependence on cover prose.
_yes = [r for r in V3 if r['needs_new_crypto'] == 'yes']
_summary = {'in_scope': sum(r['needs_new_crypto'] != 'out-of-scope' for r in V3), 'need': len(_yes),
            'local': sum(EXPO.get(r['id']) == 'local' for r in _yes), 'inherited': sum(EXPO.get(r['id']) == 'inherited' for r in _yes),
            'today': sum(any(v.get('waits_on') == 'nobody' for v in r['sets']) for r in _yes),
            'unassessed': sum(r['needs_new_crypto'] == 'unassessed' for r in V3), 'repos': 31, 'commits': 42, 'block': 26550814}
s = s.replace('</head>', '<script type="application/json" id="audit-summary">' + json.dumps(_summary, sort_keys=True) + '</script></head>', 1)

import code_blocks
s = code_blocks.inject(s)
open('card-v3.html', 'w').write(s)
print('stage 4 done: code blocks added')
