#!/usr/bin/env python3
"""Card reading page, forum style, with a folded protocol map on the left. LOCAL ONLY. Output: card.html"""
import json, collections
cl = json.load(open('data/claims.json')); CD = json.loads(open('data/cards.json').read().replace('6 December 2026', 'December 6, 2026')); CARDS, GROUP = CD['cards'], CD['group']
LAYER = {c['layer']: c['layer_name'] for c in cl}
comp = collections.defaultdict(list)
for c in cl: comp[c['component']].append((c['type'] == 'T8' or CARDS[c['claim']]['q'].startswith('Barely'), -c['n'], c['claim']))
comp['C2'].append((False, 1, 'C2-BN254'))  # gap card, after the C2 non-hash cards
for k in comp: comp[k] = [x[2] for x in sorted(comp[k])]
def short(k):
    g = GROUP[k]
    return g[6].upper() + g[7:] if k.startswith('B') and g.startswith('ENSv2 ') else g
NAV = [{'id': l, 'name': LAYER[l], 'comps': [{'id': k, 'name': short(k), 'cards': comp[k]} for k in sorted(comp) if k[0] == l]} for l in sorted(LAYER)]
K1Q = "Ordinary Ethereum wallets sign with secp256k1, a type of elliptic-curve signature. A large enough quantum computer could work out a wallet's private key from its public key."
NOTES = {K1Q: 'The Ethereum Foundation\u2019s target for quantum-resistant transactions on Mainnet is the first half of 2027, which it calls \u201ca target, not a fixed date.\u201d Its plan lets an existing account keep its address and switch how it is secured, through the wallet it already uses. Source: <a href="https://ethereum.org/roadmap/security/quantum-resistance/">ethereum.org, Post-quantum cryptography on Ethereum</a>; <a href="https://pq.ethereum.org/">pq.ethereum.org</a>.'}
# Code callout: per card, a table of file + audited version -> update_path (from the frozen records, read only).
SHOW_CODE = {'A1-T2', 'A6-T6'}
UP = {}
for l in open('/Users/oakgroup/Desktop/enspq-site/council-export/findings-for-council.jsonl'):
    r = json.loads(l); v = ((r.get('upgrade_path') or {}).get('audit_path') or {}).get('value')
    if v and v != 'not recorded': UP[r['id']] = v
# Final values (owner approved 2026-12-13) override the frozen ones; upstream carries its first outside step.
for l in open('data/update-path-final.jsonl'):
    r = json.loads(l)
    if r['update_path']: UP[r['id']] = r['update_path'] + ('|' + r['first_step'] if r.get('first_step') else '')
# Can ENS start today (Codex pass, 2026-12-13): finding id -> 'yes' / 'no'.
TODAY = {}
for l in open('data/update-path-final.jsonl'):
    r = json.loads(l)
    if r.get('today'): TODAY[r['id']] = r['today']
rows = [json.loads(l) for l in open('data/assigned.jsonl')]
DATES = json.load(open('data/commit-dates.json'))
import os
LIVE = collections.defaultdict(set)  # (repo, commit) -> directories of live deployed sources
for l in open('/Users/oakgroup/Desktop/ens-pq-audit/ens-pq-audit/scope/h1/deployed-scope.jsonl'):
    d = json.loads(l)
    if d.get('status') == 'live':
        for sp in d.get('source_paths') or []: LIVE[(d['repo'], d['commit'])].add(os.path.dirname(sp))
# Archived repos: keep only files whose code is still used (a live deployment is recorded); owner rule 2026-12-12.
ARCHIVED = {'ensdomains/ens': {'contracts/ENS.lll', 'contracts/ENSRegistry.sol'}}
CODE = {}
for key in CARDS:
    if key == 'C2-BN254': continue
    cid, ty = key.split('-')
    per = collections.defaultdict(lambda: collections.defaultdict(set))  # (repo, path) -> sha -> values
    tdy = collections.defaultdict(set)  # (repo, path, sha) -> today answers
    for r in rows:
        if r['component'] != cid or r['ctype'] != ty or '@' not in r['id']: continue
        short, sha = r['id'].split(':')[0].split('@')
        full = r['repo'] if '/' in (r['repo'] or '') else 'ensdomains/' + short
        if full in ARCHIVED and r['path'] not in ARCHIVED[full]: continue
        vals = per[(full, r['path'])][sha]
        if r['id'] in UP: vals.add(UP[r['id']])
        if r['id'] in TODAY: tdy[(full, r['path'], sha)].add(TODAY[r['id']])
    repos = collections.OrderedDict()
    for (full, path), bysha in sorted(per.items()):
        latest = max(bysha, key=lambda c: DATES.get(f'{full}@{c}') or '')
        dep = [c for c in bysha if os.path.dirname(path) in LIVE.get((full, c), ())]
        repos.setdefault(full, []).append({'path': path, 'latest': latest, 'lv': sorted(bysha[latest]),
            'td': 'yes' in tdy[(full, path, latest)], 'dep': dep[0] if dep else None, 'dv': sorted(set().union(*[bysha[c] for c in dep])) if dep else []})
    if not repos: continue
    inh = ty in ('T2', 'T3') or (ty in ('T0', 'T6') and CARDS[key]['q'] == K1Q)
    # One value per file: an inherited card is fixed by the wallet's key; 'none needed' yields to any real step.
    for rs in repos.values():
        for x in rs:
            if inh: x['lv'] = ['upstream|Ethereum adds post-quantum accounts']; x['td'] = False
            elif len(x['lv']) > 1:
                # One value per file: the step that must occur first wins (upstream first).
                ORD = ['upstream', 'dao-swappable', 'redeploy', 'operator-config', 'none-needed']
                x['lv'] = [sorted(x['lv'], key=lambda v: ORD.index(v.split('|')[0]) if v.split('|')[0] in ORD else 9)[0]]
    CODE[key] = {'expo': 'inherited' if inh else 'local', 'repos': [{'repo': k, 'rows': v, 'archived': k in ARCHIVED} for k, v in repos.items()]}
SRC = {
 'nsa': '<a href="https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF">NSA, \u201cImmediate Actions to Push Toward Post-Quantum\u201d (December 2026)</a>',
 'eth': '<a href="https://ethereum.org/roadmap/security/ai-resilience/">ethereum.org, \u201cPreparing Ethereum for advanced AI\u201d</a>',
 'bn': '<a href="https://blog.ethereum.org/en/2026/12/06/bn254-security-warning">Ethereum Foundation, \u201cA security warning about the BN254 curve\u201d (December 6, 2026)</a>'}
for v in CARDS.values():
    t = v['now']; srcs = []
    if 'ethereum.org' in t: srcs.append(SRC['eth'])
    if 'NSA' in t: srcs.append(SRC['nsa'])
    if 'BN254' in t: srcs.append(SRC['bn'])
    if srcs and t not in NOTES: NOTES[t] = 'Sources: ' + '; '.join(srcs) + '.'
# repo index: repo -> card keys
REPOCARDS = collections.defaultdict(set)
for r in json.load(open('data/claims.json')) and [json.loads(l) for l in open('data/assigned.jsonl')]:
    if '@' not in r['id']: continue
    short = r['id'].split(':')[0].split('@')[0]
    full = r['repo'] if '/' in (r['repo'] or '') else 'ensdomains/' + short
    REPOCARDS[full].add(r['component'] + '-' + r['ctype'])
REPOS = {k: sorted(v) for k, v in sorted(REPOCARDS.items())}
GLOSS = [
 ('Account or wallet', 'An Ethereum address that can send transactions. A plain wallet is controlled by one private key; a contract account, such as a multisig, follows its own rules.'),
 ('secp256k1', 'The elliptic-curve signature Ethereum wallets use today.'),
 ('RSA', 'An older signature type based on factoring large numbers. The DNS root keys use it.'),
 ('P-256', 'Another elliptic-curve signature, used by some DNS zones and websites.'),
 ('Ed25519', 'An elliptic-curve signature of the EdDSA family.'),
 ('BN254, BLS12-381', 'Pairing curves. L2 chains use BN254 to check proofs; Ethereum uses BLS12-381 for blob data.'),
 ('KZG', 'A way to commit to data and prove parts of it, built on the BLS12-381 pairing curve.'),
 ('Hash', 'A fixed-size fingerprint of data, such as Keccak-256, SHA-256 or SHA-1. A quantum computer only halves a hash\u2019s strength; SHA-1 is already weak today.'),
 ('Merkle proof', 'A proof, built only from hashes, that a piece of data is part of a larger set, such as an L2 chain\u2019s state.'),
 ('L2', 'A chain that runs on top of Ethereum, such as Base, Arbitrum, Optimism, Linea, Scroll or zkSync.'),
 ('Resolver', 'The contract that stores a name\u2019s records, such as its wallet address.'),
 ('Gateway, CCIP-Read', 'A server that answers ENS lookups from outside the blockchain. CCIP-Read is the standard that lets a contract send a lookup to one. A gateway either signs each answer or proves it.'),
 ('DNSSEC', 'The digital signatures that secure ordinary web names (DNS). ENS uses them to import web names.'),
 ('Multisig, timelock', 'A multisig needs several signers to agree. A timelock waits a set time before it carries out an action.'),
 ('Deployer account', 'The account that first set up a contract. It may or may not still control anything.'),
 ('Exposure', 'Inherited: the code trusts an account, and the breakable key is that account\u2019s wallet. In this file: the file holds or checks the cryptography itself.'),
 ('Update path', 'How a change reaches the code: upstream (Ethereum, the IETF, an L2 or the team that wrote copied code), redeploy (a new contract), DAO-swappable (the DAO replaces a part) or operator config (whoever runs a service changes a key or setting).'),
 ('Quantum computer', 'Here, a future quantum computer large enough to break today\u2019s public-key signatures. None exists yet.')]
from titles import TITLES, ABOUT
CRQC = sorted(k for k, v in CARDS.items() if not (v['q'].startswith('Barely') or v['q'].startswith('It is not')))
TXT = {k: {f: v[f] for f in ('t', 'code', 'q', 'brk', 'now', 'do', 'lim')} for k, v in CARDS.items()}
page = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>ENS protocol map</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0f1112" media="(prefers-color-scheme: dark)">
<style>
:root{color-scheme:light dark;--fg:light-dark(#1c1e1f,#e6e8e9);--muted:light-dark(#5f6669,#9aa1a4);--bg:light-dark(#fff,#0f1112)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:1rem/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;hanging-punctuation:first}
.skip{position:absolute;left:-999px}.skip:focus{left:1rem;top:1rem}
.wrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,35rem) minmax(0,1fr);align-content:center;align-items:start;min-height:100vh;padding:0 1.25rem}
nav{grid-column:1;justify-self:end;position:sticky;top:0;align-self:start;width:12rem;margin-right:3.5rem;max-height:100vh;overflow:auto;overscroll-behavior:contain;padding:3.25rem 0 3rem;font-size:.875rem;line-height:1.4}
nav a{display:block;color:var(--muted);text-decoration:none;text-wrap:balance}
nav a:hover{color:var(--fg)}
nav .layer{margin:1rem 0 .25rem}nav .layer:first-child{margin-top:0}nav .layer.open{color:var(--fg);font-weight:500}
nav .part{padding:.2rem 0 .2rem .75rem}nav .part.on{color:var(--fg);font-weight:500}
main{grid-column:2;padding:3rem 0}
h1{font-size:1.5rem;font-weight:600;line-height:1.25;margin:0 0 1.5rem;text-wrap:balance}
.meta{color:var(--muted);font-size:1rem;margin:.1rem 0 1.75rem}
section{margin:0 0 1.15rem}
section h2{display:inline;font-size:1em;font-weight:600;line-height:inherit;margin:0}
section h2::after{content:"."}
section p{display:inline;margin:0;text-wrap:pretty;overflow-wrap:break-word}
.pager{display:flex;justify-content:space-between;gap:1rem;margin-top:2.5rem;font-size:.875rem}
.pager a{color:var(--muted);text-decoration:none;max-width:48%}.pager a:hover{color:var(--fg)}.pager .next{text-align:end;margin-left:auto}
.callout{border:1px solid light-dark(#c9ced2,#3a4045);border-left:3px solid var(--fg);border-radius:6px;padding:.5rem 1rem .6rem;margin:1.75rem 0 0;background:light-dark(#f6f7f8,#16181a);font-size:.875rem;line-height:1.45;overflow-x:auto}
.callout table{width:100%;border-collapse:collapse}
.callout th,.callout td{text-align:start;padding:.3rem .75rem .3rem 0;vertical-align:top}
.callout thead th{font-weight:500;color:var(--muted);border-bottom:1px solid light-dark(#dfe3e6,#2c3033)}
.callout td+td,.callout thead th+th{white-space:nowrap}.callout .x{display:none}.callout.open .x{display:table-row}
.callout .more{margin:.6rem 0 0;padding:0;border:0;background:none;font:inherit;font-size:.8125rem;color:var(--muted);cursor:pointer;text-decoration:underline;text-decoration-thickness:from-font}.callout .more:hover{color:var(--fg)}
.callout .cap{margin:.5rem 0 0;color:var(--muted);font-size:.8125rem}
.callout .rh th{font-weight:600;padding-top:.7rem}.arch{font-weight:400;font-size:.75rem;color:var(--muted);border:1px solid currentColor;border-radius:3px;padding:0 .3rem;margin-left:.4rem}
.callout td:last-child,.callout th:last-child{padding-right:0}
.callout a{color:inherit;text-decoration:none}.callout td a{color:var(--muted)}
.callout a:hover{color:var(--fg);text-decoration:underline;text-decoration-thickness:from-font;text-underline-offset:.2em}
.callout code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.92em;overflow-wrap:anywhere}
.gl dt{font-weight:600;margin-top:1rem}.gl dd{margin:.15rem 0 0}
.ab{margin-bottom:.4rem!important}.about{margin:0 0 1.5rem;color:var(--muted)}
.dot{display:inline-block;width:.42rem;height:.42rem;border-radius:50%;background:#c2410c;margin-right:.45rem;vertical-align:.1em}nav a.card .dot{margin-left:-.87rem}
.crqc{margin:-1rem 0 1.5rem;font-size:.875rem;font-weight:500;color:#c2410c}
.lead{margin:-1rem 0 1.5rem;color:var(--muted)}.lead a{color:inherit}
.rl{list-style:none;padding:0;margin:0}.rl li{margin:0 0 .9rem}.rl a{color:var(--fg);text-decoration:none}.rl a:hover{text-decoration:underline;text-decoration-thickness:from-font}.rl span{display:block;font-size:.875rem;color:var(--muted)}
nav .sep{margin-top:1.75rem}
nav a.card{display:block;padding:.2rem 0 .2rem 1.5rem;font-size:.8125rem;line-height:1.35;color:var(--muted);text-decoration:none}nav a.card.on{color:var(--fg);font-weight:500}nav a.card:hover{color:var(--fg)}
.ref{font-size:.7em;line-height:0;margin-left:.1em;color:var(--muted)}
section{position:relative}
.sn{display:block;font-size:.8125rem;line-height:1.5;color:var(--muted);margin:.6rem 0 0;padding-left:.9rem;border-left:2px solid light-dark(#d5d9dc,#33383c)}
.sn sup{font-size:.75em}.sn a{color:inherit;text-underline-offset:2px}
@media (min-width:1320px){.sn{position:absolute;left:calc(100% + 3.5rem);top:0;width:13rem;margin:0;padding-left:0;border-left:0}}
a:focus-visible{outline:2px solid var(--fg);outline-offset:2px}
.srch{margin:0 0 1.25rem}.srch input{width:100%;font:inherit;font-size:.875rem;padding:.4rem .55rem;border:1px solid light-dark(#c9ced2,#3a4045);border-radius:6px;background:var(--bg);color:var(--fg)}.srch input:focus-visible{outline:2px solid var(--fg);outline-offset:1px}
.res a{display:block;padding:.35rem 0;color:var(--fg);text-decoration:none}.res a:hover b,.res a:focus-visible b{text-decoration:underline;text-decoration-thickness:from-font}.res b{font-weight:500}.res code{display:block;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.75rem;color:var(--muted);overflow-wrap:anywhere}.res .none{color:var(--muted)}.res span{display:block;font-size:.75rem;color:var(--muted)}
.callout tr.hit td{background:light-dark(#fdf0c4,#3a3216)}
.mtog{display:none}
@media (max-width:600px){.callout thead{display:none}.callout tr[data-p],.callout.open tr.x[data-p]{display:flex;flex-wrap:wrap;column-gap:1rem;padding:.35rem 0}.callout:not(.open) tr.x{display:none}.callout tr[data-p] td{padding:0}.callout tr[data-p] td:first-child{flex:0 0 100%}.callout tr.hit{background:light-dark(#fdf0c4,#3a3216)}.callout tr.hit td{background:none}.callout tr[data-p] td+td{font-size:.8125rem;color:var(--muted)}.callout tr[data-p] td:nth-child(2)::before{content:"Exposure: "}.callout tr[data-p] td:nth-child(3)::before{content:"Update path: "}.callout code{overflow-wrap:anywhere}}
@media (max-width:900px){.srch input{font-size:1rem}.mtog{display:block;width:100%;text-align:start;font:inherit;font-size:.875rem;padding:.45rem 0;border:0;border-bottom:1px solid light-dark(#dfe3e6,#2c3033);background:none;color:var(--fg);cursor:pointer}.mtog::after{content:" ▾";color:var(--muted)}nav.open .mtog::after{content:" ▴"}nav:not(.open):not(.searching) #tree{display:none}#tree{padding-top:.75rem}}
@media (max-width:900px){.wrap{grid-template-columns:minmax(0,35rem);justify-content:center;align-items:start;min-height:0}nav,main{grid-column:1}nav{position:static;justify-self:start;width:auto;margin:0;max-height:none;padding:2rem 0 0}main{padding-top:1.5rem}}
</style></head><body><a class="skip" href="#main">Skip to the card</a>
<div class="wrap"><nav id="nav" aria-label="Protocol map"><div class="srch" role="search"><input id="q" type="search" placeholder="Search files and repos" aria-label="Search files, contracts and repos" autocomplete="off" spellcheck="false"></div><button type="button" class="mtog" id="mtog" aria-expanded="false" aria-controls="tree"></button><div id="tree"></div></nav><main id="main"><article id="card"></article><div class="pager" id="pager"></div></main></div>
<script>
const NAV=__NAV__, TXT=__TXT__, NOTES=__NOTES__, TITLES=__TITLES__, CRQC=new Set(__CRQC__), ABOUT=__ABOUT__, CODE=__CODE__, REPOS=__REPOS__, GLOSS=__GLOSS__;
const H=[['code','Function'],['q','Quantum exposure'],['brk','Failure mode'],['now','Classical exposure'],['do','Attack surface'],['lim','Boundaries']];
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const fmt=t=>esc(t).replace(/'/g,'’').replace(/ (A|a) /g,' $1 ');
const ORDER=[];NAV.forEach(l=>l.comps.forEach(c=>c.cards.forEach(k=>ORDER.push({k,l,c}))));
function navHTML(lid,cid,view,kid){return NAV.map(L=>`<a class="layer${L.id===lid?' open':''}" href="#${L.comps[0].cards[0]}">${esc(L.name)}</a>${L.id!==lid?'':L.comps.map(C=>`<a class="part${C.id===cid?' on':''}" href="#${C.cards[0]}"${C.id===cid?' aria-current="page"':''}>${esc(C.name)}</a>${C.id!==cid?'':C.cards.map(k=>`<a class="card${k===kid?' on':''}" href="#${k}"${k===kid?' aria-current="true"':''}>${CRQC.has(k)?'<span class="dot" title="Broken by a CRQC"></span>':''}${esc(TITLES[k]||TXT[k].t)}</a>`).join('')}`).join('')}`).join('')
}
const firstSentence=t=>(t.match(/^.*?[.!?](\s|$)/)||[t])[0].trim();
function page(view,arg){document.getElementById('pager').innerHTML='';

const repo=arg||Object.keys(REPOS)[0];document.getElementById('tree').innerHTML=navHTML(null,repo,'repos');
const ks=REPOS[repo]||[];const items=ORDER.filter(o=>ks.includes(o.k));
document.getElementById('card').innerHTML=`<h1>${esc(repo)}</h1><p class="lead"><a href="https://github.com/${repo}">github.com/${esc(repo)}</a></p><ul class="rl">${items.map(o=>`<li><a href="#${o.k}"><span>${esc(o.c.name)}</span> ${fmt(firstSentence(TXT[o.k].code))}</a></li>`).join('')}</ul>`;document.title=repo;window.scrollTo(0,0)}
function show(k,f){
let i=ORDER.findIndex(o=>o.k===k);if(i<0)i=0;const {l,c}=ORDER[i],t=TXT[ORDER[i].k];
if(!Q.value.trim())document.getElementById('tree').innerHTML=navHTML(l.id,c.id,null,ORDER[i].k);document.getElementById('mtog').textContent=`${l.name} › ${c.name}`;closeMap();
const code=CODE[ORDER[i].k];
const LBL={'redeploy':'redeploy','dao-swappable':'DAO-swappable','operator-config':'operator config','upstream':'upstream','none-needed':'none needed'};
const vs=v=>v.length?v.map(x=>LBL[x]||esc(x)).join(', '):'—';
let seen=0;const LIM=10,total=code?code.repos.reduce((n,r)=>n+r.rows.length,0):0;
const callout=code?`<aside class="callout" aria-label="Code"><table><thead><tr><th>File</th><th>Exposure</th><th>Update path</th></tr></thead>${code.repos.map(r=>{const hid=seen>=LIM;const head=`<tr class="rh${hid?' x':''}"><th colspan="3" scope="rowgroup"><a href="https://github.com/${r.repo}">${esc(r.repo)}</a>${r.archived?' <span class="arch">archived</span>':''}</th></tr>`;return `<tbody>${head}${r.rows.map(x=>{const h=seen++>=LIM;return `<tr data-p="${esc(r.repo+'/'+x.path)}"${h?' class="x"':''}><td><a href="https://github.com/${r.repo}/blob/${x.latest}/${x.path}" title="${esc(x.path)}"><code>${esc(x.path)}</code></a></td><td>${code.expo}</td><td>${vs(x.lv)}</td></tr>`}).join('')}</tbody>`}).join('')}</table>${total>LIM?`<button type="button" class="more" aria-expanded="false" onclick="const a=this.closest('.callout');const o=a.classList.toggle('open');this.setAttribute('aria-expanded',o);this.textContent=o?'Show fewer files':'Show ${total-LIM} more files'">Show ${total-LIM} more files</button>`:''}</aside>`:'';
document.getElementById('card').innerHTML=`<h1${ABOUT[ORDER[i].k]?' class="ab"':''}>${esc(TITLES[ORDER[i].k]||t.t)}</h1>${ABOUT[ORDER[i].k]?`<p class="about">${fmt(ABOUT[ORDER[i].k])}</p>`:''}${CRQC.has(ORDER[i].k)?'<p class="crqc"><span class="dot" aria-hidden="true"></span>Broken by a CRQC.</p>':''}${(()=>{let n=0;return H.map(([f,h])=>{const note=NOTES[t[f]];if(note)n++;return `<section><h2>${h}</h2> <p>${fmt(t[f])}${note?`<sup class="ref">${n}</sup>`:''}</p>${note?`<aside class="sn"><sup>${n}</sup> ${note}</aside>`:''}</section>`}).join('')})()}${callout}`;
const p=ORDER[i-1],n=ORDER[i+1];
document.getElementById('pager').innerHTML=(p?`<a class="prev" href="#${p.k}">← Previous</a>`:'')+(n?`<a class="next" href="#${n.k}">Next →</a>`:'');
document.title=`${TITLES[ORDER[i].k]||t.t} – ${c.name}`;window.scrollTo(0,0);stack();
if(f){const tr=[...document.querySelectorAll('.callout tr[data-p]')].find(r=>r.dataset.p===f);if(tr){if(tr.classList.contains('x')){const a=tr.closest('.callout'),b=a.querySelector('.more');a.classList.add('open');if(b){b.setAttribute('aria-expanded','true');b.textContent='Show fewer files'}}tr.classList.add('hit');tr.scrollIntoView({block:'center'})}}}
function stack(){const ns=[...document.querySelectorAll('.sn')];ns.forEach(n=>n.style.top='');if(!matchMedia('(min-width:1320px)').matches)return;let floor=-Infinity;ns.forEach(n=>{const r=n.getBoundingClientRect(),sec=n.parentElement.getBoundingClientRect();let top=r.top;if(top<floor+12){n.style.top=(floor+12-sec.top)+'px';top=floor+12}floor=top+r.height})}
addEventListener('resize',stack);
const route=()=>{const h=decodeURIComponent(location.hash.slice(1)),j=h.indexOf('~');j<0?show(h):show(h.slice(0,j),h.slice(j+1))};
const Q=document.getElementById('q'),NAVEL=document.getElementById('nav');
function closeMap(){NAVEL.classList.remove('open');document.getElementById('mtog').setAttribute('aria-expanded','false')}
document.getElementById('mtog').addEventListener('click',()=>{const o=NAVEL.classList.toggle('open');document.getElementById('mtog').setAttribute('aria-expanded',o)});
const IDX=[];ORDER.forEach(({k,c,l})=>{const ti=TITLES[k]||TXT[k].t;IDX.push({k,ti,part:c.name,s:(ti+' '+(ABOUT[k]||'')+' '+c.name).toLowerCase()});const cd=CODE[k];if(cd)cd.repos.forEach(r=>r.rows.forEach(x=>IDX.push({k,ti,f:r.repo+'/'+x.path,s:(r.repo+'/'+x.path).toLowerCase(),base:x.path.split('/').pop().toLowerCase()})))});
function search(){const v=Q.value.trim().toLowerCase();if(!v){NAVEL.classList.remove('searching');route();return}NAVEL.classList.add('searching');const w=v.split(/\s+/);
const hits=IDX.filter(e=>w.every(t=>e.s.includes(t))).map(e=>({e,r:e.f?(e.base.includes(w[0])?1:2):0})).sort((a,b)=>a.r-b.r);
const seen=new Set(),out=[];for(const {e} of hits){const key=e.f||e.k;if(seen.has(key))continue;seen.add(key);out.push(e);if(out.length>=40)break}
document.getElementById('tree').innerHTML=`<div class="res">${out.length?out.map(e=>e.f?`<a href="#${e.k}~${encodeURI(e.f)}"><code>${esc(e.f)}</code>${esc(e.ti)}</a>`:`<a href="#${e.k}"><b>${esc(e.ti)}</b><span>${esc(e.part)}</span></a>`).join(''):'<p class="none">No matches.</p>'}</div>`}
Q.addEventListener('input',search);
function doneMobile(){if(matchMedia('(max-width:900px)').matches){Q.value='';NAVEL.classList.remove('searching');Q.blur();setTimeout(route,0)}}
document.getElementById('tree').addEventListener('click',e=>{if(e.target.closest('.res a'))setTimeout(doneMobile,0)});
Q.addEventListener('keydown',e=>{if(e.key==='Enter'){const a=document.querySelector('#tree .res a');if(a){location.hash=a.getAttribute('href').slice(1);doneMobile()}}else if(e.key==='Escape'){Q.value='';search();Q.blur()}});
addEventListener('hashchange',route);route();
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;if(e.key==='/'&&document.activeElement!==Q){e.preventDefault();Q.focus();return}if(document.activeElement===Q)return;const a=document.querySelector(e.key==='ArrowLeft'?'.pager .prev':e.key==='ArrowRight'?'.pager .next':null);if(a){e.preventDefault();location.hash=a.getAttribute('href')}});
</script></body></html>"""
dump = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/')
open('data/card-base.html', 'w').write(page.replace('__NAV__', dump(NAV)).replace('__TXT__', dump(TXT)).replace('__NOTES__', dump(NOTES)).replace('__TITLES__', dump(TITLES)).replace('__CRQC__', dump(CRQC)).replace('__ABOUT__', dump(ABOUT)).replace('__CODE__', dump(CODE)).replace('__REPOS__', dump(REPOS)).replace('__GLOSS__', dump(GLOSS)))
print('base', sum(len(c['cards']) for l in NAV for c in l['comps']), 'cards')
# The page look lives in build_card2.py; it reads the base and writes card.html.
import runpy; runpy.run_path('build_card2.py')
