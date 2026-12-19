"""Stage 4 of build_v3.py (owner, decision 142, 2026-12-15): the code block of each finding, quoted from the pinned commit.
inject(s) adds, to the finished atlas page s: the rendered blocks (data/code-blocks-rendered.json, made by render_blocks.py),
one block row under each file row, the fold button code and the style. Nothing else in the page changes."""
import json

CSS = r'''<style id="cb-css">
#card aside.callout tr.cbr>td{padding:0 14px .8rem 21.6px;border:0;border-bottom:1px solid var(--g3);text-align:left}
#card aside.callout tr.cbr[hidden]{display:none!important}
#card aside.callout tr.op>td{border-bottom:0}
#card aside.callout tr[data-p].op{border-bottom:0}
#card .callout td.fc.cbc{padding-right:2.2rem}
#card .cbq{position:absolute;right:.2rem;top:calc(.55rem + .5lh);transform:translateY(-50%);display:grid;place-items:center;width:1.5rem;height:1.5rem;padding:0;border:0;border-radius:4px;background:none;font:inherit;color:var(--g6);cursor:pointer}
#card .cbq:hover{color:var(--g9);background:var(--g3)}
#card .cbq:focus-visible{outline:2px solid var(--g8);outline-offset:2px}
#card .cbq svg{display:block;transition:transform .15s}
#card .cbq[aria-expanded=true] svg{transform:rotate(90deg)}
@media (prefers-reduced-motion:reduce){#card .cbq svg{transition:none}}
#card .cb{display:block;width:0;min-width:100%;box-sizing:border-box;font-family:var(--sans);margin:.1rem 0 0}
#card .cb+.cb{margin-top:.7rem}
#card .cbh{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.15rem 1rem;align-items:baseline;font-size:12.5px;line-height:1.4;color:var(--g6);margin:.2rem 0 .35rem}
#card .cbs{font-family:var(--mono);font-size:12.5px;color:var(--g8);overflow-wrap:anywhere}
#card .cbm{margin-left:auto}
#card .cbm a{color:inherit;text-decoration:underline;text-underline-offset:2px}
#card .cbm a:hover{color:var(--g9)}
#card .cbn{font-size:12.5px;color:var(--g6);margin:0 0 .35rem}
#card .cbp{margin:0;padding:.6rem 0;background:var(--g0);border:1px solid var(--g3);border-radius:6px;overflow:auto;font:13px/1.55 var(--mono);color:var(--g9);counter-reset:ln var(--s);tab-size:4;text-align:left}
#card .cbp code{font:inherit;white-space:pre;display:block;width:max-content;min-width:100%}
#card .cbp .l::before{counter-increment:ln;content:counter(ln);display:inline-block;box-sizing:border-box;width:3.6em;padding-right:1.1em;text-align:right;color:var(--g6);user-select:none;-webkit-user-select:none}
#card .cbp .k{color:#6d4aff}#card .cbp .s{color:#007782}#card .cbp .g{color:#007782}#card .cbp .b{color:#9c5c00}#card .cbp .c{color:#66707a}
html[data-theme=mythic] #card .cbp .k{color:#9b83ff}html[data-theme=mythic] #card .cbp .s{color:#3fc1cf}html[data-theme=mythic] #card .cbp .g{color:#3fc1cf}html[data-theme=mythic] #card .cbp .b{color:#e3a53a}html[data-theme=mythic] #card .cbp .c{color:#8b949e}
#card .cb.cbf:not(.cbx) .cbp{max-height:calc(12*1.55*13px + 1.2rem);overflow:hidden;-webkit-mask-image:linear-gradient(#000 78%,transparent);mask-image:linear-gradient(#000 78%,transparent)}
#card .cb.cbf.cbx .cbp{max-height:min(30rem,70vh)}
#card .cbt{all:unset;box-sizing:border-box;cursor:pointer;font:600 12.5px/1.2 var(--sans);color:var(--g8);padding:.5rem 0 .2rem;text-decoration:underline;text-underline-offset:2px}
#card .cbt:focus-visible,#card .cbp:focus-visible{outline:2px solid var(--g8);outline-offset:2px}
</style>'''

JS = r'''const cbE=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const CBI={};let cbN=0;const cbId=k=>'cbr'+(CBI[k]||(CBI[k]=++cbN));
const CHEV='<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 2.5l3.5 3.5-3.5 3.5"/></svg>';
const CBQ=(k,p)=>CB[k]?`<button type="button" class="cbq" aria-expanded="false" aria-controls="${cbId(k)}" aria-label="Show the code in ${cbE(p)}" title="Show the code" data-f="${cbE(p)}">${CHEV}</button>`:'';
const BLK=(k,h)=>{const b=CB[k];if(!b)return '';return `<tr class="cbr${h?' x':''}" id="${cbId(k)}" hidden role="row"><td colspan="4" role="cell">${b.map(x=>{const n=x.l.length,f=n>12,rg=`${x.a} to ${x.b}`;return `<div class="cb${f?' cbf':''}"><div class="cbh">${x.s?`<span class="cbs">${cbE(x.s)}</span>`:''}<span class="cbm">${x.u?`<a href="${cbE(x.u)}" aria-label="Open these lines ${rg}">Open these lines</a>`:''}</span></div>${x.m?'<p class="cbn">A value in this code is masked.</p>':''}<pre class="cbp" role="region" tabindex="0" aria-label="Code, lines ${rg}" style="--s:${x.a-1}"><code>${x.l.map(l=>`<span class="l">${l}</span>`).join('\n')}</code></pre>${f?`<button type="button" class="cbt" aria-expanded="false" aria-label="Show all ${n} lines of the code at lines ${rg}" data-n="${n}" data-r="${rg}">Show all ${n} lines</button>`:''}</div>`}).join('')}</td></tr>`};
addEventListener('keydown',e=>{if((e.key==='ArrowLeft'||e.key==='ArrowRight')&&!(e.shiftKey||e.metaKey||e.ctrlKey||e.altKey)&&e.target.closest&&e.target.closest('.cbp'))e.stopPropagation()},true);
document.addEventListener('click',e=>{const q=e.target.closest&&e.target.closest('.cbq');if(q){const r=document.getElementById(q.getAttribute('aria-controls')),o=r.hidden;r.hidden=!o;q.setAttribute('aria-expanded',o);q.closest('tr').classList.toggle('op',o);q.setAttribute('aria-label',(o?'Hide the code in ':'Show the code in ')+q.dataset.f);q.title=o?'Hide the code':'Show the code';return}
const b=e.target.closest&&e.target.closest('.cbt');if(!b)return;const o=b.closest('.cb').classList.toggle('cbx'),n=b.dataset.n,r=b.dataset.r;b.setAttribute('aria-expanded',o);b.textContent=o?'Show fewer lines':'Show all '+n+' lines';b.setAttribute('aria-label',(o?'Show fewer lines of the code at lines ':'Show all '+n+' lines of the code at lines ')+r)});
'''

def inject(s, data_path='data/code-blocks-rendered.json'):
    R = json.load(open(data_path, encoding='utf8'))
    cb = json.dumps(R['blocks'], ensure_ascii=True, separators=(',', ':')).replace('</', '<\\/')
    a = "const gc=g=>{if(!g)return '';"
    assert s.count(a) == 1, s.count(a)
    s = s.replace(a, 'const CB=' + cb + ';\n' + JS + a, 1)
    c = "<td class=\"fc${x.latest==='live'?' hostrow':''}\">"
    assert s.count(c) == 1, s.count(c)
    s = s.replace(c, "<td class=\"fc${x.latest==='live'?' hostrow':''}${CB[r.repo+'/'+x.path]?' cbc':''}\">", 1)
    q = ":''}</td><td role=\"cell\"><span class=\"vh\">Exposure: </span>"
    assert s.count(q) == 1, s.count(q)
    s = s.replace(q, ":''}${CBQ(r.repo+'/'+x.path,x.path)}</td><td role=\"cell\"><span class=\"vh\">Exposure: </span>", 1)
    b = '<span class="vh">Gate: </span>${gc(x.g)}</td></tr>`'
    assert s.count(b) == 1, s.count(b)
    s = s.replace(b, '<span class="vh">Gate: </span>${gc(x.g)}</td></tr>${BLK(r.repo+\'/\'+x.path,h)}`', 1)
    assert s.count('</head>') == 1
    return s.replace('</head>', CSS + '</head>', 1)
