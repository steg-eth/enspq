// Step 5-7 test: the Worker with mocked GitHub, chain, trigger sources and KV. No network, no wrangler.
import { build, parties, selfCheck, watchedText, changedOldRanges, locateBlocks, lineHashes, findAnchor, exposedRemoved } from '../src/core.js';
import worker, { run, DATA } from '../src/index.js';
import { execFileSync } from 'node:child_process';
import { writeFileSync, mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
let fails = 0; const ok = (n, c, info = '') => { console.log((c ? 'PASS ' : 'FAIL ') + n + (c ? '' : '  ' + info)); fails += !c; };
const clone = o => JSON.parse(JSON.stringify(o));
const NOW = new Date('2026-12-15T12:00:00Z');
const TOKEN = 'test-token-not-real', RPC = 'https://rpc.test.invalid/';
const kv = () => { const m = new Map(); return { m, get: async (k, t) => m.has(k) ? (t === 'json' ? JSON.parse(m.get(k)) : m.get(k)) : null, put: async (k, v) => { m.set(k, v); } }; };
const checkPy = doc => { const d = mkdtempSync(join(tmpdir(), 'st-')); const f = join(d, 's.json'); writeFileSync(f, JSON.stringify(doc));
  try { execFileSync('python3', [join(HERE, '../../tools/check_status.py'), f], { stdio: 'pipe' }); return ''; } catch (e) { return e.stdout.toString(); } };

// ---- mock world ----
const IX = DATA.index.rows, by = id => IX.find(r => r.id === id);
const pick = (f, n = 0) => IX.filter(f)[n].id;
const noBase = r => !r.baseline;
const R = {
  A: pick(r => noBase(r) && r.update_path === 'operator-config', 0), B: pick(r => noBase(r) && r.update_path === 'operator-config', 1),
  C: pick(r => noBase(r) && r.update_path === 'app-release', 0), D: pick(r => noBase(r) && r.update_path === 'app-release', 1),
  E: pick(r => noBase(r) && r.update_path === 'app-release', 2), F: pick(r => noBase(r) && r.update_path === 'dao-swappable', 0),
  G: pick(r => noBase(r) && r.update_path === 'dao-swappable', 1), H: pick(r => r.baseline === 'retired'),
  I: pick(r => noBase(r) && r.update_path === 'operator-config', 2), J: pick(r => noBase(r) && r.update_path === 'operator-config', 3),
  K: pick(r => noBase(r) && r.update_path === 'redeploy', 0), L: pick(r => noBase(r) && r.update_path === 'redeploy', 1),
  M: pick(r => noBase(r) && r.update_path === 'redeploy', 2), N: pick(r => noBase(r) && r.update_path === 'app-release', 3),
  W: pick(r => noBase(r) && r.update_path === 'user-wallet', 0), X: pick(r => noBase(r) && r.update_path === 'app-release', 4),
  Q: pick(r => noBase(r) && r.update_path === 'redeploy', 3),
};
const pr = n => `https://github.com/ensdomains/test-repo/pull/${n}`;
const PRS = { // n: [pull json, reviews json]
  1: [{ state: 'open', merged_at: null, author_association: 'MEMBER' }, []],
  2: [{ state: 'open', merged_at: null, author_association: 'NONE' }, []],
  3: [{ state: 'open', merged_at: null, author_association: 'NONE' }, [{ author_association: 'MEMBER', state: 'COMMENTED' }]],
  4: [{ state: 'open', merged_at: null, author_association: 'CONTRIBUTOR' }, [{ author_association: 'COLLABORATOR', state: 'APPROVED' }]],
  5: [{ state: 'open', merged_at: null, author_association: 'NONE' }, [{ author_association: 'CONTRIBUTOR', state: 'APPROVED' }]],
  6: [{ state: 'closed', merged_at: '2026-12-01T00:00:00Z', author_association: 'NONE' }, []],
  7: [{ state: 'closed', merged_at: null, author_association: 'MEMBER' }, []],
  8: [{ state: 'closed', merged_at: '2026-12-01T00:00:00Z', author_association: 'MEMBER' }, []],
  9: 500, 10: 500,
};
for (const n of [11, 12, 13, 14, 15, 16, 17, 18, 19]) PRS[n] = [{ state: 'closed', merged_at: '2026-12-02T00:00:00Z', author_association: 'MEMBER' }, []];
const links = [[R.A, 1, 'opened'], [R.B, 2, 'opened'], [R.C, 3, 'reviewed'], [R.D, 4, 'approved'], [R.E, 5, 'approved'], [R.F, 6, 'merged'],
  [R.G, 7, 'opened'], [R.H, 8, 'merged'], [R.I, 9, 'opened'], [R.J, 10, 'opened'], [R.K, 11, 'merged'], [R.L, 12, 'merged'], [R.M, 13, 'merged'],
  [R.N, 14, 'merged'], [R.W, 15, 'merged'], [R.X, 16, 'merged'], [R.Q, 17, 'merged']].map(([row, n, c]) => ({ row, pr: pr(n), counts_by: c, linked_on: '2026-12-15' }));
const SEL = '0x12345678';
const checks = [
  { row: R.K, approved_on: '2026-12-15', chain: 'mainnet', target_secret: 'CHECK_K', selector: SEL, args: [{ type: 'uint8', value: 18 }], expect: { nonzero: true }, sentence: 'The oracle returns a verifier for algorithm 18.' },
  { row: R.L, approved_on: '2026-12-15', chain: 'mainnet', target_secret: 'CHECK_L', selector: SEL, args: [], expect: { equals: '7' }, sentence: 'The contract reports version 7.' },
  { row: R.M, approved_on: null, chain: 'mainnet', target_secret: 'CHECK_M', selector: SEL, args: [], expect: { nonzero: true }, sentence: 'Not approved yet, so never called.' },
  { row: R.N, approved_on: '2026-12-15', chain: 'mainnet', target_secret: 'CHECK_N', selector: SEL, args: [], expect: { nonzero: true }, sentence: 'An app-release row takes no chain check.' },
  { row: R.Q, approved_on: '2026-12-15', chain: 'mainnet', target_secret: 'CHECK_MISSING', selector: SEL, args: [], expect: { nonzero: true }, sentence: 'The secret for this check is not set.' },
];
const marks = [{ row: R.X, marked_on: '2026-12-14', sentence: 'The owner saw the release live.' }, { row: R.W, marked_on: '2026-12-14', sentence: 'A wallet row must never show deployed.' },
  { row: R.A, marked_on: '2026-12-14', sentence: 'Not merged, so this mark must not count.' }];
const T = clone(DATA.triggers); const tp = p => T.triggers.find(t => t.party === p);
// the mock world starts from unset triggers (the approved values are tested against the real data above)
for (const t of T.triggers) { delete t.url; delete t.urls; delete t.eip; delete t.mnemonics; delete t.part; if (t.kind === 'eip') t.eip = null; else if (t.kind === 'iana') t.mnemonics = []; else t.url = null; }
Object.assign(tp('the DNS root'), { kind: 'iana', mnemonics: [] }); delete tp('the DNS root').url;
tp('Ethereum').eip = 9999; tp('the DNS root').mnemonics = ['MLDSA44']; tp('Base').url = 'https://watch.test.invalid/base';
const confirms = { schema: 1, confirmed: [{ party: 'Linea', confirmed_on: '2026-12-15' }] };
const calls = [];
const world = { eip: 'Final', base: 'v1', rpc: { [`k`]: '0x' + '0'.repeat(63) + '1', l: '0x' + '0'.repeat(63) + '7' } };
const http = async (url, init = {}) => {
  calls.push({ url, method: init.method, auth: !!init.headers?.Authorization, body: init.body });
  const j = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json' } });
  let m;
  if ((m = /^https:\/\/api\.github\.com\/repos\/ensdomains\/test-repo\/pulls\/(\d+)(\/reviews)?/.exec(url))) {
    const v = PRS[m[1]]; if (v === 500) return j({}, 500); return j(m[2] ? v[1] : v[0]);
  }
  if (url === RPC) { const to = JSON.parse(init.body).params[0].to; return j({ jsonrpc: '2.0', id: 1, result: to === 'K-TARGET' ? world.rpc.k : to === 'L-TARGET' ? world.rpc.l : '0x' + '0'.repeat(64) }); }
  if (url.startsWith('https://raw.githubusercontent.com/ethereum/EIPs/master/EIPS/eip-9999.md')) return new Response(`---\neip: 9999\nstatus: ${world.eip}\n---\n`);
  if (url.startsWith('https://www.iana.org/')) return new Response('Number,Description,Mnemonic\n8,RSA/SHA-256,RSASHA256\n99,ML-DSA-44,MLDSA44\n');
  if (url === 'https://watch.test.invalid/base') return new Response(world.base);
  return new Response('unexpected', { status: 599 });
};
const env = { GITHUB_TOKEN: TOKEN, RPC_URL: RPC, CHECK_K: 'K-TARGET', CHECK_L: 'L-TARGET', CHECK_N: 'N-TARGET' };
const data = { ...DATA, links: { schema: 1, links }, checks: { schema: 1, checks }, marks: { schema: 1, marks }, triggers: T, confirms, blocks: null };

// ---- 1. the real (empty) data ----
{
  const e = { ...env, STATUS_KV: kv() };
  const out = await run(e, http, NOW);
  const s = JSON.parse(e.STATUS_KV.m.get('status.json'));
  const base = IX.filter(r => r.baseline).length;
  ok('real data: status written; every row not_started or its audit baseline', s.counts.not_started === IX.length - base && s.counts.in_progress + s.counts.merged + s.counts.deployed === 0, JSON.stringify(s.counts));
  ok('real data: passes check_status.py', checkPy(s) === '', checkPy(s));
  const allowed = new Set(DATA.triggers.triggers.flatMap(t => t.kind === 'eip' && t.eip ? [`https://raw.githubusercontent.com/ethereum/EIPs/master/EIPS/eip-${t.eip}.md`] : t.kind === 'watch' && t.urls ? t.urls.map(u => u.url) : t.kind === 'watch' && t.url ? [t.url] : t.kind === 'iana' && t.mnemonics?.length ? ['https://www.iana.org/assignments/dns-sec-alg-numbers/dns-sec-alg-numbers-1.csv'] : []));
  const gh = calls.filter(c => c.url.startsWith('https://api.github.com/search/issues?q=repo%3Aensdomains%2F'));
  const rest = calls.filter(c => !gh.includes(c));
  ok('real data: trigger calls go only to the approved sources, GET, no token', rest.every(c => allowed.has(c.url) && c.method === 'GET' && !c.auth) && new Set(rest.map(c => c.url)).size === allowed.size, rest.map(c => c.url).join(' '));
  ok('real data: the code-block search reads GitHub only, GET, with the read-only token, in ensdomains repositories', gh.length >= 1 && gh.every(c => c.method === 'GET' && c.auth));
}
// ---- 2. a full run on the mock world ----
const prevKV = kv();
await prevKV.put('last', JSON.stringify({ status: { rows: { [R.I]: { status: 'in_progress', evidence: { prs: [{ url: pr(9), state: 'open', counted_by: 'opened' }] } } } }, state: { watch: { Base: 'old-hash' } } }));
const e2 = { ...env, STATUS_KV: prevKV };
const out = await run(e2, http, NOW, data);
const S = out.status, st = id => S.rows[id].status, flags = out.flags.map(f => f.msg).join('\n');
ok('PR opened by a MEMBER counts: in_progress', st(R.A) === 'in_progress');
ok('PR by a stranger with no maintainer action: not counted, flagged', st(R.B) === 'not_started' && /pull\/2 does not count/.test(flags));
ok('a MEMBER review counts as reviewed', st(R.C) === 'in_progress' && S.rows[R.C].evidence.prs[0].counted_by === 'reviewed');
ok('a COLLABORATOR approval counts as approved', st(R.D) === 'in_progress' && S.rows[R.D].evidence.prs[0].counted_by === 'approved');
ok('a CONTRIBUTOR approval does not count', st(R.E) === 'not_started');
ok('a merged PR always counts, any author', st(R.F) === 'merged');
ok('a PR closed without merge does not count', st(R.G) === 'not_started');
ok('a merged PR on a retired row shows merged', st(R.H) === 'merged');
ok('GitHub error with a last reading: kept and flagged', st(R.I) === 'in_progress' && /pull\/9: GitHub 500; kept/.test(flags));
ok('GitHub error with no last reading: lower status, flagged', st(R.J) === 'not_started' && /pull\/10: GitHub 500$/m.test(flags));
ok('approved chain check passes: deployed by chain_check', st(R.K) === 'deployed' && S.rows[R.K].evidence.deployed.by === 'chain_check');
ok('chain check equals 7: deployed', st(R.L) === 'deployed');
ok('unapproved chain check never runs: merged', st(R.M) === 'merged' && !calls.some(c => c.url === RPC && JSON.parse(c.body).params[0].to === 'M-TARGET'));
ok('chain check on an app-release row is skipped and flagged', st(R.N) === 'merged' && /takes no chain check/.test(flags));
ok('chain check with its secret unset: merged, flagged', st(R.Q) === 'merged' && /CHECK_MISSING is not set/.test(flags));
ok('owner mark on a merged app-release row: deployed by owner_mark', st(R.X) === 'deployed' && S.rows[R.X].evidence.deployed.by === 'owner_mark');
ok('owner mark on a wallet-upgrade row: merged, flagged', st(R.W) === 'merged' && /never shows deployed/.test(flags));
ok('owner mark on a row with no merged PR: ignored, flagged', st(R.A) === 'in_progress' && /no merged pull request counts/.test(flags));
const only = p => IX.filter(r => r.gate.kind === 'o' && JSON.stringify(parties(r.gate.waits_on)) === JSON.stringify(p)).map(r => r.id);
const eth = only(['Ethereum']), dns = only(['the DNS root']), lin = only(['Linea']), ethLin = only(['Ethereum', 'Linea']), dnsZone = only(['the DNS root', 'DNS zone owners']);
ok('EIP Final: rows that wait only on Ethereum fire, with the EIP link', eth.length > 0 && eth.every(id => S.rows[id].trigger?.source === 'eip' && S.rows[id].trigger.link === 'https://eips.ethereum.org/EIPS/eip-9999'), eth.length);
ok('IANA lists the algorithm: rows that wait only on the DNS root fire, with the IANA link', dns.length > 0 && dns.every(id => S.rows[id].trigger?.source === 'iana' && /iana\.org/.test(S.rows[id].trigger.link)));
ok('a row with one party not fired does not fire', dnsZone.length > 0 && dnsZone.every(id => !S.rows[id].trigger));
ok('owner-confirmed party: fired, no link', lin.length > 0 && lin.every(id => S.rows[id].trigger?.source === 'owner' && S.rows[id].trigger.link === null));
ok('EIP + owner-confirmed parties: fired as owner, no link', ethLin.length > 0 && ethLin.every(id => S.rows[id].trigger?.source === 'owner' && S.rows[id].trigger.link === null));
ok('watched source changed: flag only, no row changes', /Base: the watched source changed/.test(flags) && only(['Base']).every(id => !S.rows[id]?.trigger));
ok('no row with an ENS-role Gate has a trigger', IX.filter(r => r.gate.kind !== 'o').every(r => !S.rows[r.id].trigger));
ok('output passes check_status.py', checkPy(S) === '', checkPy(S));
ok('status and last written to KV; flags kept apart from the served file', prevKV.m.has('status.json') && JSON.parse(prevKV.m.get('flags')).length === out.flags.length && !prevKV.m.get('status.json').includes('flags'));
ok('the token goes only to api.github.com', calls.filter(c => c.auth).every(c => c.url.startsWith('https://api.github.com/')) && calls.some(c => c.auth));
ok('every call is a GET, except eth_call to the RPC', calls.every(c => c.method === 'GET' || (c.url === RPC && c.method === 'POST' && JSON.parse(c.body).method === 'eth_call')));
ok('no secret value in the status file or the flags', ![TOKEN, RPC, 'K-TARGET', 'L-TARGET'].some(v => prevKV.m.get('status.json').includes(v) || prevKV.m.get('flags').includes(v)));
// ---- 3. EIP still Draft: nothing fires; the watched source unchanged: no flag ----
{
  world.eip = 'Draft'; const k3 = kv(); await k3.put('last', prevKV.m.get('last'));
  const o3 = await run({ ...env, STATUS_KV: k3 }, http, NOW, data);
  ok('EIP Draft: Ethereum rows do not fire', eth.every(id => !o3.status.rows[id].trigger));
  ok('watched source unchanged: no flag', !o3.flags.some(f => /Base: the watched/.test(f.msg)));
  world.eip = 'Final';
}
// ---- 4. a broken output is never published ----
{
  const bad = clone(data); bad.index = clone(DATA.index); bad.index.rows[0].id = 'ensdomains/x/0x' + 'ab'.repeat(20);
  const k4 = kv(); await k4.put('status.json', '{"old":1}');
  const o4 = await run({ ...env, STATUS_KV: k4 }, http, NOW, bad);
  ok('self-check failure: the last good file stays, the owner is flagged', k4.m.get('status.json') === '{"old":1}' && /self-check/.test(k4.m.get('flags')), o4.problems.join(';'));
}
// ---- 5. the fetch handler ----
{
  const k5 = kv(); await k5.put('status.json', '{"schema":1}'); const e5 = { STATUS_KV: k5 };
  const g = await worker.fetch(new Request('https://pq-ledger.estmcmxci.co/status.json'), e5);
  ok('GET /status.json: 200, JSON, CORS *', g.status === 200 && g.headers.get('access-control-allow-origin') === '*' && /json/.test(g.headers.get('content-type')) && await g.text() === '{"schema":1}');
  const o = await worker.fetch(new Request('https://pq-ledger.estmcmxci.co/status.json', { method: 'OPTIONS' }), e5);
  ok('OPTIONS: 204 with CORS', o.status === 204 && o.headers.get('access-control-allow-origin') === '*');
  const p = await worker.fetch(new Request('https://pq-ledger.estmcmxci.co/status.json', { method: 'POST', body: 'x' }), e5);
  ok('POST: 405', p.status === 405);
  const n = await worker.fetch(new Request('https://pq-ledger.estmcmxci.co/flags'), e5);
  ok('any other path (flags too): 404', n.status === 404);
  const z = await worker.fetch(new Request('https://pq-ledger.estmcmxci.co/status.json'), { STATUS_KV: kv() });
  ok('no status yet: 503 with CORS', z.status === 503 && z.headers.get('access-control-allow-origin') === '*');
}
ok('selfCheck catches a count off by one', selfCheck({ ...clone(S), counts: { ...S.counts, merged: S.counts.merged + 1 } }, DATA.index).length === 1);
// ---- watched part (owner, 2026-12-15: watch one part of a page that changes on every read) ----
ok('watchedText: no part gives the whole body', watchedText('abc', undefined) === 'abc');
ok('watchedText: the text between the markers, markers included', watchedText('x1 <main>A</main> t=9', { start: '<main>', end: '</main>' }) === '<main>A</main>');
ok('watchedText: a missing marker gives null', watchedText('x1 <main>A', { start: '<main>', end: '</main>' }) === null && watchedText('A</main>', { start: '<main>', end: '</main>' }) === null);
{
  const TP = clone(DATA.triggers); const g = TP.triggers.find(t => t.party === 'GitHub'); g.url = 'https://watch.test.invalid/gh'; g.part = { start: '<main>', end: '</main>' };
  let page = 'nonce=1 <main>RS256</main> t=1';
  const h2 = async url => url === 'https://watch.test.invalid/gh' ? new Response(page) : new Response('unexpected', { status: 599 });
  const d2 = { ...DATA, triggers: TP };
  const a1 = await build({ data: d2, prev: null, env: {}, http: h2, now: NOW });
  page = 'nonce=2 <main>RS256</main> t=2';
  const a2 = await build({ data: d2, prev: { status: a1.status, state: a1.state }, env: {}, http: h2, now: NOW });
  ok('watched part: noise outside the part gives no flag', !a2.flags.some(f => /GitHub:/.test(f.msg)), JSON.stringify(a2.flags));
  page = 'nonce=3 <main>RS256, ML-DSA</main> t=3';
  const a3 = await build({ data: d2, prev: { status: a2.status, state: a2.state }, env: {}, http: h2, now: NOW });
  ok('watched part: a change inside the part flags the owner, no row changes', a3.flags.some(f => /GitHub: the watched source changed/.test(f.msg)) && !Object.values(a3.status.rows).some(r => r.trigger));
  page = 'nonce=4 <div>moved</div>';
  const a4 = await build({ data: d2, prev: { status: a3.status, state: a3.state }, env: {}, http: h2, now: NOW });
  ok('watched part: markers gone flags "watched part not found" and keeps the last reading', a4.flags.some(f => /GitHub: watched part not found/.test(f.msg)) && a4.state.watch.GitHub === a3.state.watch.GitHub);
}
// ---- several sources for one party (owner, 2026-12-15) ----
{
  const TP = clone(DATA.triggers); const sc = TP.triggers.find(t => t.party === 'Scroll'); delete sc.url;
  sc.urls = [{ url: 'https://watch.test.invalid/s1' }, { url: 'https://watch.test.invalid/s2', part: { start: '<p>', end: '</p>' } }];
  const pg = { s1: 'one', s2: 'n=1 <p>two</p>' };
  const h3 = async url => { const k = url.split('/').pop(); return pg[k] === undefined ? new Response('unexpected', { status: 599 }) : pg[k] === 500 ? new Response('x', { status: 500 }) : new Response(pg[k]); };
  const d3 = { ...DATA, triggers: TP }; const only = re => f => re.test(f.msg);
  const b1 = await build({ data: d3, prev: null, env: {}, http: h3, now: NOW });
  ok('several sources: first read stores one hash per source, no flag', !b1.flags.some(only(/Scroll/)) && b1.state.watch['Scroll <https://watch.test.invalid/s1>'] && b1.state.watch['Scroll <https://watch.test.invalid/s2>']);
  pg.s2 = 'n=2 <p>two</p>';
  const b2 = await build({ data: d3, prev: { status: b1.status, state: b1.state }, env: {}, http: h3, now: NOW });
  ok('several sources: noise outside a part gives no flag', !b2.flags.some(only(/Scroll/)), JSON.stringify(b2.flags));
  pg.s1 = 'one, changed';
  const b3 = await build({ data: d3, prev: { status: b2.status, state: b2.state }, env: {}, http: h3, now: NOW });
  ok('several sources: a change in one source flags that source only, no row changes', b3.flags.filter(only(/Scroll/)).length === 1 && /s1 changed/.test(b3.flags.find(only(/Scroll/)).msg) && !Object.values(b3.status.rows).some(r => r.trigger));
  pg.s2 = 500;
  const b4 = await build({ data: d3, prev: { status: b3.status, state: b3.state }, env: {}, http: h3, now: NOW });
  ok('several sources: an error on one source flags it and keeps its last hash', b4.flags.some(only(/Scroll: https:\/\/watch.test.invalid\/s2: source 500/)) && b4.state.watch['Scroll <https://watch.test.invalid/s2>'] === b3.state.watch['Scroll <https://watch.test.invalid/s2>']);
}
// ---- pull requests found by the audited code blocks they change (owner, 2026-12-16) ----
{
  ok('diff ranges: a changed line maps to its old line', JSON.stringify(changedOldRanges('@@ -10,3 +10,3 @@\n a\n-b\n+B\n c')) === '[[11,11]]');
  ok('diff ranges: a pure insertion counts at the line it follows', JSON.stringify(changedOldRanges('@@ -10,2 +10,3 @@\n a\n+new\n b')) === '[[10,10]]');
  ok('diff ranges: two hunks give two ranges', changedOldRanges('@@ -1,1 +1,1 @@\n-x\n+y\n@@ -50,2 +50,1 @@\n-p\n-q').length === 2);
}
{
  const sha = async t => { const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t.replace(/\s+/g, ' ').trim())); return [...new Uint8Array(d)].map(x => x.toString(16).padStart(2, '0')).join(''); };
  const blockCode = 'function verify(bytes sig) {\n  address a = ecrecover(h, v, r, s);\n  return a == owner;\n}';
  const fileV1 = ['// header', 'pragma x;', '', blockCode, '', 'function other() {', '  return 1;', '}'].join('\n');   // block at lines 4-7, other at 9-11
  const fileMoved = ['// a new comment', '// another', fileV1].join('\n');                                            // block now at 6-9
  const rows = IX.filter(r => !r.baseline);
  const RA = rows[0].id, RB = rows[1].id;
  const lh = async t => (await sha(t)).slice(0, 16);
  const AH = [await lh('  address a = ecrecover(h, v, r, s);')];
  const blk = row => ({ row, id: 'x', header: 'function verify(bytes sig) {', lines: 4, norm_sha256: null, anchor: [1], anchor_hash: AH, tokens: ['ecrecover'], masked: false });
  const bi = { schema: 1, since: '2026-12-15T00:00:00Z', repos: { 'ensdomains/blk': { 'src/V.sol': [blk(RA)], 'src/Gone.sol': [{ ...blk(RB), header: 'function verify(bytes sig) {' }] } } };
  const h = await sha(blockCode); bi.repos['ensdomains/blk']['src/V.sol'][0].norm_sha256 = h; bi.repos['ensdomains/blk']['src/Gone.sol'][0].norm_sha256 = h;
  const loc = await locateBlocks(fileMoved, bi.repos['ensdomains/blk']['src/V.sol']);
  ok('locate: a block that moved is found by its exact content at its new lines', loc[0].at && loc[0].at.start === 6 && loc[0].at.exact);
  ok('anchor: the exposed line is found by its hash after the code moved', JSON.stringify(findAnchor(await lineHashes(fileMoved), [1], AH, loc[0].at)) === '[7]');
  const edited = fileV1.replace('function verify(bytes sig) {', 'function verify(bytes calldata sig, uint256 chainId) {');
  ok('anchor: found after the block header changed (an earlier non-PQ edit)', JSON.stringify(findAnchor(await lineHashes(edited), [1], AH, null)) === '[5]');
  ok('anchor: not found when the exposed line itself changed', findAnchor(await lineHashes(fileV1.replace('ecrecover(h, v, r, s)', 'verifyPQ(h, sig)')), [1], AH, null) === null);
  ok('name test: replacing the exposed call counts', exposedRemoved('@@ -5,1 +5,1 @@\n-  address a = ecrecover(h, v, r, s);\n+  bool ok = verifyMLDSA(h, sig);', [5], ['ecrecover']));
  ok('name test: editing arguments of the exposed call does not count (the #1910 case)', !exposedRemoved('@@ -5,1 +5,1 @@\n-  address a = ecrecover(h, v, r, s);\n+  address a = ecrecover(digest, v, r, s);', [5], ['ecrecover']));
  ok('name test: moving the call within the hunk does not count', !exposedRemoved('@@ -5,2 +5,2 @@\n-  address a = ecrecover(h, v, r, s);\n   x();\n+  address a = ecrecover(h, v, r, s);', [5], ['ecrecover']));
  ok('name test: a removed line off the anchor does not count', !exposedRemoved('@@ -9,1 +9,0 @@\n-  y = ecrecover(q);', [5], ['ecrecover']));
  ok('name test: whole names only (signMessage kept inside signMessageAsync is still a change)', exposedRemoved('@@ -5,1 +5,1 @@\n-  await signMessage(w, m)\n+  await signMessageAsync(w, m)', [5], ['signMessage']));
  ok('anchor: two equal copies and no block location: ambiguous', findAnchor(await lineHashes(fileV1 + '\n' + blockCode), [1], AH, null) === 'ambiguous');
  const P = { // number: [search item, pull, files, reviews]
    1: { assoc: 'MEMBER', files: [{ filename: 'src/V.sol', status: 'modified', patch: '@@ -5,1 +5,1 @@\n-  address a = ecrecover(h, v, r, s);\n+  bool ok = verifyPQ(h, sig);' }] },   // inside the block
    2: { assoc: 'MEMBER', files: [{ filename: 'src/V.sol', status: 'modified', patch: '@@ -10,1 +10,1 @@\n-  return 1;\n+  return 2;' }] },                                       // outside the block
    3: { assoc: 'NONE', merged: true, files: [{ filename: 'src/V.sol', status: 'modified', patch: '@@ -5,1 +5,1 @@\n-  address a = ecrecover(h, v, r, s);\n+  address a = recoverPQ(h, sig);' }] },   // merged, changes the exposed line
    9: { assoc: 'MEMBER', files: [{ filename: 'src/V.sol', status: 'modified', patch: '@@ -5,1 +5,1 @@\n-  address a = ecrecover(h, v, r, s);\n+  address a = ecrecover(digest, v, r, s);' }] },   // edits the exposed line, keeps the call
    8: { assoc: 'MEMBER', files: [{ filename: 'src/V.sol', status: 'modified', patch: '@@ -4,1 +4,1 @@\n-function verify(bytes sig) {\n+function verify(bytes calldata sig) {\n@@ -6,0 +7,1 @@\n   return a == owner;\n+  // note' }] },  // header and a comment: block changed, exposed line not
    4: { assoc: 'NONE', files: [{ filename: 'src/V.sol', status: 'modified', patch: '@@ -5,1 +5,1 @@\n-  address a = ecrecover(h, v, r, s);\n+  bool ok = verifyMLDSA(h, sig);' }] },                                                               // stranger, no maintainer action
    5: { assoc: 'CONTRIBUTOR', files: [{ filename: 'src/Gone.sol', status: 'removed' }] , reviews: [{ author_association: 'OWNER', state: 'APPROVED' }] },                            // file deleted, approved by owner
    6: { assoc: 'MEMBER', closed: true, files: [{ filename: 'src/V.sol', status: 'modified', patch: '@@ -5,1 +5,1 @@\n-x\n+y' }] },                                                // closed without merge
    7: { assoc: 'MEMBER', files: [{ filename: 'README.md', status: 'modified', patch: '@@ -1 +1 @@\n-a\n+b' }] },                                                                   // no audited file
  };
  const dc = [];
  const hd = async (url, init = {}) => {
    dc.push({ url, method: init.method, auth: !!init.headers?.Authorization });
    const j = o => new Response(JSON.stringify(o), { headers: { 'content-type': 'application/json' } }); let m;
    if (url.startsWith('https://api.github.com/search/issues')) return j({ items: Object.keys(P).map((n, i) => ({ number: +n, updated_at: `2026-12-16T00:00:0${i}Z` })) });
    if ((m = /\/repos\/ensdomains\/blk\/pulls\/(\d+)$/.exec(url))) { const p = P[m[1]]; return j({ number: +m[1], state: p.closed || p.merged ? 'closed' : 'open', merged_at: p.merged ? '2026-12-16T00:00:00Z' : null, author_association: p.assoc, base: { sha: 'base1' }, head: { sha: 'head' + m[1] } }); }
    if ((m = /\/pulls\/(\d+)\/files/.exec(url))) return j(P[m[1]].files);
    if ((m = /\/pulls\/(\d+)\/reviews/.exec(url))) return j(P[m[1]].reviews || []);
    if (url === 'https://raw.githubusercontent.com/ensdomains/blk/base1/src/V.sol') return new Response(fileV1);
    return new Response('unexpected', { status: 599 });
  };
  const dd = { ...DATA, blocks: bi, links: { schema: 1, links: [] }, checks: { schema: 1, checks: [] }, marks: { schema: 1, marks: [] }, triggers: { schema: 1, triggers: [] }, confirms: { schema: 1, confirmed: [] } };
  const o = await build({ data: dd, prev: null, env: { GITHUB_TOKEN: TOKEN }, http: hd, now: NOW });
  const Sx = o.status.rows, fl = o.flags.map(f => f.msg).join('\n');
  const urlsOf = id => (Sx[id].evidence?.prs || []).map(x => x.url.split('/').pop()).sort().join(',');
  ok('discovery: a merged PR that changes the block moves the row to merged, and the PR is linked', Sx[RA].status === 'merged' && urlsOf(RA) === '3', JSON.stringify(Sx[RA]));
  const pr1 = Object.values(o.state.discovery.prs).find(d => d.url.endsWith('/pull/1')), pr2 = Object.values(o.state.discovery.prs).find(d => d.url.endsWith('/pull/2'));
  ok('discovery: an open PR by a MEMBER that changes the block counts as opened (kept in state; a merged row shows only merged PRs)', pr1 && pr1.counted_by === 'opened' && pr1.rows.includes(RA));
  ok('discovery: a PR that changes other lines of the same file does not count', !pr2);
  ok('discovery: a stranger\'s PR with no maintainer action is flagged, not counted', /pull\/4 changes audited code of 1 row\(s\); no maintainer action yet/.test(fl) && !urlsOf(RA).split(',').includes('4'));
  ok('discovery: deleting the file of an audited block counts (approved by the owner)', Sx[RB].status === 'in_progress' && urlsOf(RB) === '5' && Sx[RB].evidence.prs[0].counted_by === 'approved');
  ok('discovery: a PR that changes the block but not its exposed lines is flagged, not counted (the #1908 case)', /pull\/8: src\/V.sol: changes the audited block of .* but not its exposed lines; not counted/.test(fl) && !Object.values(o.state.discovery.prs).some(d => d.url.endsWith('/pull/8')));
  ok('discovery: a PR that edits the exposed line but keeps the call is flagged, not counted', /pull\/9: src\/V.sol: changes the exposed lines of .* but keeps the exposed operation; not counted/.test(fl));
  ok('discovery: a PR closed without merge and a PR on other files do not count', !Object.values(Sx).some(r => (r.evidence?.prs || []).some(x => /\/(6|7)$/.test(x.url))));
  ok('discovery: every call is a GET to GitHub; API calls carry the token, raw file reads do not', dc.every(c => c.method === 'GET' && (c.url.startsWith('https://api.github.com/') ? c.auth : !c.auth && c.url.startsWith('https://raw.githubusercontent.com/'))));
  ok('discovery: the status passes check_status.py', checkPy(o.status) === '', checkPy(o.status));
  ok('discovery: state keeps the cursor and the last time read per repository', o.state.discovery.since['ensdomains/blk'] === '2026-12-16T00:00:08Z');
  // next run: nothing new in search; the readings stay
  const hd2 = async (url, init) => url.startsWith('https://api.github.com/search/issues') ? new Response(JSON.stringify({ items: [] })) : hd(url, init);
  const o2 = await build({ data: dd, prev: { status: o.status, state: o.state }, env: { GITHUB_TOKEN: TOKEN }, http: hd2, now: NOW });
  ok('discovery: a later run with nothing new keeps the rows that moved', o2.status.rows[RA].status === 'merged' && o2.status.rows[RB].status === 'in_progress');
  // budget: a small share stops discovery early and keeps the last readings
  const o3 = await build({ data: dd, prev: { status: o.status, state: o.state }, env: { GITHUB_TOKEN: TOKEN, DISCOVERY_CALLS: '5' }, http: hd, now: NOW });
  ok('discovery: within its call share it stops early and keeps the last readings', o3.status.rows[RA].status === 'merged');
}
// ---- the trigger sources in turn, within the call budget ----
{
  const TP = clone(DATA.triggers); const seen = [];
  const ht = async url => { seen.push(url); return new Response(url.includes('eip-') ? '---\nstatus: Draft\n---' : 'steady'); };
  const dt = { ...DATA, blocks: null, triggers: TP };
  let prevX = null; const runs = [];
  for (let i = 0; i < 3; i++) { seen.length = 0; const x = await build({ data: dt, prev: prevX, env: { TRIGGERS_PER_RUN: '8' }, http: ht, now: NOW }); runs.push([...seen]); prevX = { status: x.status, state: x.state }; }
  const all = new Set(runs.flat());
  const want = new Set(TP.triggers.flatMap(t => t.urls ? t.urls.map(u => u.url) : t.url ? [t.url] : t.eip ? [`https://raw.githubusercontent.com/ethereum/EIPs/master/EIPS/eip-${t.eip}.md`] : []));
  ok('trigger rotation: 8 parties per run; three runs read every source once', runs.every(r => r.length <= 14) && [...want].every(u => all.has(u)), runs.map(r => r.length).join(','));
  const b = await build({ data: dt, prev: null, env: { SUBREQUEST_BUDGET: '3' }, http: ht, now: NOW });
  ok('call budget: past the budget a source is flagged as failed, the run still writes a valid status', b.flags.some(f => /request failed/.test(f.msg)) && b.problems.length === 0);
}
// ---- anchor tokens: each recorded token names something on its own exposed line (found 2026-12-19: card A2-T2 named the import path while its anchor was the declaration) ----
{
  const rd = n => readFileSync(join(HERE, '../../data', n), 'utf8');
  const esc = t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const onLine = (t, l) => new RegExp(`(^|[^A-Za-z0-9_$])${esc(t)}($|[^A-Za-z0-9_$])`).test(l);
  const CB = rd('code-blocks.jsonl').trim().split('\n').map(l => JSON.parse(l));
  const bad = CB.filter(b => b.anchor?.lines?.length && b.anchor.tokens?.length).filter(b => {
    const L = b.code.split('\n'); const al = b.anchor.lines.map(n => L[n - b.start] ?? '');
    return !b.anchor.tokens.some(t => al.some(l => onLine(t, l)));
  });
  ok('anchor tokens: every recorded token set names an operation on one of its own exposed lines', bad.length === 0, bad.map(b => b.id).join('; '));
  const row = JSON.parse(rd('block-index.json')).repos['ensdomains/ens-contracts']['contracts/ethregistrar/BaseRegistrarImplementation.sol']
    .find(r => r.header.startsWith('contract BaseRegistrarImplementation is ERC721,') && r.lines === 1);
  const blk = CB.find(b => b.id === row.id); const at = row.anchor.map(i => blk.start + i);
  const decl = '@@ -8,1 +8,1 @@\n-' + row.header + '\n+';
  ok('A2-T2: a diff that removes the ERC721 base from the declaration is detected', exposedRemoved(decl + row.header.replace('ERC721, ', ''), at, row.tokens) === true);
  ok('A2-T2: a diff that keeps the ERC721 base and removes another base is not counted', exposedRemoved(decl + row.header.replace(', Ownable', ''), at, row.tokens) === false);
}
// ---- the sender token also covers the helper forms (_msgSender, msgSender); decision 153 ----
{
  const rd = n => readFileSync(join(HERE, '../../data', n), 'utf8');
  const CB2 = rd('code-blocks.jsonl').trim().split('\n').map(l => JSON.parse(l));
  let n = 0, kept = 0, only = 0, gone = 0;
  for (const files of Object.values(JSON.parse(rd('block-index.json')).repos)) for (const rows of Object.values(files)) for (const r of rows) {
    if (!r.tokens.includes('sender')) continue;
    const b = CB2.find(x => x.id === r.id), L = b.code.split('\n'), at = r.anchor.map(i => b.start + i);
    const k = at.find(a => /msg\.sender/.test(L[a - b.start])); if (k === undefined) continue;
    const line = L[k - b.start], hunk = rep => `@@ -${k},1 +${k},1 @@\n-${line}\n+${line.replaceAll('msg.sender', rep)}`;
    n++; kept += exposedRemoved(hunk('_msgSender()'), at, r.tokens) === false;
    if (r.tokens.length === 1) { only++; gone += exposedRemoved(hunk('address(0)'), at, r.tokens) === true; }
  }
  ok(`sender token: replacing msg.sender with a helper call is not counted, in all ${n} blocks`, n === 37 && kept === n, `${kept} of ${n}`);
  ok(`sender token: removing msg.sender altogether is counted, in all ${only} blocks where it is the only token`, only === 17 && gone === only, `${gone} of ${only}`);
  ok('sender token: the same swap with msgSender() is not counted either', exposedRemoved('@@ -3,1 +3,1 @@\n-  require(ok[msg.sender]);\n+  require(ok[msgSender()]);', [3], ['sender']) === false);
  ok('other tokens have no helper forms: ERC721 replaced by another name is counted', exposedRemoved('@@ -3,1 +3,1 @@\n-contract A is ERC721 {\n+contract A is ERC20 {', [3], ['ERC721']) === true);
}
process.exit(fails ? 1 : 0);
