'use strict';
// Builds pdf/ens-pq-audit-report.pdf from report/index.html. The report only: no Atlas, no Ledger.
// Run: node pdf/build_pdf.cjs        (needs Playwright's Chromium and poppler's pdftotext and pdfinfo)
// The text is the report page's own text. This script changes no text; it removes the 117 Atlas links
// (the Atlas is not in the PDF), adds a cover and a contents page, and sets the Steg print design.
// Set ATLAS_BASE (for example https://enspq.eth.limo/) to keep the Atlas links as outside links.
const fs = require('fs'), path = require('path'), cp = require('child_process');
const HERE = __dirname, ROOT = path.resolve(HERE, '..');
const PW = process.env.PW_PATH || '/Users/oakgroup/.npm/_npx/9833c18b2d85bc59/node_modules/playwright';
const EXE = process.env.CHROME_EXE || '/Users/oakgroup/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell';
const ATLAS_BASE = process.env.ATLAS_BASE || '';
const TITLE = 'ENS Post-Quantum Audit Report';
// The date on the cover is the build date; set REPORT_DATE (for example 'December 19, 2026') to fix it.
const DATE = process.env.REPORT_DATE || new Date().toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' });
const OUT_PDF = path.join(HERE, 'ens-pq-audit-report.pdf');
const WORK = path.join(HERE, 'build');
fs.mkdirSync(WORK, { recursive: true });

const strip = (s) => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/\s+/g, ' ').trim();
const b64 = (buf) => Buffer.from(buf).toString('base64');

const src = fs.readFileSync(path.join(ROOT, 'report', 'index.html'), 'utf8');
const mainHtml = src.match(/<main id="main">([\s\S]*?)<\/main>/)[1];
const logoSvg = src.match(/<svg viewBox="108 946 5492 1013"[\s\S]*?<\/svg>/)[0];
const ensSvg = fs.readFileSync(path.join(HERE, 'ens-wordmark.svg'));
const geist = fs.readFileSync(path.join(ROOT, 'site', 'fonts', 'geist-latin.woff2'));
const footerLogo = 'data:image/svg+xml;base64,' + b64(logoSvg.replace('<svg ', '<svg width="76" height="14" fill="#5d594f" '));

// sections
const secs = [];
const re = /<section id="([^"]+)" class="pg">([\s\S]*?)<\/section>/g;
let m;
while ((m = re.exec(mainHtml))) {
  let inner = m[2];
  inner = inner.replace(/<a class="alink" href="(#[^"]*)">([\s\S]*?)<\/a>/g, function (_, h, t) { return ATLAS_BASE ? '<a href="' + ATLAS_BASE + h + '">' + t + '</a>' : t; });
  // a table of more than 9 rows (header and total included) may break across pages; shorter ones stay whole
  inner = inner.replace(/<div class="twx"([^>]*)>([\s\S]*?)<\/table>/g, function (all, attrs, rest) { const rows = (rest.match(/<tr[ >]/g) || []).length; return '<div class="twx' + (rows > 9 ? ' big' : '') + '"' + attrs + '>' + rest + '</table>'; });
  // a header cell takes the number class when the first body cell of its column has it, so the header lines up with its numbers
  inner = inner.replace(/<table([^>]*)>([\s\S]*?)<\/table>/g, function (all, attrs, rest) {
    const th = rest.match(/<thead>[\s\S]*?<\/thead>/); const body = rest.match(/<tbody[^>]*>\s*<tr>([\s\S]*?)<\/tr>/);
    if (!th || !body || /colspan/.test(body[1])) return all;
    const heads = th[0].match(/<th[^>]*>/g) || [], cells = body[1].match(/<t[dh][^>]*>/g) || [];
    if (heads.length !== cells.length) return all;
    let i = 0;
    const t2 = th[0].replace(/<th([^>]*)>/g, function (mm, a) { const num = /class="?num/.test(cells[i++]); if (!num || /class="[^"]*\bn\b/.test(a)) return mm; return /class="/.test(a) ? mm.replace('class="', 'class="n ') : '<th' + a + ' class="n">'; });
    return '<table' + attrs + '>' + rest.replace(th[0], t2) + '</table>';
  });
  const title = strip(inner.match(/<h2>([\s\S]*?)<\/h2>/)[1]);
  const h3n = (inner.match(/<h3[ >]/g) || []).length;
  const h3s = [...inner.matchAll(/<h3 id="([^"]+)">([\s\S]*?)<\/h3>/g)].map((x) => ({ id: x[1], title: strip(x[2]) }));
  if (h3s.length !== h3n) throw new Error('an h3 has no id in section ' + m[1]);
  secs.push({ id: m[1], title: title, h3s: h3s, html: inner });
}
if (secs.length !== 9) throw new Error('expected 9 sections, found ' + secs.length);
// The author is the name the report's own Disclosure gives ("<name>.eth wrote this report.")
const am = mainHtml.match(/([A-Za-z0-9-]+\.eth) wrote this report\./);
if (!am) throw new Error('the Disclosure does not name the author');
const AUTHOR = am[1];
const entries = [];
secs.forEach((s) => { entries.push({ id: s.id, title: s.title, lvl: 2 }); s.h3s.forEach((h) => entries.push({ id: h.id, title: h.title, lvl: 3 })); });

function buildHtml(pn, total) {
  const css = fs.readFileSync(path.join(HERE, 'print.css'), 'utf8').replace(/__LOGO_URI__/g, footerLogo).replace(/__TOTAL__/g, String(total));
  const named = secs.map((s) => '@page s-' + s.id + '{@top-left{content:"' + s.title.toUpperCase() + '"}}').join('\n');
  const font = '@font-face{font-family:Geist;src:url(data:font/woff2;base64,' + b64(geist) + ') format("woff2");font-weight:400 700}';
  const toc = entries.map((e) => '<li class="l' + e.lvl + '"><a href="#' + e.id + '"><span class="t">' + e.title + '</span><span class="d"></span><span class="pn">' + (pn[e.id] || '00') + '</span></a></li>').join('');
  const cover = '<div class="cover"><div class="logo">' + logoSvg + '</div><div class="mid"><p class="title">ENS Post-Quantum Audit Report</p><div class="stamp">Built for<img alt="ENS" src="data:image/svg+xml;base64,' + b64(ensSvg) + '"></div></div><div class="meta"><div><span class="k">Author</span><span class="v">' + AUTHOR + '</span></div><div><span class="k">Date</span><span class="v">' + DATE + '</span></div></div></div>';
  const body = secs.map((s) => '<section id="' + s.id + '" class="pg" style="page:s-' + s.id + '">' + s.html + '</section>').join('\n');
  return '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>' + TITLE + '</title><style>' + font + '\n' + css + '\n' + named + '</style></head><body>' + cover + '<section id="contents" class="toc-page"><h2>Contents</h2><ol class="toc">' + toc + '</ol></section>\n' + body + '</body></html>';
}

async function render(html, out) {
  const { chromium } = require(PW);
  const f = path.join(WORK, 'report.print.html');
  fs.writeFileSync(f, html);
  const b = await chromium.launch({ executablePath: EXE, headless: true });
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', (e) => errs.push(String(e)));
  await p.goto('file://' + f, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: out, preferCSSPageSize: true, printBackground: true, outline: true, tagged: true });
  await b.close();
  if (errs.length) throw new Error('page errors: ' + errs.join(' | '));
}
const pages = (pdf) => cp.execFileSync('pdftotext', ['-layout', pdf, '-'], { encoding: 'utf8', maxBuffer: 1 << 28 }).split('\f').filter((x, i, a) => i < a.length - 1 || x.trim());
const pageCount = (pdf) => Number(cp.execFileSync('pdfinfo', [pdf], { encoding: 'utf8' }).match(/Pages:\s+(\d+)/)[1]);
function mapPages(pdf) {
  const pg = pages(pdf).map((t) => t.split('\n').map((l) => l.trim()));
  const pn = {}; let cur = 2; // 0-based index of page 3; the cover and the contents come before it
  entries.forEach((e) => {
    let hit = -1;
    for (let p = cur; p < pg.length && hit < 0; p++) {
      if (pg[p].some((l) => l === e.title || (l.length >= 14 && e.title.startsWith(l)))) hit = p;
    }
    if (hit < 0) throw new Error('heading not found in the PDF: ' + e.title);
    pn[e.id] = hit + 1; cur = hit;
  });
  return pn;
}

(async () => {
  const p1 = path.join(WORK, 'pass1.pdf');
  await render(buildHtml({}, 0), p1);
  const n1 = pageCount(p1), pn1 = mapPages(p1);
  await render(buildHtml(pn1, n1), OUT_PDF);
  const n2 = pageCount(OUT_PDF), pn2 = mapPages(OUT_PDF);
  const same = n1 === n2 && entries.every((e) => pn1[e.id] === pn2[e.id]);
  // every in-document link must land on an id
  const html = buildHtml(pn2, n2);
  const ids = new Set([...html.matchAll(/ id="([^"]+)"/g)].map((x) => x[1]));
  const bad = [...new Set([...html.matchAll(/href="#([^"]+)"/g)].map((x) => x[1]))].filter((h) => !ids.has(h));
  try { fs.unlinkSync(p1); } catch (e) { /* the first pass is a scratch file */ }
  console.log(JSON.stringify({ pdf: OUT_PDF, pages: n2, entries: entries.length, stable: same, unresolvedLinks: bad, firstPages: entries.filter((e) => e.lvl === 2).map((e) => e.title + ' p' + pn2[e.id]) }, null, 1));
  if (!same || bad.length) process.exit(1);
})().catch((e) => { console.log('ERR', e.message); process.exit(1); });
