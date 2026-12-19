import json
# Prototype restyle of card.html: document look (Symbolic Software structure, estmcmxci.co Dune palette).
# Reads data/card-base.html (built by build_card.py), swaps the style block and a few render strings, writes card.html.
import re
s = open('data/card-base.html').read()

CSS = r"""
:root{color-scheme:light;
 --g0:#f4f6f7;--g1:#e9edee;--g3:#cfd6d8;--g5:#9aa3a6;--g6:#4e575a;--g8:#1c2123;--g9:#14191b;
 --red:#a03d33;--purple:#6e5883;--orange:#a35c3a;--green:#3d6652;--yellow:#8a6516;
 --edge:#7f888b;--hit:#fbefc4;--mono:ui-monospace,"SF Mono",SFMono-Regular,Menlo,monospace;
 --serif:ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;--sans:var(--serif)}
:root[data-theme=mythic]{color-scheme:dark;
 --g0:#102343;--g1:#081328;--g3:#1d3a63;--g5:#3b6799;--g6:#77b2df;--g8:#a3d6f4;--g9:#cfedfc;
 --red:#e0796d;--edge:#3b6799;--hit:#33300f;--purple:#b39bd0;--orange:#e69773;--green:#98c8a6;--yellow:#f3d68a}
*{box-sizing:border-box}
body{margin:0;background:var(--g1);color:var(--g9);font:1rem/1.6 var(--serif);-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;hanging-punctuation:first}
::selection{background:color-mix(in srgb,var(--yellow) 45%,transparent)}
.skip{position:absolute;left:-999px}.skip:focus{left:1rem;top:1rem}
.wrap{display:grid;grid-template-columns:15.5rem minmax(0,46rem);gap:1rem;justify-content:center;align-items:start;padding:1.5rem 1.25rem 4rem}
nav{position:sticky;top:1.5rem;height:calc(100vh - 3rem);overflow:auto;overscroll-behavior:contain;font-family:var(--sans);font-size:.75rem;line-height:1.35}
nav a{color:var(--g6);text-decoration:none;display:block}
nav a:hover{color:var(--g9)}
nav summary{list-style:none;display:flex;gap:.45rem;align-items:baseline;cursor:pointer;color:var(--g6);border-radius:6px}
nav summary::-webkit-details-marker{display:none}
nav summary:hover{color:var(--g9)}
.lv>summary{padding:.45rem .6rem;font-size:.9375rem;line-height:1.35}
.lv>summary.on{color:var(--g9);font-weight:500;background:color-mix(in srgb,var(--g3) 55%,var(--g0))}
.lv{margin:0 0 .1rem}.lv[open]{margin-bottom:.5rem}
.pv>summary{padding:.3rem .6rem .3rem 1.35rem;font-size:.875rem;line-height:1.35}
.pv>summary.on{color:var(--g9);font-weight:500}
.pv[open]{padding-bottom:.25rem}
nav a.card{display:block;margin-left:1.35rem;padding:.25rem 0 .25rem .7rem;border-left:2px solid var(--g3);font-size:.8125rem;line-height:1.35;color:var(--g6)}

nav a.card.on{color:var(--g9);font-weight:600}nav a.card:hover{color:var(--g9)}
nav a.card .dot{display:none}
.otp{display:none}
.otp{position:relative;margin:0 0 .75rem}
.otp-b{display:inline-flex;align-items:center;gap:.5rem;max-width:100%;border:0;background:none;font:inherit;font-size:.875rem;color:var(--g9);cursor:pointer;padding:.35rem 0}
.otp-b span{color:var(--g6)}.otp-b i{font-style:normal;color:var(--g5)}.otp-b b{font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.otp-b:hover b{text-decoration:underline;text-decoration-thickness:from-font}
.pop{display:none;position:absolute;z-index:5;left:0;right:0;top:calc(100% + .25rem);background:var(--g0);border:1px solid var(--g3);border-radius:8px;box-shadow:0 10px 30px color-mix(in srgb,var(--g9) 14%,transparent);padding:1rem 1.25rem;right:auto;min-width:18rem;max-width:100%}
.otp.open .pop{display:block}.pg{padding:0}
.pp{break-after:avoid;margin:0 0 .3rem;font-size:.6875rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--g6)}.pp:first-child{margin-top:0}
.pc{display:block;break-inside:avoid;padding:.25rem 0 .25rem .7rem;border-left:2px solid transparent;color:var(--g6);text-decoration:none;font-size:.875rem;line-height:1.35}
.pc.crqc-k{border-left-color:var(--red)}.pc.on{color:var(--g9);font-weight:600}.pc:hover{color:var(--g9)}
nav{display:flex;flex-direction:column}.top{display:flex;align-items:center;justify-content:space-between;margin:.35rem 0 1rem .6rem}.brand{display:block;color:var(--g9);width:6.5rem}.srb{display:grid;place-items:center;width:2rem;height:2rem;border:0;border-radius:4px;background:none;color:var(--g6);cursor:pointer}.srb:hover,.srb[aria-expanded=true]{color:var(--g9);background:var(--g3)}.srb:focus-visible{outline:2px solid var(--purple);outline-offset:1px}.srch[hidden]{display:none}.fs{display:block;margin-top:.3rem;font-size:.75rem;line-height:1.35;color:var(--g6);white-space:normal}.chip.c-none-needed{color:var(--g6);border-color:var(--g3)}body{background-color:var(--g1);background-image:url(data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%27%20width%3D%27220%27%20height%3D%27220%27%3E%3Cfilter%20id%3D%27n%27%3E%3CfeTurbulence%20type%3D%27fractalNoise%27%20baseFrequency%3D%27.85%27%20numOctaves%3D%273%27%20stitchTiles%3D%27stitch%27%2F%3E%3CfeColorMatrix%20values%3D%270%200%200%200%200.1%20%200%200%200%200%200.12%20%200%200%200%200%200.13%20%200%200%200%20.55%200%27%2F%3E%3C%2Ffilter%3E%3Crect%20width%3D%27100%%27%20height%3D%27100%%27%20filter%3D%27url%28%23n%29%27%20opacity%3D%27.18%27%2F%3E%3C%2Fsvg%3E);background-size:220px 220px;background-attachment:fixed}.pos{display:flex;flex-wrap:wrap;gap:3px;margin:1.75rem 0 0}.pos a{width:9px;height:9px;border-radius:1.5px;border:1px solid var(--g5);background:transparent}.pos a.q{background:color-mix(in srgb,var(--red) 55%,var(--g0));border-color:transparent}.pos a.cur{outline:1.5px solid var(--g9);outline-offset:1.5px}.pos a.q.cur{background:var(--red)}.pos a:hover{border-color:var(--g9)}.fh{display:flex;justify-content:space-between;align-items:center;gap:1rem}.ex{display:inline-flex;align-items:center;gap:.5rem}.ex .chip{letter-spacing:0;text-transform:none}#card h1:focus{outline:none}@media (min-width:80rem){.wrap{grid-template-columns:minmax(0,1fr) minmax(0,46rem) minmax(0,1fr);justify-content:stretch}.wrap>nav{grid-column:1;justify-self:end;width:15.5rem}.wrap>main{grid-column:2}}.srch input:focus-visible{outline:none;border-color:var(--g6)}.srb[aria-expanded=true]{outline:none}.intro{display:block;padding:.45rem .6rem;font-size:.9375rem;line-height:1.35;color:var(--g6);text-decoration:none;border-radius:6px}.intro:hover{color:var(--g9)}.intro.on{color:var(--g9);font-weight:500;background:color-mix(in srgb,var(--g3) 55%,var(--g0))}.brand svg{display:block;width:100%;height:auto}.srch{margin:0 0 1rem}.srch input{width:100%;font:inherit;font-family:var(--sans);font-size:.8125rem;padding:.45rem .6rem;border:1px solid var(--edge);border-radius:4px;background:var(--g0);color:var(--g9)}
.srch input::placeholder{color:var(--g6)}
.res a{display:block;padding:.4rem 0;color:var(--g9);text-decoration:none}.res b{font-weight:600}.res code{display:block;font-family:var(--mono);font-size:.6875rem;color:var(--g6);overflow-wrap:anywhere}.res span{display:block;font-size:.6875rem;color:var(--g6)}.res .none{color:var(--g6)}
.res a:hover b{text-decoration:underline}
.mtog{display:none}
main{min-width:0}

.cv b{font-weight:600;color:var(--g9)}.cv section div>p{margin:0 0 .5rem}.cv .up{margin:0}.cv .up dt{font-weight:600;color:var(--g9);margin:.6rem 0 .1rem}.cv .up dt:first-child{margin-top:0}.cv .up dd{margin:0}.cv section ul,.cv section ol{margin:0;padding-left:1.25rem}.cv section li{margin:0 0 .4rem}.cv section li:last-child{margin:0}
.cv section.lay{display:block}.lay h2{margin:.3rem 0 .6rem}.lay>div{min-width:0}
.lg{padding-left:10.75rem;display:flex;flex-wrap:wrap;align-items:center;gap:.35rem 1.25rem;margin:.6rem 0 0;padding-top:.6rem;border-top:1px dashed var(--g3);font-size:.8125rem;line-height:1.4;color:var(--g6);white-space:nowrap}.lg span{display:inline-flex;align-items:center;gap:.4rem}
.lg i{display:inline-block;width:12px;height:12px;border-radius:2px;border:1.5px solid var(--g5)}.lg i.q{background:var(--red);border-color:var(--red)}.sq a.t,.lg i.t{position:relative}.sq a.t::after,.lg i.t::after{content:"";position:absolute;inset:0;margin:auto;width:4px;height:4px;border-radius:50%;background:var(--g0)}
.cv .atlas{list-style:none;margin:0;padding:0}.cv .atlas li{margin:0}
.atlas li{display:grid;grid-template-columns:9.5rem minmax(0,1fr);align-items:center;gap:0 1.25rem;padding:.7rem 0;border-top:1px dashed var(--g3)}.atlas li:first-child{border-top:0;padding-top:.3rem}
.atlas .ln{color:var(--g8);text-decoration:none;font-weight:400;font-size:.875rem;line-height:1.35}.atlas .ln:hover{text-decoration:underline;text-decoration-thickness:from-font}
.sq{display:flex;flex-wrap:wrap;gap:4px}
.sq a{width:14px;height:14px;border-radius:2px;border:1.5px solid var(--g5);background:transparent}
.sq a.q{background:var(--red);border-color:var(--red)}
.sq a:hover,.sq a:focus-visible{outline:2px solid var(--g9);outline-offset:1px}
@media (max-width:760px){.lg{padding-left:0}.atlas li{grid-template-columns:1fr;gap:.5rem}}
.arch{font-family:var(--sans);font-weight:400;font-size:.6875rem;color:var(--g6);border:1px solid var(--g3);border-radius:3px;padding:.05rem .35rem;margin-left:.5rem;vertical-align:.1em}.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
#card{background:var(--g0);border:1px solid var(--g3);border-radius:4px;padding:clamp(1.5rem,3.2vw,2.75rem);position:relative}
main{position:relative;z-index:0}
h1{font-family:var(--sans);font-size:clamp(1.5rem,2.6vw,2rem);font-weight:600;letter-spacing:-.02em;line-height:1.12;margin:0 0 .75rem;text-wrap:balance}
.about{margin:0 0 1.5rem;color:var(--g6);font-size:1.0625rem;line-height:1.55;text-wrap:pretty}
.tb{display:flex;flex-wrap:wrap;gap:.5rem 2rem;margin:0 0 1.75rem;padding:.75rem 0;border-block:1px solid var(--g3);font-family:var(--sans)}
.tb dt{font-size:.625rem;letter-spacing:.1em;text-transform:uppercase;color:var(--g6)}
.tb dd{margin:.1rem 0 0;font-size:.8125rem}
.chip{display:inline-block;font-family:var(--sans);font-size:.6875rem;line-height:1;padding:.28rem .45rem .3rem;border-radius:3px;white-space:nowrap;vertical-align:.1em;border:1px solid currentColor}
.chip.solid{color:var(--g0)!important;border-color:transparent}
.c-crqc{background:var(--red)}.c-upstream{color:var(--purple)}.c-redeploy{color:var(--orange)}.c-operator-config{color:var(--green)}.c-dao-swappable{color:var(--yellow)}.c-none{color:var(--g5);border-style:dashed}
.c-expo{color:var(--g6);border-color:var(--g3)}
#card{--pad:clamp(1.5rem,3.2vw,2.75rem)}.crq{position:absolute;right:var(--pad);top:calc(var(--pad) + .45rem);margin:0}.crq+h1{padding-right:10.5rem}@media (max-width:600px){.crq{position:static;margin:0 0 .75rem}.crq+h1{padding-right:0}}
section{display:grid;grid-template-columns:9.5rem minmax(0,1fr);gap:0 1.25rem;padding:.95rem 0;border-top:1px dashed var(--g3);position:relative}
section:first-of-type{border-top:0}
section h2{font-family:var(--sans);font-size:.6875rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase;line-height:1.5;margin:.3rem 0 0;color:var(--g6)}
section h2::after{content:none}
section p{margin:0;text-wrap:pretty;overflow-wrap:break-word}
.ref{font:inherit;font-size:.7em;font-weight:600;line-height:1;vertical-align:super;padding:.65em .75em;margin:-.65em -.6em -.65em -.5em;border:0;background:none;color:var(--red);cursor:pointer}.ref:hover,.ref[aria-expanded=true]{text-decoration:underline;text-decoration-thickness:from-font}
.sn{grid-column:2;display:none;position:relative;padding-left:.9rem;margin:.75rem 0 0;font-family:var(--sans);font-size:.8125rem;line-height:1.55;color:var(--red)}
.sn.show{display:block}.sn sup{position:absolute;left:0;top:-.1rem;font-size:.75em;font-weight:600}
.sn a{color:inherit;text-underline-offset:2px}
.callout{margin:1.75rem 0 0;border-top:1px solid var(--g9);padding-top:.25rem;font-size:.9375rem;line-height:1.45;overflow-x:auto}
.callout table{width:100%;border-collapse:collapse}
.callout th,.callout td{text-align:start;padding:.55rem .9rem .55rem 0;vertical-align:top;border-bottom:1px solid var(--g3)}
.callout thead th{font-family:var(--sans);font-size:.6875rem;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--g6)}
.callout td+td,.callout thead th+th{white-space:nowrap}.callout .x{display:none}.callout.open .x{display:table-row}
.callout .rh th{font-family:var(--sans);font-size:.75rem;font-weight:600;padding-top:1rem;border-bottom-color:var(--g3)}
.callout td:last-child,.callout th:last-child{padding-right:0}
.callout a{color:inherit;text-decoration:none}.callout a:hover{text-decoration:underline;text-decoration-thickness:from-font;text-underline-offset:.2em}
.callout code{font-family:var(--mono);font-size:.8125rem;overflow-wrap:break-word;color:var(--g8)}
.callout tr.hit td{background:var(--hit)}
.callout .more{margin:.8rem 0 0;padding:0;border:0;background:none;font-family:var(--sans);font-size:.75rem;color:var(--g6);cursor:pointer;text-decoration:underline;text-decoration-thickness:from-font}.callout .more:hover{color:var(--g9)}
.pager{display:flex;justify-content:space-between;gap:1.5rem;margin-top:1.5rem;font-family:var(--sans);font-size:.875rem;line-height:1.4}
.pager a{color:var(--g8);text-decoration:none;max-width:48%;padding:.4rem 0}.pager a:hover{color:var(--g9)}.pager .next{text-align:end;margin-left:auto}
a{text-decoration-thickness:1px;transition:text-decoration-thickness .2s}a:hover{text-decoration-thickness:2px}
a:focus-visible,button:focus-visible{outline:2px solid var(--purple);outline-offset:2px}
@media (max-width:900px){.wrap{grid-template-columns:minmax(0,1fr);padding-top:1rem}nav{position:static;height:auto;max-height:none}
 .mtog{display:block;width:100%;text-align:start;font-family:var(--sans);font-size:.75rem;padding:.5rem 0;border:0;border-bottom:1px solid var(--g3);background:none;color:var(--g9);cursor:pointer}
 nav:not(.open):not(.searching) #tree{display:none}#tree{margin-top:.75rem}.srch input{font-size:1rem}
 section{grid-template-columns:minmax(0,1fr)}section h2{margin:0 0 .25rem}.sn{grid-column:1}}
@media (max-width:600px){.callout thead{display:none}.callout tr[data-p],.callout.open tr.x[data-p]{display:flex;flex-wrap:wrap;gap:.35rem .5rem;padding:.55rem 0;border-bottom:1px solid var(--g3)}.callout:not(.open) tr.x{display:none}.callout tr[data-p] td{padding:0;border:0}.callout tr[data-p] td:first-child{flex:0 0 100%}.callout tr.hit{background:var(--hit)}.callout tr.hit td{background:none}}
@media (prefers-reduced-motion:reduce){a{transition:none}}
"""
s = re.sub(r'<style>.*?</style>', '<style>' + CSS + '</style>', s, count=1, flags=re.S)
s = s.replace('<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#0f1112" media="(prefers-color-scheme: dark)">', '')

R = [
 # chips for update path and exposure
 ("const vs=v=>v.length?v.map(x=>LBL[x]||esc(x)).join(', '):'—';",
  "const vs=v=>v.length?[...new Set(v)].map(y=>{const [x,st]=y.split('|');return `<span class=\"chip c-${x}\">${LBL[x]||esc(x)}</span>${st?`<span class=\"fs\">${esc(st)}</span>`:''}`}).join(' '):'<span class=\"chip c-none\">not set</span>';"),
 ("<td>${code.expo}</td>", "<td><span class=\"chip c-expo\">${code.expo}</span></td>"),
 # nav: mark CRQC cards
 ("`<a class=\"card${k===kid?' on':''}\"", "`<a class=\"card${k===kid?' on':''}${CRQC.has(k)?' crqc-k':''}\""),
 # title block + CRQC chip replace the red line
 ("${CRQC.has(ORDER[i].k)?'<p class=\"crqc\"><span class=\"dot\" aria-hidden=\"true\"></span>Broken by a CRQC.</p>':''}",
  ""),
 ("document.getElementById('card').innerHTML=`<h1${ABOUT", "document.getElementById('card').innerHTML=`${CRQC.has(ORDER[i].k)?'<p class=\"crq\"><span class=\"chip solid c-crqc\">Broken by a CRQC</span></p>':''}<h1${ABOUT"),
]
for a, b in R:
    n = s.count(a); assert n == 1, (n, a[:70]); s = s.replace(a, b)
R2 = [
 ("`<sup class=\"ref\">${n}</sup>`", "`<button type=\"button\" class=\"ref\" aria-expanded=\"false\" aria-controls=\"sn${n}\" aria-label=\"Source ${n}\" onclick=\"const o=document.getElementById(\\'sn${n}\\').classList.toggle(\\'show\\');this.setAttribute(\\'aria-expanded\\',o)\">${n}</button>`"),
 ("`<aside class=\"sn\"><sup>${n}</sup> ${note}</aside>`", "`<aside class=\"sn\" id=\"sn${n}\"><sup>${n}</sup> ${note}</aside>`"),
]
for a, b in R2:
    n = s.count(a); assert n == 1, (n, a[:70]); s = s.replace(a, b)
# nav = layers only; parts and cards move to a menu above the card
i0 = s.index('function navHTML('); i1 = s.index('\n}', i0) + 2
s = s[:i0] + "const OPEN=new Set();addEventListener('toggle',e=>{const d=e.target;if(d.dataset&&d.dataset.id){d.open?OPEN.add(d.dataset.id):OPEN.delete(d.dataset.id)}},true);function navHTML(lid,cid,view,kid){return NAV.map(L=>`<details class=\"lv\" data-id=\"${L.id}\"${L.id===lid||OPEN.has(L.id)?' open':''}><summary${L.id===lid?' class=\"on\"':''}>${esc(L.name)}</summary>${L.comps.map(C=>`<details class=\"pv\" data-id=\"${C.id}\"${C.id===cid||OPEN.has(C.id)?' open':''}><summary${C.id===cid?' class=\"on\"':''}>${esc(C.name)}</summary>${C.cards.map(k=>`<a class=\"card${k===kid?' on':''}${CRQC.has(k)?' crqc-k':''}\" href=\"#${k}\"${k===kid?' aria-current=\"true\"':''}>${esc(TITLES[k]||TXT[k].t)}</a>`).join('')}</details>`).join('')}</details>`).join('')}\n" + s[i1:]
s = s.replace('<main id="main"><article id="card">', '<main id="main"><div class="otp" id="otp"></div><article id="card">', 1)
OTP = r"""
const ICON='<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 4h12M2 8h9M2 12h11" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" fill="none"/></svg>';
function renderOTP(l,c,kid){const t=TITLES[kid]||TXT[kid].t;document.getElementById('otp').className='otp';document.getElementById('otp').innerHTML=`<button type="button" class="otp-b" aria-expanded="false" aria-controls="pop" onclick="const o=this.parentElement.classList.toggle('open');this.setAttribute('aria-expanded',o)">${ICON}<span>${esc(c.name)}</span><i>›</i><b>${esc(t)}</b></button><div class="pop" id="pop">${[c].map(C=>`<div class="pg">${C.cards.map(k=>`<a class="pc${k===kid?' on':''}${CRQC.has(k)?' crqc-k':''}" href="#${k}"${k===kid?' aria-current="true"':''}>${esc(TITLES[k]||TXT[k].t)}</a>`).join('')}</div>`).join('')}</div>`}
addEventListener('click',e=>{const o=document.getElementById('otp');if(o&&o.classList.contains('open')&&!o.contains(e.target)){o.classList.remove('open');o.querySelector('.otp-b').setAttribute('aria-expanded','false')}});
addEventListener('keydown',e=>{if(e.key==='Escape'){const o=document.getElementById('otp');if(o&&o.classList.contains('open')){o.classList.remove('open');o.querySelector('.otp-b').setAttribute('aria-expanded','false');o.querySelector('.otp-b').focus()}}});
"""
s = s.replace('function show(k,f){', OTP + 'function show(k,f){', 1)
a = "closeMap();"
assert s.count(a) == 1
s = s.replace(a, "closeMap();", 1)
# Steg lockup at the top of the sidebar; the mark alone as favicon
import os, base64
_svg = open(os.path.expanduser('~/Steg/steg_assets/steg.svg')).read()
_svg = re.sub(r'<svg[^>]*>', '<svg viewBox="108 946 5492 1013" role="img" aria-label="Steg" xmlns="http://www.w3.org/2000/svg">', _svg, count=1)
_svg = re.sub(r'fill="(?:black|#000000|#111111)"', 'fill="currentColor"', _svg)
s = s.replace('<nav id="nav" aria-label="Protocol map">', '<nav id="nav" aria-label="Protocol map"><a class="brand" href="#">' + _svg + '</a>', 1)
_fav = open(os.path.expanduser('~/Steg/steg_assets/steg-traced.svg')).read()
s = s.replace('<meta name="viewport"', '<link rel="icon" href="data:image/svg+xml;base64,' + base64.b64encode(_fav.encode()).decode() + '"><meta name="viewport"', 1)
# --- red-team fixes (2026-12-12) ---
_i = s.index('function stack(){'); _j = s.index("addEventListener('resize',stack);", _i) + len("addEventListener('resize',stack);")
s = s[:_i] + 'function stack(){}' + s[_j:]                                                   # 1 notes no longer mispositioned
SRCH = '<div class="srch" role="search"><input id="q" type="search" placeholder="Search files and repos" aria-label="Search files, contracts and repos" autocomplete="off" spellcheck="false"></div>'
assert s.count(SRCH) == 1; s = s.replace(SRCH, '', 1); s = s.replace('<div id="tree"></div></nav>', '<div id="tree"></div>' + SRCH + '</nav>', 1)   # 6 DOM order
FIX = [
 # 2 keep focus: refocus the same index link, else move focus to the card title
 ("if(!Q.value.trim())document.getElementById('tree').innerHTML=navHTML(l.id,c.id,null,ORDER[i].k);",
  "const _ae=document.activeElement,_href=_ae&&_ae.closest&&_ae.closest('#tree')?_ae.getAttribute('href'):null;if(!Q.value.trim())document.getElementById('tree').innerHTML=navHTML(l.id,c.id,null,ORDER[i].k);"),
 ("window.scrollTo(0,0);stack();",
  "window.scrollTo(0,0);stack();{const h1=document.querySelector('#card h1');h1.tabIndex=-1;const back=_href&&document.querySelector(`#tree a[href=\"${_href}\"]`);if(back)back.focus({preventScroll:true});else if(!FIRST)h1.focus({preventScroll:true});FIRST=false}"),
 ("function show(k,f){", "let FIRST=true;function show(k,f){document.getElementById('card').classList.remove('is-cover');"),
 # 4 table rows keep column meaning for assistive tech
 ("return `<tr data-p=", "return `<tr role=\"row\" data-p="),
 ("<td><span class=\"chip c-expo\">", "<td role=\"cell\"><span class=\"vh\">Exposure: </span><span class=\"chip c-expo\">"),
 ("<td>${vs(x.lv)}</td>", "<td role=\"cell\"><span class=\"vh\">Update path: </span>${vs(x.lv)}</td>"),
 # 12 paths break at slashes
 ("<code>${esc(x.path)}</code>", "<code>${esc(x.path).replace(/\\//g,'/<wbr>')}</code>"),
 # 9 file-looking queries rank exact file names first
 ("const hits=IDX.filter(e=>w.every(t=>e.s.includes(t))).map(e=>({e,r:e.f?(e.base.includes(w[0])?1:2):0})).sort((a,b)=>a.r-b.r);",
  "const fileQ=/[./]/.test(v);const hits=IDX.filter(e=>w.every(t=>e.s.includes(t))).map(e=>({e,r:e.f?(e.base===w[0]?(fileQ?-2:1):e.base.includes(w[0])?(fileQ?-1:1):2):0})).sort((a,b)=>a.r-b.r);"),
 # 13 keys: Escape keeps focus in the box; arrows only when not in a control
 ("Q.value='';search();Q.blur()", "Q.value='';search()"),
 ("if(document.activeElement===Q)return;const a=document.querySelector(",
  "const ae=document.activeElement;if(ae===Q||(ae&&ae!==document.body&&!ae.closest('#card')))return;const a=document.querySelector("),
]
for a, b in FIX:
    n = s.count(a); assert n == 1, (n, a[:60]); s = s.replace(a, b, 1)
# --- cover page (route: empty hash) ---
COVER = r"""
function cover(){
document.title='ENS Post-Quantum Atlas';
if(!Q.value.trim())document.getElementById('tree').innerHTML=navHTML(null,null,null,null);
document.getElementById('mtog').textContent='Contents';closeMap();
const nC=ORDER.length,nQ=ORDER.filter(o=>CRQC.has(o.k)).length;
const rows=NAV.map(L=>{const ks=L.comps.flatMap(c=>c.cards),q=ks.filter(k=>CRQC.has(k)).length;
 const TDK=k=>!!(CODE[k]&&CODE[k].repos.some(r=>r.rows.some(x=>x.td)));
 return `<li><a class="ln" href="#${ks[0]}">${esc(L.name)}</a><span class="sq">${ks.map(k=>`<a href="#${k}" class="${CRQC.has(k)?'q':''}${CRQC.has(k)&&TDK(k)?' t':''}" title="${esc(TITLES[k]||TXT[k].t)}" aria-label="${esc(TITLES[k]||TXT[k].t)}${CRQC.has(k)&&TDK(k)?'. ENS can start today':''}"></a>`).join('')}</span></li>`}).join('');
document.getElementById('card').classList.add('is-cover');
document.getElementById('card').innerHTML=`<div class="cv">
<h1>ENS Post-Quantum Atlas</h1>
<p class="about">We audited 31 ENS repositories at 42 commits and read the ENS contracts on Ethereum at block 26,550,814 (December 3, 2026).</p>
<section><h2>Method</h2> <p>Agents read each file and recorded every place where it signs, verifies a signature, hashes, or holds a key or secret. Of the 4,147 findings, <b>we found __NNEED__ that require new cryptography to survive a quantum computer.</b> ENS can start on __NTODAY__ of them today; the rest wait on Ethereum, the DNS root, the OP Stack, Arbitrum, Linea, Scroll, browsers and certificate authorities, the Web Push standard or Rhinestone.</p></section>
<section><h2>CRQC</h2> <p>A cryptographically relevant quantum computer <span class="chip solid c-crqc">CRQC</span> is a quantum computer large enough to break the public-key signatures in use today. None exists yet. A card marked <span class="chip solid c-crqc">Broken by a CRQC</span> describes code that a CRQC breaks.</p></section>
<section><h2>Cards</h2> <p>Each card covers either a contract, library or service and describes the function, its quantum and classical exposure, failure mode, attack surface, and boundaries.</p></section>
<section><h2>Code</h2> <p>The table at the bottom of each card lists every file we flagged, grouped by repo, with its exposure and update path. Each file deep-links to the source at the audited commit.</p></section>
<section><h2>Exposure</h2> <p>PQ vulnerability is flagged as either inherited or local.</p></section>
<section><h2>Update path</h2> <p>We’ve identified four update paths: upstream, redeployment, DAO-owned, or operator config.</p></section>
<section class="lay"><h2>Layers</h2> <div><ol class="atlas" aria-label="Layers, one square per card">${rows}</ol><p class="lg"><span><i class="q"></i>Broken by a quantum computer</span><span><i class="q t"></i>ENS can start today</span><span><i></i>Not broken</span></p></div></section>
</div>`;
document.getElementById('pager').innerHTML='';
window.scrollTo(0,0)}
"""
a = "const route=()=>{const h=decodeURIComponent(location.hash.slice(1)),j=h.indexOf('~');"
assert s.count(a) == 1
s = s.replace(a, COVER + "const route=()=>{const h=decodeURIComponent(location.hash.slice(1)),j=h.indexOf('~');if(!h){cover();return}", 1)
# --- search: magnifier at top left that opens a bar ---
_SR = '<div class="srch" role="search"><input id="q" type="search" placeholder="Search files and repos" aria-label="Search files, contracts and repos" autocomplete="off" spellcheck="false"></div>'
assert s.count(_SR) == 1
s = s.replace(_SR, '', 1)
_MAG = '<button type="button" class="srb" id="srb" aria-label="Search" aria-expanded="false" aria-controls="q"><svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.75" fill="none" stroke="currentColor" stroke-width="1.75"/><path d="M13 13l4.25 4.25" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"/></svg></button>'
_b = s.index('<a class="brand" href="#">'); _e = s.index('</a>', _b) + 4
s = s[:_b] + '<div class="top">' + s[_b:_e] + _MAG + '</div>' + _SR.replace('class="srch"', 'class="srch" id="srch" hidden') + s[_e:]
_JS = """const SRB=document.getElementById('srb'),SRCH=document.getElementById('srch');
function openS(){SRCH.hidden=false;SRB.setAttribute('aria-expanded','true');Q.focus()}
function closeS(){Q.value='';search();SRCH.hidden=true;SRB.setAttribute('aria-expanded','false');SRB.focus()}
SRB.addEventListener('click',()=>SRCH.hidden?openS():closeS());
"""
for a, b in [
  ("if(e.key==='/'&&document.activeElement!==Q){e.preventDefault();Q.focus();return}", "if(e.key==='/'&&document.activeElement!==Q){e.preventDefault();openS();return}"),
  ("if(e.key==='Escape'){Q.value='';search()}", "if(e.key==='Escape'){closeS()}"),
]:
    assert s.count(a) == 1, a; s = s.replace(a, b, 1)
_k = s.rindex('<script>') + 8
_q = s.index('</script>', _k)
s = s[:_q] + '\n' + _JS + s[_q:]
# --- cover in the index + arrow keys ---
_a = "function navHTML(lid,cid,view,kid){return NAV.map("
assert s.count(_a) == 1
s = s.replace(_a, "function navHTML(lid,cid,view,kid){return `<a class=\"intro${lid===null?' on':''}\" href=\"#\"${lid===null?' aria-current=\"true\"':''}>PQ Atlas</a>`+NAV.map(", 1)
_a = "document.getElementById('pager').innerHTML=(p?`<a class=\"prev\" href=\"#${p.k}\">← Previous</a>`:'')"
assert s.count(_a) == 1
s = s.replace(_a, "document.getElementById('pager').innerHTML=(p?`<a class=\"prev\" href=\"#${p.k}\">← Previous</a>`:'<a class=\"prev\" href=\"#\">← PQ Atlas</a>')", 1)
_a = "document.getElementById('pager').innerHTML='';\nwindow.scrollTo(0,0)}"
assert s.count(_a) == 1
s = s.replace(_a, "document.getElementById('pager').innerHTML=`<a class=\"next\" href=\"#${ORDER[0].k}\">Next →</a>`;\nwindow.scrollTo(0,0)}", 1)
# --- polish pass (2026-12-12) ---
_T = "const T=k=>esc(TITLES[k]||TXT[k].t);"
for a, b in [
  # 3 pager shows titles
  ("document.getElementById('pager').innerHTML=(p?`<a class=\"prev\" href=\"#${p.k}\">← Previous</a>`:'<a class=\"prev\" href=\"#\">← PQ Atlas</a>')+(n?`<a class=\"next\" href=\"#${n.k}\">Next →</a>`:'');",
   "const T=k=>esc(TITLES[k]||TXT[k].t);document.getElementById('pager').innerHTML=(p?`<a class=\"prev\" href=\"#${p.k}\">← ${T(p.k)}</a>`:'<a class=\"prev\" href=\"#\">← PQ Atlas</a>')+(n?`<a class=\"next\" href=\"#${n.k}\">${T(n.k)} →</a>`:'');"),
  ("document.getElementById('pager').innerHTML=`<a class=\"next\" href=\"#${ORDER[0].k}\">Next →</a>`;",
   "document.getElementById('pager').innerHTML=`<a class=\"next\" href=\"#${ORDER[0].k}\">${esc(TITLES[ORDER[0].k]||TXT[ORDER[0].k].t)} →</a>`;"),
]:
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b, 1)
# --- position strip under the card title ---
assert s.count("${callout}`;") == 1
s = s.replace("${callout}`;", "${callout}${(()=>{const L=ORDER[i].l,ks=L.comps.flatMap(c=>c.cards);return `<div class=\"pos\" aria-label=\"${esc(L.name)}: card ${ks.indexOf(ORDER[i].k)+1} of ${ks.length}\">${ks.map(k=>`<a href=\"#${k}\" class=\"${CRQC.has(k)?'q':''}${k===ORDER[i].k?' cur':''}\" title=\"${esc(TITLES[k]||TXT[k].t)}\"${k===ORDER[i].k?' aria-current=\"true\"':''}></a>`).join('')}</div>`})()}`;", 1)
# theme from ?theme=mythic
s = s.replace('<script>', '<script>if(/theme=mythic/.test(location.search))document.documentElement.dataset.theme="mythic";', 1)
s = s.replace('<html lang="en">', '<html lang="en" data-theme="light">', 1)
# Fold chips (owner approved 2026-12-13): each update-path chip opens a one-line note in a popover.
old = """return `<span class="chip c-${x}">${LBL[x]||esc(x)}</span>${st?`<span class="fs">${esc(st)}</span>`:''}`}"""
assert s.count(old) == 1
new = """const nt=st||NOTE[x];return nt?`<span class="fw"><button type="button" class="chip c-${x} fold" aria-expanded="false">${LBL[x]||esc(x)}<span class="ar" aria-hidden="true">▸</span></button><span class="fs" role="note" hidden>${esc(nt)}</span></span>`:`<span class="chip c-${x}">${LBL[x]||esc(x)}</span>`}"""
s = s.replace(old, new)
s = s.replace("const vs=v=>", "const NOTE={'redeploy':'ENS deploys a new contract','dao-swappable':'the DAO votes to replace this part','operator-config':'the operator changes a setting','none-needed':'a quantum computer barely weakens this hash'};const vs=v=>", 1)
css = """.fold{font-family:inherit;margin:0;cursor:pointer;background:none;display:inline-flex;align-items:center;gap:.35em}.fold .ar{font-size:.7em;transition:transform .15s}.fold[aria-expanded=true] .ar{transform:rotate(90deg)}.fold:focus-visible{outline:2px solid var(--g6);outline-offset:2px}
html{scrollbar-gutter:stable}
.fw{position:relative;display:inline-block}
.fs[hidden]{display:none}
.fw .fs{position:fixed;z-index:50;width:max-content;max-width:22rem;padding:.5rem .7rem;background:var(--g0);border:1px solid var(--g3);border-radius:4px;box-shadow:0 4px 14px rgba(0,0,0,.08);font-size:.8125rem;line-height:1.4;color:var(--g8);white-space:normal;text-align:left}
.fw .fs::before{content:"";position:absolute;top:-5px;right:14px;width:8px;height:8px;background:var(--g0);border-left:1px solid var(--g3);border-top:1px solid var(--g3);transform:rotate(45deg)}
</style>"""
s = s.replace("</style>", css, 1)
js = """const shut=x=>document.querySelectorAll('.fold[aria-expanded=true]').forEach(b=>{if(b!==x){b.setAttribute('aria-expanded','false');b.nextElementSibling.hidden=true}});
document.addEventListener('click',e=>{const b=e.target.closest('.fold');shut(b);if(!b)return;const o=b.getAttribute('aria-expanded')==='true';b.setAttribute('aria-expanded',!o);const f=b.nextElementSibling;f.hidden=o;if(!o){const r=b.getBoundingClientRect();f.style.top=(r.bottom+8)+'px';f.style.right=(document.documentElement.clientWidth-r.right)+'px'}});
window.addEventListener('scroll',()=>shut(null),{passive:true});window.addEventListener('hashchange',()=>shut(null));
document.addEventListener('keydown',e=>{if(e.key==='Escape')shut(null)},true);</script>"""
k = s.rindex("</script>"); s = s[:k] + js + s[k+9:]
# Dot on rows ENS can start today (owner, 2026-12-13); chips lose the arrow.
_a = '<td><a href="https://github.com/${r.repo}/blob/${x.latest}/${x.path}"'
assert s.count(_a) == 1
s = s.replace(_a, '<td class="fc">${x.td?\'<span class="tdm" aria-hidden="true"></span><span class="vh">ENS can start today. </span>\':\'\'}<a href="https://github.com/${r.repo}/blob/${x.latest}/${x.path}"')
s = s.replace('<span class="ar" aria-hidden="true">▸</span>', '')
s = s.replace("</style>", ".callout td.fc{position:relative;padding-left:1rem}.callout td.fc>.tdm{position:absolute;left:.1rem;top:50%;margin-top:-3px}.tdm{display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--g9,#1b1f22)}</style>", 1)
# Per-card explainer of work ENS can start today (owner, 2026-12-13). Shown as one more row before the table.
EXPL = {'A6-T1': 'IANA has assigned DNSSEC algorithm 18 to ML-DSA-44, a post-quantum signature (<a href="https://datatracker.ietf.org/doc/draft-westerbaan-dnssec-mldsa/">draft-westerbaan-dnssec-mldsa</a>). A <a href="https://estmcmxci.co/pq-verifier/">verifier sketch</a> adds it to the oracle without changing the oracle, and a <a href="https://dnssec.steg.eth.link/pq-import/">demo</a> imports a name signed this way on Sepolia. The sketch is experimental and unaudited. Algorithm 18 alone adds no quantum resistance: the root keys are still RSA, and the oracle accepts any one valid path.'}
_a = '})()}${callout}'
assert s.count(_a) == 1
s = s.replace(_a, "})()}${EXPL[ORDER[i].k]?`<section><h2>In progress</h2> <p>${EXPL[ORDER[i].k]}</p></section>`:''}${callout}")
_k = s.rindex('<script>') + len('<script>')
s = s[:_k] + 'const EXPL=' + json.dumps(EXPL) + ';' + s[_k:]
# Position strip: same "can start today" dot as the cover map (owner, 2026-12-13).
_a = """class="${CRQC.has(k)?'q':''}${k===ORDER[i].k?' cur':''}" title="${esc(TITLES[k]||TXT[k].t)}\""""
assert s.count(_a) == 1, s.count(_a)
s = s.replace(_a, """class="${CRQC.has(k)?'q':''}${CRQC.has(k)&&TDG(k)?' t':''}${k===ORDER[i].k?' cur':''}" title="${esc(TITLES[k]||TXT[k].t)}${CRQC.has(k)&&TDG(k)?'. ENS can start today':''}\"""")
_k = s.rindex('<script>') + len('<script>')
s = s[:_k] + 'const TDG=k=>!!(CODE[k]&&CODE[k].repos.some(r=>r.rows.some(x=>x.td)));' + s[_k:]
s = s.replace("</style>", ".pos a.t{position:relative}.pos a.t::after{content:\"\";position:absolute;inset:0;margin:auto;width:3px;height:3px;border-radius:50%;background:var(--g0)}</style>", 1)
# Cover numbers come from the data, so the cover always matches the tables.
_F = [json.loads(l) for l in open('data/update-path-final.jsonl')]
_need = [r for r in _F if r['update_path'] not in ('none-needed', None)]
s = s.replace('__NNEED__', f"{len(_need):,}").replace('__NTODAY__', f"{sum(1 for r in _need if r.get('today') == 'yes'):,}")
assert '__NNEED__' not in s and '__NTODAY__' not in s
open('card.html', 'w').write(s)
open('card2.html', 'w').write(s)
print('card.html written (card2.html kept as a copy)')
