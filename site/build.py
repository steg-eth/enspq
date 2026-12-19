"""Build the local Report, Atlas and Ledger from their validated outputs.

Presentation changes are confined to this combined site. No preview or staging
directory is required to rebuild it.
"""
from pathlib import Path
import html
import json
import re
import shutil

HERE = Path(__file__).resolve().parent
A = (HERE.parent.parent / 'ens-pq-audit/review-explainer/card-v3.html').read_text()
L = (HERE.parent / 'ledger/index.html').read_text()
R = (HERE.parent / 'report/index.html').read_text()


def one(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90])
    return s.replace(a, b)


# ---------- Atlas link fixes (owner, 2026-12-19) ----------
# The frozen Atlas file is not edited. Its page script builds each file link from the row data and runs it through its own LINKFIX map.
# The entries of link-fixes-atlas-2026-12-19.json go into that map here; the go.ens.xyz row shows the name without a link, as in the Ledger.
_AF = json.loads((HERE / 'link-fixes-atlas-2026-12-19.json').read_text())['fixes']
_extra = ''.join(f'{json.dumps(f["old_url"])}: {json.dumps(f["new_url"])}, ' for f in _AF if f['new_url'])
A = one(A, 'LINKFIX={', 'LINKFIX={' + _extra)
# Block links ("u" fields of the code blocks): GitHub answers 404 for square brackets that are not percent-encoded.
A = re.sub(r'("u": ?"https://github\.com/[^"]*)', lambda m: m.group(1).replace('[', '%5B').replace(']', '%5D'), A)
_NL = "x.latest==='live'&&x.path==='go.ens.xyz'"
_HREF = "(x.latest==='live'?'https://'+x.path+'/':(u=>LINKFIX[u]||u)('https://github.com/'+r.repo+'/blob/'+x.latest+'/'+x.path))"
A = one(A, '<a href="${x.latest===\'live\'?\'https://\'+x.path+\'/\':(u=>LINKFIX[u]||u)(\'https://github.com/\'+r.repo+\'/blob/\'+x.latest+\'/\'+x.path)}" title="${esc(x.path)}"><code>',
        '${' + _NL + '?\'<span\':\'<a href="\'+' + _HREF + '+\'"\'} title="${esc(x.path)}"><code>')
A = one(A, '</code></a>${x.st?', '</code>${' + _NL + '?\'</span>\':\'</a>\'}${x.st?')


# Ledger links: the same bracket fix (one row, a [name] route folder).
L = re.sub(r'(href="https://github\.com/[^"]*)', lambda m: m.group(1).replace('[', '%5B').replace(']', '%5D'), L)


# ---------- pieces of the ledger ----------
RAIL = re.search(r'<div id="tree">(.*?)</div></nav>', L, re.S).group(1)
MAIN = re.search(r'<main id="main">(.*?)</main>', L, re.S).group(1)
FOOT = re.search(r'<footer>(.*?)</footer>', L, re.S).group(1)
CURRENT = re.search(r'id="mtog"[^>]*>([^<]*)</button>', L).group(1)
assert RAIL.count('class="lvb"') == 6 and 'class="ledger"' in MAIN and FOOT
MAIN = re.sub(r'href="#" data-card="([^"]+)"', r'href="#\1" data-card="\1"', MAIN)   # a card link opens that atlas card

RRAIL = re.search(r'(<ol class="rail" id="rail">.*?</ol>)</nav>', R, re.S).group(1)
RMAIN = re.search(r'<main id="main">(.*?)</main>', R, re.S).group(1)
def rid(h):      # every report id and in-page link gets the prefix "report-", so no id meets an atlas or ledger id
    h = re.sub(r'(\sid=")([^"]+)"', r'\1report-\2"', h)
    h = re.sub(r'(?<!class="alink" )(href="#)([^"]+)"', r'\1report-\2"', h)   # an Atlas card link (Table A.1) keeps its atlas address
    return re.sub(r'(aria-labelledby=")([^"]+)"', r'\1report-\2"', h)
RRAIL, RMAIN = rid(RRAIL), rid(RMAIN)
assert RMAIN.count('class="pg"') == 9 and RRAIL.count('<li>') >= 10 and 'id="report-summary"' in RMAIN and 'id="report-cover"' not in RMAIN   # reviewed report, 2026-12-18: source/build details are Appendix C


# A section is a page in the combined site. Its visible title is the H1.
RRAIL = one(RRAIL, 'Findings requiring no new cryptography', 'Hashes and shared secrets')
RMAIN = one(RMAIN, 'Findings requiring no new cryptography', 'Hashes and shared secrets')
RMAIN = re.sub(r'<h2>([^<]*)</h2>',
               lambda m: f'<h1 aria-label="ENS Post-Quantum Report — {m[1]}">{m[1]}</h1>', RMAIN)
RMAIN = RMAIN.replace('<h3 ', '<h2 ').replace('</h3>', '</h2>')
assert RMAIN.count('<h1 ') == 9
MAIN = one(MAIN, '<h1>ENS Post-Quantum Ledger</h1>', '<h1>Post-Quantum Ledger</h1>')

# Link to the first visible card for a layer/component, and the exact registered
# title for each class row. Use the full hierarchy to disambiguate shared titles.
nav = json.JSONDecoder().raw_decode(A.split('const NAV=', 1)[1])[0]
cards = {key: (layer['name'], comp['name'], comp['id'])
         for layer in nav for comp in layer['comps'] for key in comp['cards']}
register = RMAIN.split('id="report-table-a-1"', 1)[1].split('</table>', 1)[0]
destinations = {}
rows = re.findall(r'<td>([^<]*)</td><td>([^<]*)</td><td><a class="alink" href="#([^"]+)">((?:[^<]|<wbr>)*)</a>', register)
assert [k for _, _, k, _ in rows] == list(cards) and len(cards) == 117
for layer, part, key, title in rows:
    assert (html.unescape(layer), html.unescape(part)) == cards[key][:2]
    destinations.setdefault((layer,), key)
    destinations.setdefault((layer, part), key)
    assert (layer, part, title) not in destinations
    destinations[layer, part, title] = key

roles = {'the ENS DAO': 'ENS DAO', 'the deployer': 'Deployer', 'an ENS multisig': 'ENS multisig',
         'an ENS-run service operator': 'ENS-run service operator', 'the app maintainers': 'App maintainers'}
classes = {'U': 'Upstream fix', 'D': 'DAO swap', 'R': 'Contract redeploy',
           'O': 'Configuration change', 'A': 'App release', 'W': 'Wallet upgrade'}


def class_link(match):
    key = match[1]
    return (f'<a class="clink" href="#report-class-{key.lower()}" '
            f'aria-label="Class {key}: {classes[key]}">{match[0]}</a>')


def decorate_table(match):
    prefix, number, table = match.groups()
    seen = set()

    def decorate_row(row):
        line = row[0]
        if number == 'b-1':
            if 'class="layer-heading"' in line:
                layer = re.search(r'<th[^>]*>([^<]+)</th>', line)[1]
                return line.replace('<tr ', f'<tr id="report-coverage-{slug(layer)}" ', 1)
            return line
        if number == 'a-1':
            key = re.search(r'class="alink" href="#([^"]+)"', line)[1]
            component = cards[key][2].lower()
            if component in seen:
                return line
            seen.add(component)
            return line.replace('<tr>', f'<tr id="report-cards-{component}">', 1)
        cells = list(re.finditer(r'<td>((?:[^<]|<wbr>)*)</td>', line))
        if number == '7':
            field = cells[0]
            return line[:field.start(1)] + roles[field[1]] + line[field.end(1):]
        count = 1 if number in ('3', '15', '16') else 2 if number == '4' else 3
        names = tuple(cell[1] for cell in cells[:count])
        key = destinations[names]
        field = cells[count - 1]
        label = ''
        if number == '4':
            label = ' aria-label="' + html.escape(html.unescape(names[1] + ' — ' + names[0])) + '"'
        link = f'<a class="alink" href="#{key}"{label}>{field[1]}</a>'
        line = line[:field.start(1)] + link + line[field.end(1):]
        if number == '4' and names[0] not in seen:
            seen.add(names[0])
            line = line.replace('<tr>', f'<tr id="report-components-{slug(names[0])}">', 1)
        return line

    if number == '6':
        table = re.sub(r'<span class="chip pcl pcl-([UDROAW]) lt">\1</span>', class_link, table)
    elif number in ('3', '4', '7', '9', '10', '11', '12', '13', '14', '15', '16', 'a-1', 'b-1'):
        table = re.sub(r'<tbody>.*?</tbody>',
                       lambda body: re.sub(r'<tr\b[^>]*>.*?</tr>', decorate_row, body[0], flags=re.S),
                       table, flags=re.S)
    return prefix + table


def slug(label):
    return re.sub('[^a-z0-9]+', '-', label.lower()).strip('-')


RMAIN = re.sub(r'(id="report-table-([a-z0-9-]+)">)(.*?</table>)', decorate_table, RMAIN, flags=re.S)


# Insert the shared view controls and the keyboard handler before the view scripts.
def asset(name):
    return (HERE / name).read_text()


css = asset('review.css')
assert '@font-face' in css and '#rmain' in css and '#lmain' in css
bootstrap = 'if(!location.href.includes("#"))history.replaceState(history.state,"","#report");document.documentElement.dataset.view=(function(h){return h==="#ledger"?"ledger":(h==="#report"||h.indexOf("#report-")===0)?"report":"atlas"})(location.hash);(function(){var init=0,r=document.documentElement;var go=function(v){r.dataset.view=v;if(window.onViewChange)window.onViewChange(v);document.querySelectorAll(".views a[data-view]").forEach(function(a){a.dataset.view===v?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current")});if(v==="ledger")document.title="Post-Quantum Ledger";if(v==="report")document.title="ENS Post-Quantum Report";window.scrollTo(0,0)};window.setView=function(v,instant=false){if(!init){init=1;go(v);return}if(r.dataset.view===v)return;if(!instant&&document.startViewTransition&&!matchMedia("(prefers-reduced-motion: reduce)").matches)document.startViewTransition(function(){go(v)}).ready.catch(function(){});else go(v)}})();'
S = one(A, '</head>', '<script>' + bootstrap + '</script>'
        + '<style id="site-css">' + css + '</style>\n'
        + asset('controls.html').rstrip()
        + '<style id="atmosphere-css">' + asset('atmosphere.css') + '</style>'
        + '<style id="wind-css">' + asset('wind-scene.css') + '</style></head>')
VIEWS = ('<span class="views" role="group" aria-label="Views"><a class="vs r" href="#report" data-view="report" aria-label="Report" title="Report"><i></i></a>'
         '<a class="vs a" href="#" data-view="atlas" aria-label="Atlas" title="Atlas" aria-current="page"><i></i></a><a class="vs l" href="#ledger" data-view="ledger" aria-label="Ledger" title="Ledger"><i></i></a></span>')
VIEWS_D = VIEWS.replace('class="views"', 'class="views vd"', 1)
# The mobile header uses one view switcher plus the current view's chevron.
mobile = (
    f'<button type="button" id="view-cycle" aria-label="Report. Switch to Atlas"></button>'
    f'<button type="button" class="mtog" id="mtog" aria-label="Atlas contents" aria-expanded="false" aria-controls="tree"></button>'
    f'<button type="button" class="mtog" id="lmtog" aria-label="Ledger contents" aria-expanded="false" aria-controls="ltree">{CURRENT}</button>'
    f'<button type="button" class="mtog" id="rmtog" aria-expanded="false" aria-controls="rtree" aria-label="Report contents"></button>'
)
S = one(S, '<button type="button" class="mtog" id="mtog" aria-expanded="false" aria-controls="tree"></button>', '')
S = one(S, '<span class="tbtn">', '<span class="tbtn">' + mobile + asset('atmosphere-button.html').rstrip())
S = one(S, '<div class="top">', '<div class="rhead"><div class="top">')
S = one(S, 'autocomplete="off" spellcheck="false"></div>', 'autocomplete="off" spellcheck="false"></div></div>')
S = one(S, '<div id="tree"></div>',
        f'<div class="vslot">{VIEWS_D}</div><div id="tree"></div>'
        f'<div id="ltree"><div class="intro" id="lintro">PQ Ledger</div>{RAIL}</div>'
        f'<div id="rtree"><div class="intro" id="rintro">PQ Report</div>{RRAIL}</div>')
MAIN = one(MAIN, '</table></div>', '</table><p class="none" id="lnone" hidden>No matches.</p></div>')
S = one(S, '<div class="pager" id="pager"></div></div></main></div>',
        f'<div class="pager" id="pager"></div></div></main><div id="lmain">{MAIN}</div><div id="rmain" role="main" aria-label="ENS Post-Quantum Report">{RMAIN}</div></div><footer id="lfoot">{FOOT}</footer>')
# The report and ledger have dedicated fragments. All other fragments go to the Atlas.
S = one(S, "const route=()=>{const h=decodeURIComponent(location.hash.slice(1)),j=h.indexOf('~');if(!h){cover();return}",
        "const route=()=>{const h=decodeURIComponent(location.hash.slice(1)),j=h.indexOf('~');const rv=h==='report'||h.startsWith('report-');setView(h==='ledger'?'ledger':rv?'report':'atlas');if(h==='ledger'||rv)return;if(!h){cover();return}")

# Keep the frozen standalone Atlas intact. Adapt its cover, search and keys here.
S = one(S, "document.title='ENS Post-Quantum Atlas';", "document.title='Post-Quantum Atlas';")
# Owner, 2026-12-19: the static title (link previews, search results, the moment before the script runs) reads "ENS Post-Quantum Audit". The script still sets each view's own title.
S = one(S, '<title>ENS protocol map</title>', '<title>ENS Post-Quantum Audit</title>')
# Link preview (owner, 2026-12-19): the tags that show the share card (share/card.png) when the link is posted.
# The description is not written here. It is sentences 2 and 3 of the report's own opening paragraph, so the numbers cannot drift from the report.
# The image is hosted from the public repository, as the owner ruled. It answers 404 until that repository is public.
_scope = re.search(r'<p id="report-summary-scope">(.*?)</p>', RMAIN, re.S).group(1)
_sent = re.split(r'(?<=\.)\s+', re.sub(r'<[^>]+>', '', _scope).strip())
DESC = ' '.join(_sent[1:3])
assert DESC.startswith('We recorded ') and DESC.endswith('.') and len(DESC) <= 160, DESC
SHARE_IMAGE = 'https://raw.githubusercontent.com/steg-eth/enspq/main/share/card.png'
_a = lambda v: html.escape(v, quote=True)
META = (f'<meta name="description" content="{_a(DESC)}">'
        '<meta property="og:type" content="website">'
        '<meta property="og:title" content="ENS Post-Quantum Audit">'
        f'<meta property="og:description" content="{_a(DESC)}">'
        f'<meta property="og:image" content="{SHARE_IMAGE}">'
        '<meta property="og:image:type" content="image/png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
        '<meta property="og:image:alt" content="Steg. Post-quantum audit. Built for ENS.">'
        '<meta name="twitter:card" content="summary_large_image">')
S = one(S, '<title>ENS Post-Quantum Audit</title>', '<title>ENS Post-Quantum Audit</title>' + META)
S = one(S, '<h1>ENS Post-Quantum Atlas</h1>', '<h1>Post-Quantum Atlas</h1>')
S = one(S, r"""document.getElementById('mtog').addEventListener('click',()=>{const o=NAVEL.classList.toggle('open');document.getElementById('mtog').setAttribute('aria-expanded',o)});""",
        r"""const atlasToggle=document.getElementById('mtog');
atlasToggle.addEventListener('click',()=>{const o=NAVEL.classList.toggle('open');atlasToggle.setAttribute('aria-expanded',o)});
document.addEventListener('keydown',e=>{
 if(e.key!=='Escape'||e.defaultPrevented||e.target===Q||document.documentElement.dataset.view!=='atlas')return;
 if(!NAVEL.classList.contains('open'))return;
 e.preventDefault();
 closeMap();
 atlasToggle.focus({preventScroll:true});
});""")
S = one(S, r"""document.getElementById('tree').innerHTML=`<div class="res">${out.length?out.map(e=>e.f?`<a href="#${e.k}~${encodeURI(e.f)}"><code>${esc(e.f)}</code>${esc(e.ti)}</a>`:`<a href="#${e.k}"><b>${esc(e.ti)}</b><span>${esc(e.part)}</span></a>`).join(''):'<p class="none">No matches.</p>'}</div>`}""",
        r"""const tree=document.getElementById('tree'),results=document.createElement('div');
results.className='res';
results.innerHTML=out.length?out.map(e=>e.f?`<a href="#${e.k}~${encodeURI(e.f)}"><code>${esc(e.f)}</code>${esc(e.ti)}</a>`:`<a href="#${e.k}"><b>${esc(e.ti)}</b><span>${esc(e.part)}</span></a>`).join(''):'<p class="none">No matches.</p>';
tree.replaceChildren(...tree.querySelectorAll(':scope > a.intro'),results)}""")
S = one(S, r"""addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;if(e.key==='/'&&document.activeElement!==Q){e.preventDefault();openS();return}""",
        r"""addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey||e.shiftKey||document.documentElement.dataset.view!=='atlas')return;""")

scripts = ''.join('<script' + (' id="report-tables"' if name == 'report-tables.js' else '') + '>'
                  + asset(name).rstrip('\n') + '</script>'
                  for name in ('ledger.js', 'report-tables.js', 'report.js'))
S = one(S, '</body>', scripts + asset('shortcut-guide.html') + asset('atmosphere.html').replace('/* SOLAR */', asset('solar.js')).rstrip()
        + asset('wind-scene.html').rstrip() + '<script id="wind-script">' + asset('wind-scene.js') + '</script></body>')
S = S.rstrip() + '\n'

# Validate the final page before writing anything.
ids = re.findall(r'\sid="([^"]+)"', re.sub(r'<script.*?</script>', '', S, flags=re.S))
assert len(ids) == len(set(ids)), 'duplicate page id'
assert all(a in ids for a in re.findall(r'href="#(report-[^"]+)"', S)), 'unresolved report anchor'
links = re.findall(r'class="alink" href="#([^"]+)"', RMAIN)
assert len(links) == 289 and set(links) == set(cards), 'unresolved or missing report links'
assert RMAIN.count('class="twx"') == 19 and RMAIN.count('class="pg"') == 9
assert RMAIN.count('class="clink"') == 24
assert MAIN.count('<tr role="row"') == 280
assert S.count('id="view-cycle"') == 1 and S.count('class="vs ') == 3
assert 'Table preview' not in S
assert all(ids.count(i) == 1 for i in ('atmosphere', 'weather-menu', 'atmosphere-css'))
assert S.count('role="menuitemradio"') == 4
assert all(ids.count(i) == 1 for i in ('wind-button', 'wind-panel', 'wind-play', 'wind-stop', 'wind-controls', 'wind-volume', 'wind-css', 'sky-locate', 'sky-hours'))
files = HERE.parent / 'report/file-list.tsv'
if not (HERE / 'file-list.tsv').exists() or (HERE / 'file-list.tsv').read_bytes() != files.read_bytes():
    shutil.copy(files, HERE / 'file-list.tsv')
(HERE / 'index.html').write_text(S)
print('Built site/index.html. 9 report pages, 19 tables, 289 links to 117 Atlas cards, 280 Ledger rows.')
