# Final update_path per finding (owner approved 2026-12-13, first-principles rule):
# hash-only cards -> none-needed; CRQC-broken cards -> Codex r3 value, DNSSEC anchors/RSA helper -> upstream;
# each upstream value names the first step outside ENS.
import json, re
M = {json.loads(l)['id']: json.loads(l) for l in open('../ens-pq-audit/results/update-path/codex-pass-r3.jsonl')}
A = {json.loads(l)['id']: json.loads(l) for l in open('data/assigned.jsonl')}
C = json.load(open('data/cards.json'))['cards']
CRQ = {k for k, v in C.items() if not (v['q'].startswith('Barely') or v['q'].startswith('It is not'))}
L2 = [('linea', 'Linea'), ('scroll', 'Scroll'), ('zksync', 'zkSync'), ('arbitrum', 'Arbitrum'), ('starknet', 'Starknet'), ('taiko', 'Taiko'), ('optimism', 'OP Stack'), ('/op/', 'OP Stack'), ('opfault', 'OP Stack'), ('opverifier', 'OP Stack'), ('base', 'Base')]
def step(a, m):
    t = ' '.join(str(x or '') for x in (a['repo'], a['path'], a.get('symbol'), a.get('alg'), m.get('note'))).lower()
    if m.get('rule') == 0: return 'Ethereum adds post-quantum accounts'
    if 'dnssec' in t or 'dnskey' in t or ' ds ' in t or 'rrsig' in t or 'rsasha' in t:
        if 'anchor' in t or 'root ds' in t or 'ksk' in t or '20326' in t: return 'the DNS root signs with a post-quantum key'
        return 'the IETF defines a post-quantum DNSSEC algorithm'
    if ('eip-4844' in t or 'kzg' in t) and 'no local kzg' not in t: return 'Ethereum adds post-quantum blob commitments'
    if 'web push' in t or 'vapid' in t or 'p256dh' in t or 'ispushpublickey' in t or ('push' in t and 'p-256' in t): return 'the Web Push standard moves to post-quantum keys'
    if 'rollup contract' in t:
        for k, n in L2:
            if k in t: return f'{n} moves to a post-quantum proof system'
    if 'bn254' in t or 'groth' in t or 'plonk' in t or 'kzg' in t or 'proof system' in t or 'snark' in t:
        for k, n in L2:
            if k in t: return f'{n} moves to a post-quantum proof system'
        return 'the L2 moves to a post-quantum proof system'
    if any(k in t for k in ('ecrecover', 'ecdsa', 'secp256k1', 'eip-712', 'eip712', '1271', 'signature', 'sign', 'p-256', 'webauthn', 'ed25519')):
        return 'Ethereum adds post-quantum signature checks'
    for k, n in L2:
        if k in t: return f'{n} moves to a post-quantum proof system'
    return None
out, miss = [], []
for i, m in M.items():
    a = A.get(i)
    if not a: continue
    key = f"{a['component']}-{a['ctype']}"
    up = m.get('update_path')
    al = ' '.join(str(x or '') for x in (a.get('alg'), a.get('symbol'))).lower()
    SIG = ('ecdsa', 'secp256k1', 'ecrecover', 'signature', 'sign', 'rsa', 'p-256', 'p256', 'ed25519', 'ed448', 'bn254', 'pairing', 'groth', 'plonk', 'kzg', 'dnskey', 'dnssec', 'webauthn', 'x25519', 'ecdh', 'tls', 'jwt', 'eoa', 'account', 'owner', 'key')
    HASHONLY = not any(k in al for k in SIG)
    if key not in CRQ or HASHONLY: up, fs = 'none-needed', None
    else:
        t = ' '.join(str(x or '') for x in (a.get('path'), a.get('alg'))).lower()
        # Owner, 2026-12-13: IANA assigned DNSSEC algorithm 18 (draft-westerbaan-dnssec-mldsa) and a verifier
        # works on Sepolia, so the DAO can add it today. Only the root trust anchors wait on the DNS root.
        if 'dnssec-oracle' in t and up in ('dao-swappable', 'operator-config') and ('anchor' in t or 'ds rr' in t): up = 'upstream'
        fs = step(a, m) if up == 'upstream' else None
        if fs == 'the IETF defines a post-quantum DNSSEC algorithm': up, fs = 'dao-swappable', None
        if up == 'upstream' and not fs:
            if 'keccak' in (a.get('alg') or '').lower(): up = 'none-needed'
            else: fs = 'Ethereum adds post-quantum signature checks'
            miss.append(i)
    out.append({'id': i, 'update_path': up, 'first_step': fs, 'exposure': m.get('exposure')})
# Frozen findings outside the Codex pass keep their frozen value (owner-approved records).
have = {r['id'] for r in out}
for l in open('/Users/oakgroup/Desktop/enspq-site/council-export/findings-for-council.jsonl'):
    r = json.loads(l); i = r['id']
    v = ((r.get('upgrade_path') or {}).get('audit_path') or {}).get('value')
    a = A.get(i)
    if i in have or not a or not v or v == 'not recorded': continue
    key = f"{a['component']}-{a['ctype']}"
    out.append({'id': i, 'update_path': v if key in CRQ else 'none-needed', 'first_step': None, 'exposure': None, 'source': 'frozen'})
# Can ENS start today (Codex pass, 2026-12-13): yes/no, what it waits on, one-sentence reason.
import glob
T = {json.loads(l)['id']: json.loads(l) for f in glob.glob('../update-path-check/today/*.jsonl') for l in open(f)}
for r in out:
    t = T.get(r['id'])
    if t: r['today'], r['waits_on'], r['today_why'] = t['today'], t['waits_on'], t['why']
    if t and (t['waits_on'] == 'the IETF' or (r['update_path'] == 'dao-swappable' and t['today'] == 'no')):
        r['today'], r['waits_on'], r['today_why'] = 'yes', None, 'The ENS DAO can add a verifier for DNSSEC algorithm 18, which IANA has assigned.'
# Role pass (Codex, 2026-12-13), owner rule: a role ENS holds = yes (move it to a smart wallet with a
# replaceable verifier); a user's wallet = no, waits on Ethereum. Applies only where the item rests on an
# Ethereum account, not where it waits on another outside step (signature checks, blobs, an L2, Web Push, DNS root).
ROLE = {json.loads(l)['id']: json.loads(l) for f in glob.glob('../update-path-check/role/g*.jsonl') for l in open(f) if l.strip()}
role_applied = 0
for r in out:
    x = ROLE.get(r['id'])
    if not x or r['update_path'] in ('none-needed', None): continue
    if r['first_step'] not in (None, 'Ethereum adds post-quantum accounts'): continue
    r['today'], r['waits_on'], r['today_why'], r['holder'] = x['today'], x['waits_on'], x['why'], x['holder']
    role_applied += 1
print('role pass applied:', role_applied, 'of', len(ROLE))
# Hand check (coordinator, 2026-12-13, owner asked): rows that wait on an outside step but were marked yes.
# Kept yes only where ENS can do real post-quantum work now; these 15 become no.
HC = {json.loads(l)['id']: json.loads(l) for l in open('data/today-hand-check.jsonl')}
for r in out:
    x = HC.get(r['id'])
    if x: r['today'], r['waits_on'], r['today_why'] = x['today'], x['waits_on'], x['why']
# Label hand check (owner approved 2026-12-13): 75 findings where the council labels and the atlas disagreed
# and the atlas was wrong. 66 are hash-only sites (none needed); 9 run a curve or RSA operation.
LH = {json.loads(l)['id']: json.loads(l) for l in open('data/label-hand-check.jsonl')}
for r in out:
    x = LH.get(r['id'])
    if x:
        r['update_path'], r['first_step'], r['today'], r['waits_on'], r['today_why'] = x['update_path'], x['first_step'], x['today'], x['waits_on'], x['why']
        r['source'] = 'label-hand-check'
# Findings on the catch-all "other" card were never sent to the Codex pass (owner OK 2026-12-13).
# All 140 are hash-only (selectors, checksums, labelhashes, interface IDs): none needed by the hash rule.
have = {r['id'] for r in out}
for i, a in A.items():
    if i not in have:
        out.append({'id': i, 'update_path': 'none-needed', 'first_step': None, 'exposure': None, 'source': 'hash-rule-other-card'})
# TLS hosts with hybrid key exchange (owner ruling 2026-12-13): the key exchange is post-quantum, but every
# certificate is classical (P-256), so authentication waits on browsers and certificate authorities.
for r in out:
    if r['update_path'] is None and ':443:' in r['id']:
        r.update(update_path='upstream', first_step='browsers and certificate authorities move to post-quantum certificates',
                 today='no', waits_on='browsers and certificate authorities',
                 today_why='The key exchange is already post-quantum; the certificate is classical, and post-quantum certificates need browsers and certificate authorities to support them.',
                 source='tls-ruling')
# Name the two "other" waits (2026-12-13).
for r in out:
    if r.get('today') == 'no' and r.get('waits_on') == 'other':
        w = r.get('today_why') or ''
        r['waits_on'] = 'Rhinestone' if 'outside service' in w else ('Optimism, Arbitrum, Base, Linea and Scroll' if 'L2' in w else 'other')
with open('data/update-path-final.jsonl', 'w') as f:
    for r in out: f.write(json.dumps(r) + '\n')
import collections
print(len(out), collections.Counter(r['update_path'] for r in out))
print(collections.Counter(r['first_step'] for r in out if r['first_step']))
print('upstream with no first step:', len(miss))
for i in miss[:15]: print('  ', A[i]['repo'], A[i]['path'][:60], '|', (A[i]['alg'] or '')[:80])
