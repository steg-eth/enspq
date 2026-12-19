"""Second red team (2026-12-14): write the v3x data files from v3v. Reads v3v/v3w, writes only v3x files.
Changes (decisions 68-70):
  1. contracts-v2 contracts/script/uploadCoverage.ts line 32 (two commits): out of scope (owner tie-break).
  2. DNSRegistrar.proveAndClaimWithResolver (three commits): exposure local -> inherited (both judges).
  3. Four hash cards (A5-T5, C2-T5, D1-T5, F3-T5): the halving sentence is limited to a search for an input (both judges).
  4. Card B6-T6 removed (owner): its last finding (uploadCoverage.ts line 28, first commit) is out of scope.
  5. New cards F1-T0 (rasterize) and E1-T4 (three signing findings from E1-T7), owner 2026-12-14 (decision 70).
Also writes data/assigned-v3x.jsonl and data/claims-v3x.json (new files; the old ones are not changed).
"""
import json, collections, copy
V = [json.loads(l) for l in open('data/update-path-v3v.jsonl')]
E = json.load(open('data/exposure-v3v.json'))
C = json.load(open('data/cards-v3w.json'))

OUT = {'contracts-v2@48b3e2d39513b9dd32ef1850877a29009bc807b9:contracts/script/uploadCoverage.ts:32:other',
       'contracts-v2@68471ab593858708ba8af390914816972316dea7:contracts/script/uploadCoverage.ts:32:other'}
n = 0
for r in V:
    if r['id'] in OUT:
        assert r['needs_new_crypto'] == 'yes'
        r['needs_new_crypto'] = 'out-of-scope'; r['sets'] = []; r['why'] = None; r['source'] = 'redteam2'; n += 1
assert n == 2
for i in OUT: E.pop(i)
B66 = 'contracts-v2@48b3e2d39513b9dd32ef1850877a29009bc807b9:contracts/script/uploadCoverage.ts:28:trust-anchor'
for r in V:
    if r['id'] == B66:
        assert r['needs_new_crypto'] == 'no'
        r['needs_new_crypto'] = 'out-of-scope'; r['sets'] = []; r['why'] = None; r['source'] = 'redteam2'

PC = [i for i in E if ':DNSRegistrar.sol:DNSRegistrar.proveAndClaimWithResolver(' in i.replace('contracts/dnsregistrar/', '')]
assert len(PC) == 3, PC
for i in PC:
    assert E[i] == 'local'; E[i] = 'inherited'

OLD = "These proofs rest only on hash functions, and a quantum computer only halves a hash's strength."
NEW = "These proofs rest only on hash functions, and a quantum computer only halves a hash's strength against a search for an input."
for k in ('A5-T5', 'C2-T5', 'D1-T5', 'F3-T5'):
    assert OLD in C['cards'][k]['q']; C['cards'][k]['q'] = C['cards'][k]['q'].replace(OLD, NEW)

# ---- cards: move findings, new cards, remove B6-T6 ----
RAST = 'ens-metadata-service@2ba1baa37ac68c7c1f075704134889886f462c20:src/service/rasterize.ts:rasterize:other'
E1M = ['apps-monorepo@74fc733646c839046bd753dc1d0064f11a4bd4e6:apps/manager/src/lib/smart-account/issueRhinestoneAccessToken.ts:mintAccessToken:offchain-signer',
       'apps-monorepo@74fc733646c839046bd753dc1d0064f11a4bd4e6:workers/api-worker/src/services/auth/index.ts:182:ecrecover',
       'apps-monorepo@74fc733646c839046bd753dc1d0064f11a4bd4e6:workers/api-worker/src/services/delivery/push.ts:125:offchain-signer']
MOVE = {RAST: 'T0', **{i: 'T4' for i in E1M}}
A = [json.loads(l) for l in open('data/assigned.jsonl')]
for r in A:
    if r['id'] in MOVE:
        assert r['ctype'] == 'T7'; r['ctype'] = MOVE[r['id']]
assert sum(1 for r in A if r['id'] in MOVE) == 4
with open('data/assigned-v3x.jsonl', 'w') as f:
    for r in A: f.write(json.dumps(r) + '\n')
CL = json.load(open('data/claims.json'))
CL = [c for c in CL if c['claim'] != 'B6-T6']
def top(ids):
    cnt = collections.Counter(i.split(':')[1].split('/')[-1] for i in ids)
    return [[k, v] for k, v in cnt.most_common(6)]
for c in list(CL):
    if c['claim'] in ('E1-T7', 'F1-T7'):
        gone = set(MOVE)
        c['ids'] = [i for i in c['ids'] if i not in gone]; c['n'] = len(c['ids']); c['top_files'] = top(c['ids'])
base = {c['claim']: c for c in CL}
def newclaim(src, key, ty, tname, ids):
    c = copy.deepcopy(base[src]); c.update({'claim': key, 'type': ty, 'type_name': tname, 'ids': ids, 'n': len(ids), 'top_files': top(ids), 'frozen': 0, 'stageF': len(ids), 'sha1': 0}); return c
CL.append(newclaim('F1-T7', 'F1-T0', 'T0', 'Not yet classified', [RAST]))
CL.append(newclaim('E1-T7', 'E1-T4', 'T4', 'Signatures made or checked by app servers', E1M))
json.dump(CL, open('data/claims-v3x.json', 'w'))
C['cards'].pop('B6-T6')
C['cards']['F1-T0'] = {
 't': 'The image renderer trusts a Google-signed token',
 'code': 'The metadata service calls a private image-rendering service. It sends an identity token that Google Cloud signs, and the private service accepts the call on that signature.',
 'q': 'Google signs the token, and the code does not set the signature type. It may be RSA or elliptic-curve, both of which a quantum computer could break.',
 'brk': 'Someone could forge a token that the private service accepts.',
 'now': 'No source says RSA or elliptic-curve signatures are broken.',
 'do': 'Call the private rendering service as if you were the metadata service.',
 'lim': 'ENS waits on Google Cloud to change how it signs these tokens.',
 'title': 'Name image and data services: The image renderer trusts a Google-signed token'}
C['cards']['E1-T4'] = {
 't': 'The app servers sign tokens and check sign-in signatures',
 'code': "App servers sign an access token for Rhinestone and the app's identity for web-push messages, both with ES256 (P-256). They also check a user's wallet signature at sign-in (SIWE).",
 'q': 'ES256 is a P-256 elliptic-curve signature, and wallets sign with secp256k1. A large enough quantum computer could work out the private key from the public key.',
 'brk': 'Someone could forge a Rhinestone access token or a web-push sender identity, or sign in as a wallet whose public key is visible.',
 'now': 'No source says P-256 or secp256k1 is broken. The NSA does not approve either for U.S. national security systems.',
 'do': 'Call Rhinestone as the project, send web-push messages as the app, or sign in as an exposed wallet.',
 'lim': 'ENS can ship a new signature type in its apps. Rhinestone and the Web Push standard must accept it first, and the sign-in check waits on user wallets.',
 'title': 'ENS apps: The app servers sign tokens and check sign-in signatures'}

with open('data/update-path-v3x.jsonl', 'w') as f:
    for r in V: f.write(json.dumps(r) + '\n')
json.dump(E, open('data/exposure-v3x.json', 'w'))
json.dump(C, open('data/cards-v3x.json', 'w'), ensure_ascii=False)
print('written: v3x update-path, exposure, cards;', len(E), 'exposure entries')
