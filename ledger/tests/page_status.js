// Step 4 test: the page fills Status and the counts line from the status file, and falls back on any failure.
// Uses the running server on 127.0.0.1:8765 (not started here). The status URL is answered by Playwright routes.
const { chromium } = require('/Users/oakgroup/.npm/_npx/9833c18b2d85bc59/node_modules/playwright');
const fs = require('fs'), path = require('path');
const SRC = 'https://pq-ledger.estmcmxci.co/status.json';
const SAMPLE = JSON.parse(fs.readFileSync(path.join(__dirname, '../../site/status-sample.json'), 'utf8'));
const PAGES = { standalone: 'http://127.0.0.1:8765/index.html', joined: 'http://127.0.0.1:8765/_site/index.html#ledger' };
const BASE = { retired: 'Retired', not_yet_deployed: 'Not yet deployed', published_only: 'Published only' };
const clone = o => JSON.parse(JSON.stringify(o));
const bad = {
  'network error': r => r.abort(),
  'HTTP 500': r => r.fulfill({ status: 500, body: 'x' }),
  'not JSON': r => r.fulfill({ status: 200, contentType: 'application/json', body: '{oops' }),
  'schema 2': r => r.fulfill({ json: { ...clone(SAMPLE), schema: 2 } }),
  'unknown row': r => { const d = clone(SAMPLE); d.rows['ensdomains/x/y.sol'] = { status: 'not_started', evidence: {} }; d.counts.not_started++; r.fulfill({ json: d }); },
  'counts differ from rows': r => { const d = clone(SAMPLE); d.counts.merged++; r.fulfill({ json: d }); },
  'in progress with no PR': r => { const d = clone(SAMPLE); const k = Object.keys(d.rows).find(k => d.rows[k].status === 'in_progress'); d.rows[k].evidence = {}; r.fulfill({ json: d }); },
};
let fails = 0; const ok = (name, c, info = '') => { console.log((c ? 'PASS ' : 'FAIL ') + name + (c ? '' : ' ' + info)); fails += !c; };
const read = p => p.evaluate(() => { const R = document.querySelector('#lmain') || document.querySelector('#main');
  return { cells: [...R.querySelectorAll('tr[data-p]')].map(tr => { const p = tr.dataset.p; return [p.startsWith('Public ENS websites/') ? p.slice(20) : p, tr.querySelector('.stv').textContent, [...tr.querySelectorAll('.stv a')].map(a => a.href)]; }),
    live: R.querySelector('#llive'), liveHidden: R.querySelector('#llive').hidden, liveText: R.querySelector('#llive').textContent, liveBoxes: R.querySelector('#llive').getClientRects().length }; });
(async () => {
  const b = await chromium.launch({ channel: 'chrome', headless: true });
  for (const [pname, url] of Object.entries(PAGES)) {
    // success
    let p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/status\.json|Failed to load resource/.test(m.text()) && errs.push(m.text()));
    await p.route(SRC, r => r.fulfill({ json: SAMPLE, headers: { 'access-control-allow-origin': '*' } }));
    await p.goto(url); await p.waitForFunction(() => { const l = document.querySelector('#llive'); return l && l.textContent; }, null, { timeout: 5000 }).catch(() => {});
    let s = await read(p);
    ok(`${pname}: 280 rows on the page`, s.cells.length === 280, s.cells.length);
    const want = ([id, text, links]) => { const r = SAMPLE.rows[id]; if (!r) return false; if (BASE[r.status]) return text === BASE[r.status];
      const w = { not_started: 'not started', in_progress: 'in progress', merged: 'merged', deployed: 'deployed' }[r.status];
      const prs = (r.evidence.prs || []).map(x => x.url); return text === [w, ...prs.map(u => '#' + u.split('/').pop())].join(' ') && JSON.stringify(links) === JSON.stringify(prs); };
    const wrong = s.cells.filter(c => !want(c));
    ok(`${pname}: every Status cell matches the sample`, !wrong.length, JSON.stringify(wrong.slice(0, 2)));
    const used = new Set(s.cells.map(([id]) => SAMPLE.rows[id].status));
    ok(`${pname}: the sample shows every status on the page`, used.size === 7, [...used]);
    const tally = {}; s.cells.forEach(([id]) => { const st = SAMPLE.rows[id].status; tally[st] = (tally[st] || 0) + 1; });
    const m = s.liveText.match(/in progress: (\d+)merged: (\d+)deployed: (\d+)last update: (.+)$/);
    ok(`${pname}: counts line stays hidden (decision 127) and its text equals the row sums`, s.liveHidden && !s.liveBoxes && m && +m[1] === tally.in_progress && +m[2] === tally.merged && +m[3] === tally.deployed, s.liveText);
    ok(`${pname}: no script error`, !errs.length, errs.join(' | '));
    await p.close();
    // failures
    for (const [cname, h] of Object.entries(bad)) {
      p = await b.newPage(); await p.route(SRC, h); await p.goto(url);
      await p.waitForFunction(() => [...document.querySelectorAll('tr[data-p] .stv')].some(c => c.textContent === 'unavailable'), null, { timeout: 5000 }).catch(() => {});
      s = await read(p);
      const off = s.cells.filter(([id, t]) => { const b0 = SAMPLE.rows[id] && BASE[SAMPLE.rows[id].status]; return b0 ? t !== b0 : t !== 'unavailable'; });
      ok(`${pname} / ${cname}: rows stay, Status "unavailable" except audit chips, counts line hidden`, s.cells.length === 280 && !off.length && s.liveHidden && !s.liveBoxes, JSON.stringify(off.slice(0, 2)));
      await p.close();
    }
  }
  // the atlas view of the joined page still works
  const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.route(SRC, r => r.abort()); await p.goto('http://127.0.0.1:8765/_site/index.html#A1-T2'); await p.waitForTimeout(500);
  const a = await p.evaluate(() => ({ view: document.documentElement.dataset.view, card: !!document.querySelector('#card aside.callout'), lmainShown: getComputedStyle(document.getElementById('lmain')).display !== 'none' }));
  ok('joined page atlas view: card renders, ledger hidden, no script error', a.view === 'atlas' && a.card && !a.lmainShown && !errs.length, JSON.stringify(a) + errs.join('|'));
  await b.close(); process.exit(fails ? 1 : 0);
})();
