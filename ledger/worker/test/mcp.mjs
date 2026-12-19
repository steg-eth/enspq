// MCP server test: the /mcp route of the Worker, with a mock KV and no network. Style of run.mjs (plain node, no framework).
// Known answers come from the public CSVs through a separate Python script (csv module), not from the handler.
import worker, { MCP } from '../src/index.js';
const { callTool, TOOLS, TEXT, MSG, MODERN, LEGACY, SUPPORTED, MAX_BODY, MAX_RESULT, REPOS, UPDATE_PATHS } = MCP;
import { STATUSES } from '../src/core.js';
import { execFileSync } from 'node:child_process';
import { readFileSync, existsSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir, homedir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const SITE = join(HERE, '../../..');
let fails = 0, passes = 0; const ok = (n, c, info = '') => { console.log((c ? 'PASS ' : 'FAIL ') + n + (c ? '' : '  ' + info)); c ? passes++ : fails++; };
const info = s => console.log('INFO ' + s);

// No outside call: any fetch from the handler fails the test.
let outside = 0; globalThis.fetch = async () => { outside++; throw new Error('outside call in a test'); };
const kv = (init = {}) => { const m = new Map(Object.entries(init)); return { m, get: async (k, t) => m.has(k) ? (t === 'json' ? JSON.parse(m.get(k)) : m.get(k)) : null, put: async (k, v) => { m.set(k, v); } }; };
const SAMPLE_TEXT = readFileSync(join(SITE, 'site/status-sample.json'), 'utf8');
const SAMPLE = JSON.parse(SAMPLE_TEXT);
const ENV_EMPTY = { STATUS_KV: kv() }, ENV = { STATUS_KV: kv({ 'status.json': SAMPLE_TEXT }) };
const URL_MCP = 'https://pq-ledger.estmcmxci.co/mcp';
const V26 = MODERN[0], V25 = LEGACY[0];
const meta = v => ({ 'io.modelcontextprotocol/protocolVersion': v, 'io.modelcontextprotocol/clientInfo': { name: 'test', version: '1' }, 'io.modelcontextprotocol/clientCapabilities': {} });
let nid = 0;
async function post(msg, { env = ENV, headers = {}, raw } = {}) {
  const h = { 'content-type': 'application/json', accept: 'application/json, text/event-stream', ...headers };
  const res = await worker.fetch(new Request(URL_MCP, { method: 'POST', headers: h, body: raw !== undefined ? raw : JSON.stringify(msg) }), env);
  const text = await res.text();
  let body = null; try { body = text ? JSON.parse(text) : null; } catch {}
  return { res, status: res.status, text, body };
}
// one call in the earlier protocol (header 2025-11-25), and one in the current protocol (_meta and the request headers)
const legacy = (method, params, o = {}) => post({ jsonrpc: '2.0', id: ++nid, method, ...(params ? { params } : {}) }, { ...o, headers: { 'mcp-protocol-version': V25, ...(o.headers || {}) } });
const modern = (method, params = {}, o = {}) => post({ jsonrpc: '2.0', id: ++nid, method, params: { ...params, _meta: meta(V26) } },
  { ...o, headers: { 'mcp-protocol-version': V26, 'mcp-method': method, ...(method === 'tools/call' ? { 'mcp-name': params.name } : {}), ...(o.headers || {}) } });
const call = async (name, args, env = ENV) => { const r = await modern('tools/call', { name, arguments: args }, { env }); return r.body.result; };

// ---- known answers from the public CSVs (a separate script; python csv module) ----
const PY = String.raw`
import csv, json, sys, collections
site = sys.argv[1]
T = lambda v: str(v).strip().lower() == 'true'
rows = list(csv.DictReader(open(site + '/data/ledger.csv', encoding='utf-8')))
fnd = list(csv.DictReader(open(site + '/data/findings.csv', encoding='utf-8')))
rid = lambda f: (f['repo'] + '/' + f['path']) if f['repo'] else f['path']
per = collections.Counter(rid(f) for f in fnd)
out = {
  'rows': len(rows), 'can': sum(T(r['can_start_today']) for r in rows), 'wait': sum(not T(r['can_start_today']) for r in rows),
  'findings': len(fnd), 'findings_can': sum(T(f['can_start_today']) for f in fnd),
  'ids': sorted(r['id'] for r in rows),
  'by_repo': collections.Counter(r['repo'] for r in rows if r['repo']),
  'by_path': collections.Counter(r['update_path'] for r in rows),
  'by_repo_can': collections.Counter(r['repo'] + '|' + str(T(r['can_start_today'])).lower() for r in rows if r['repo']),
  'by_path_can': collections.Counter(r['update_path'] + '|' + str(T(r['can_start_today'])).lower() for r in rows),
  'websites': sum(1 for r in rows if not r['repo']),
  'row_findings': {r['id']: int(r['findings']) for r in rows},
  'row_findings_csv': dict(per),
  'finding_ids': {rid(f) + '\t' + f['finding_id']: T(f['can_start_today']) for f in fnd},
}
print(json.dumps(out))
`;
const K = JSON.parse(execFileSync('python3', ['-I', '-c', PY, SITE]).toString());

// ---- protocol: the earlier revisions ----
{
  for (const v of LEGACY) {
    const r = await post({ jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: v, capabilities: {}, clientInfo: { name: 't', version: '1' } } });
    ok('initialize ' + v + ': the same version comes back', r.status === 200 && r.body.result.protocolVersion === v, r.text);
  }
  const r = await post({ jsonrpc: '2.0', id: 2, method: 'initialize', params: { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 't', version: '1' } } });
  ok('initialize with an unsupported version: the latest earlier revision comes back', r.body.result.protocolVersion === V25, r.text);
  const res = r.body.result;
  ok('initialize: tools capability, server info and instructions', !!res.capabilities.tools && res.serverInfo.name === 'enspq-ledger' && res.instructions === TEXT.instructions);
  ok('initialize: no session id (stateless)', r.res.headers.get('mcp-session-id') === null);
  ok('initialize: JSON, not SSE', (r.res.headers.get('content-type') || '').startsWith('application/json'));
  const n = await post({ jsonrpc: '2.0', method: 'notifications/initialized' }, { headers: { 'mcp-protocol-version': V25 } });
  ok('notifications/initialized: 202 with no body', n.status === 202 && n.text === '');
  const p = await legacy('ping');
  ok('ping: empty result', p.status === 200 && JSON.stringify(p.body.result) === '{}', p.text);
  const p0 = await post({ jsonrpc: '2.0', id: 'a', method: 'ping' });
  ok('ping with no version header (taken as 2025-03-26): works, string id comes back', p0.status === 200 && p0.body.id === 'a');
  const tl = await legacy('tools/list');
  ok('tools/list (earlier revision): the three tools in a fixed order', JSON.stringify(tl.body.result.tools.map(t => t.name)) === '["list_work","get_item","get_status"]', tl.text);
  const tc = await legacy('tools/call', { name: 'get_item', arguments: { id: K.ids[0] } });
  ok('tools/call (earlier revision): get_item works', tc.body.result.isError === false && tc.body.result.structuredContent.row.id === K.ids[0]);
  const um = await legacy('resources/list');
  ok('unknown method (earlier revision): -32601', um.body.error?.code === -32601, um.text);
  const sid = await legacy('ping', null, { headers: { 'mcp-session-id': 'abc' } });
  ok('an Mcp-Session-Id header is ignored', sid.status === 200 && sid.res.headers.get('mcp-session-id') === null);
}

// ---- protocol: 2026-07-28 ----
{
  const d = await modern('server/discover');
  const r = d.body.result;
  ok('server/discover: supported versions, tools capability, resultType, cache fields, server info in _meta',
    JSON.stringify(r.supportedVersions) === JSON.stringify(SUPPORTED) && !!r.capabilities.tools && r.resultType === 'complete' && r.ttlMs > 0 && r.cacheScope === 'public' && r._meta['io.modelcontextprotocol/serverInfo'].name === 'enspq-ledger', d.text);
  const tl = await modern('tools/list');
  ok('tools/list: three tools, resultType complete, cache fields', tl.body.result.tools.length === 3 && tl.body.result.resultType === 'complete' && tl.body.result.cacheScope === 'public');
  ok('tools/list: every tool is read-only in its annotations', tl.body.result.tools.every(t => t.annotations.readOnlyHint === true && t.annotations.destructiveHint === false && t.annotations.openWorldHint === false));
  ok('tools/list: names are list_work, get_item, get_status', JSON.stringify(tl.body.result.tools.map(t => t.name)) === '["list_work","get_item","get_status"]');
  const pg = await modern('ping');
  ok('ping in 2026-07-28 (removed there): 404 and -32601', pg.status === 404 && pg.body.error.code === -32601, pg.text);
  const um = await modern('prompts/list');
  ok('unknown method: 404 and -32601', um.status === 404 && um.body.error.code === -32601);
  const nm = await post({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: { _meta: meta(V26) } }, { headers: { 'mcp-method': 'tools/list' } });
  ok('no MCP-Protocol-Version header: 400 and -32020', nm.status === 400 && nm.body.error.code === -32020, nm.text);
  const uv = await post({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: { _meta: meta('1900-01-01') } }, { headers: { 'mcp-protocol-version': '1900-01-01', 'mcp-method': 'tools/list' } });
  ok('unsupported version: 400, -32022, the supported list', uv.status === 400 && uv.body.error.code === -32022 && JSON.stringify(uv.body.error.data.supported) === JSON.stringify(SUPPORTED) && uv.body.error.data.requested === '1900-01-01', uv.text);
  const mm = await post({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: { _meta: meta(V26) } }, { headers: { 'mcp-protocol-version': V26, 'mcp-method': 'tools/call' } });
  ok('Mcp-Method header not the same as the body: 400 and -32020', mm.status === 400 && mm.body.error.code === -32020);
  const nmh = await post({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: { _meta: meta(V26) } }, { headers: { 'mcp-protocol-version': V26 } });
  ok('no Mcp-Method header: 400 and -32020', nmh.status === 400 && nmh.body.error.code === -32020);
  const nn = await modern('tools/call', { name: 'get_status', arguments: {} }, { headers: { 'mcp-name': 'get_item' } });
  ok('Mcp-Name header not the same as the body: 400 and -32020', nn.status === 400 && nn.body.error.code === -32020);
  const b64 = await modern('tools/call', { name: 'get_status', arguments: {} }, { headers: { 'mcp-name': '=?base64?' + btoa('get_status') + '?=' } });
  ok('Mcp-Name in the Base64 form is accepted', b64.status === 200 && b64.body.result.isError === false);
  const pvMismatch = await post({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: { _meta: meta(V26) } }, { headers: { 'mcp-protocol-version': V25, 'mcp-method': 'tools/list' } });
  ok('_meta version not the same as the header: 400 and -32020', pvMismatch.status === 400 && pvMismatch.body.error.code === -32020, pvMismatch.text);
  const m2 = meta(V26); delete m2['io.modelcontextprotocol/clientCapabilities'];
  const nc = await post({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: { _meta: m2 } }, { headers: { 'mcp-protocol-version': V26, 'mcp-method': 'tools/list' } });
  ok('no clientCapabilities in _meta: 400 and -32602', nc.status === 400 && nc.body.error.code === -32602);
  const nv = await post({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: { _meta: {} } }, { headers: { 'mcp-protocol-version': V26, 'mcp-method': 'tools/list' } });
  ok('no protocolVersion in _meta: 400 and -32602', nv.status === 400 && nv.body.error.code === -32602);
  const res = (await modern('tools/call', { name: 'get_status', arguments: {} })).body.result;
  ok('tools/call result: resultType complete and server info in _meta', res.resultType === 'complete' && res._meta['io.modelcontextprotocol/serverInfo'].version === '1.0.0');
}

// ---- protocol: errors common to both ----
{
  const bad = await post(null, { raw: '{"jsonrpc":"2.0",' });
  ok('invalid JSON: 400, -32700, id null', bad.status === 400 && bad.body.error.code === -32700 && bad.body.id === null);
  const batch = await post([{ jsonrpc: '2.0', id: 1, method: 'ping' }, { jsonrpc: '2.0', id: 2, method: 'ping' }], { headers: { 'mcp-protocol-version': V25 } });
  ok('batch: 400 and -32600 (2026-07-28 and 2025-11-25 accept one message for each POST)', batch.status === 400 && batch.body.error.code === -32600, batch.text);
  const nj = await post({ id: 1, method: 'ping' });
  ok('no jsonrpc 2.0: -32600', nj.status === 400 && nj.body.error.code === -32600);
  const nid0 = await post({ jsonrpc: '2.0', id: null, method: 'ping' });
  ok('id null: -32600', nid0.status === 400 && nid0.body.error.code === -32600);
  const rsp = await post({ jsonrpc: '2.0', id: 1, result: {} });
  ok('a response from the client: 400 and -32600', rsp.status === 400 && rsp.body.error.code === -32600);
  const pa = await legacy('tools/call', [1, 2]);
  ok('params is an array: -32602', pa.body.error?.code === -32602, pa.text);
  const ut = await legacy('tools/call', { name: 'delete_everything', arguments: {} });
  ok('unknown tool: -32602', ut.body.error?.code === -32602 && /tools\/list/.test(ut.body.error.message));
  const ut2 = await modern('tools/call', { name: 'nope', arguments: {} });
  ok('unknown tool (2026-07-28): 400 and -32602', ut2.status === 400 && ut2.body.error.code === -32602);
  const na = await legacy('tools/call', { name: 'get_item', arguments: 'x' });
  ok('arguments is not an object: -32602', na.body.error?.code === -32602);
  const nn = await legacy('tools/call', { arguments: {} });
  ok('no tool name: -32602', nn.body.error?.code === -32602);
  const ct = await post({ jsonrpc: '2.0', id: 1, method: 'ping' }, { headers: { 'content-type': 'text/plain' } });
  ok('wrong content type: 415', ct.status === 415 && ct.body.error.code === -32600);
  const ct2 = await post({ jsonrpc: '2.0', id: 1, method: 'ping' }, { headers: { 'content-type': 'application/json; charset=utf-8', 'mcp-protocol-version': V25 } });
  ok('content type with a charset: accepted', ct2.status === 200);
  const big = await post(null, { raw: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'ping', params: { pad: 'x'.repeat(MAX_BODY) } }) });
  ok('oversize body: 413', big.status === 413 && big.body.error.code === -32600, big.status + ' ' + big.text.slice(0, 100));
  const stream = new ReadableStream({ start(c) { for (let i = 0; i < 20; i++) c.enqueue(new TextEncoder().encode('x'.repeat(5000))); c.close(); } });
  const big2 = await worker.fetch(new Request(URL_MCP, { method: 'POST', headers: { 'content-type': 'application/json' }, body: stream, duplex: 'half' }), ENV);
  ok('oversize body with no Content-Length (streamed): 413', big2.status === 413);
  const acc = await post({ jsonrpc: '2.0', id: 1, method: 'ping' }, { headers: { accept: 'text/html' } });
  ok('Accept without application/json: 406', acc.status === 406);
  for (const [o, want] of [['https://example.com', 200], ['http://localhost:6274', 200], ['null', 403], ['not an origin', 403], ['https://example.com/path', 403]]) {
    const r = await post({ jsonrpc: '2.0', id: 1, method: 'ping' }, { headers: { origin: o, 'mcp-protocol-version': V25 } });
    ok('Origin ' + JSON.stringify(o) + ': ' + want, r.status === want, String(r.status));
  }
  for (const m of ['GET', 'DELETE', 'PUT', 'HEAD']) {
    const r = await worker.fetch(new Request(URL_MCP, { method: m }), ENV);
    ok(m + ' /mcp: 405 with Allow: POST, OPTIONS', r.status === 405 && r.headers.get('allow') === 'POST, OPTIONS');
  }
  const op = await worker.fetch(new Request(URL_MCP, { method: 'OPTIONS' }), ENV);
  const ah = (op.headers.get('access-control-allow-headers') || '').toLowerCase();
  ok('OPTIONS /mcp: 204 with CORS for the MCP request headers', op.status === 204 && op.headers.get('access-control-allow-origin') === '*'
    && ['content-type', 'accept', 'mcp-session-id', 'mcp-protocol-version', 'mcp-method', 'mcp-name'].every(h => ah.split(/,\s*/).includes(h)) && /POST/.test(op.headers.get('access-control-allow-methods')));
  const cors = await legacy('ping');
  ok('POST responses carry Access-Control-Allow-Origin', cors.res.headers.get('access-control-allow-origin') === '*');
}

// ---- known answers ----
{
  const all = []; let cur, pages = 0, total = null;
  do { const r = await call('list_work', { limit: 100, ...(cur ? { cursor: cur } : {}) }); total = r.structuredContent.total; all.push(...r.structuredContent.rows); cur = r.structuredContent.next_cursor; pages++; } while (cur && pages < 10);
  ok('list_work: 280 rows (CSV ' + K.rows + ')', all.length === K.rows && total === K.rows && K.rows === 280, all.length);
  ok('list_work: rows in row id order, the same as the sorted CSV ids', JSON.stringify(all.map(r => r.id)) === JSON.stringify(K.ids));
  ok('list_work: 156 can start, 124 wait', all.filter(r => r.can_start_today).length === K.can && all.filter(r => !r.can_start_today).length === K.wait && K.can === 156 && K.wait === 124);
  const nf = all.reduce((n, r) => n + r.findings.length, 0);
  ok('list_work: 483 findings over all rows', nf === K.findings && K.findings === 483, nf);
  ok('list_work: findings of each row equal the CSV', all.every(r => r.findings.length === K.row_findings[r.id] && r.findings.length === K.row_findings_csv[r.id]));
  ok('list_work: each row gives gate kind, name and waits_on, file link and card titles', all.every(r => r.gate && 'kind' in r.gate && 'name' in r.gate && 'waits_on' in r.gate && typeof r.file_url === 'string' && Array.isArray(r.card_titles)));
  ok('list_work: 473 findings have a reason, 10 have reason null', all.flatMap(r => r.findings).filter(f => f.reason).length === 473 && all.flatMap(r => r.findings).filter(f => f.reason === null).length === 10);
  for (const [t, v] of [[true, K.can], [false, K.wait]]) {
    const r = await call('list_work', { can_start_today: t, limit: 1 });
    ok('filter can_start_today=' + t + ': total ' + v, r.structuredContent.total === v, r.structuredContent.total);
  }
  let repoOk = true, repoCanOk = true;
  for (const [repo, n] of Object.entries(K.by_repo)) {
    const r = await call('list_work', { repo, limit: 1 }); if (r.structuredContent.total !== n) { repoOk = false; console.log('  ' + repo); }
    for (const c of [true, false]) { const r2 = await call('list_work', { repo, can_start_today: c, limit: 1 }); if (r2.structuredContent.total !== (K.by_repo_can[repo + '|' + c] || 0)) repoCanOk = false; }
  }
  ok('filter repo: count of each of ' + Object.keys(K.by_repo).length + ' repos equals the CSV', repoOk && JSON.stringify(Object.keys(K.by_repo).sort()) === JSON.stringify(REPOS));
  ok('filter repo + can_start_today: equals the CSV', repoCanOk);
  let pathOk = true, pathCanOk = true;
  for (const p of UPDATE_PATHS) {
    const r = await call('list_work', { update_path: p, limit: 1 }); if (r.structuredContent.total !== (K.by_path[p] || 0)) pathOk = false;
    for (const c of [true, false]) { const r2 = await call('list_work', { update_path: p, can_start_today: c, limit: 1 }); if (r2.structuredContent.total !== (K.by_path_can[p + '|' + c] || 0)) pathCanOk = false; }
  }
  ok('filter update_path: count of each of the six values equals the CSV', pathOk && Object.keys(K.by_path).every(p => UPDATE_PATHS.includes(p)));
  ok('filter update_path + can_start_today: equals the CSV', pathCanOk);
  for (const s of STATUSES) {
    const r = await call('list_work', { status: s, limit: 100 });
    ok('filter status=' + s + ': total ' + SAMPLE.counts[s] + ' (status-sample.json)', r.structuredContent.total === SAMPLE.counts[s] && r.structuredContent.rows.every(x => x.status === s));
  }
  const first = (await call('list_work', {})).structuredContent;
  ok('first page: default limit 25, next_cursor "25"', first.count === 25 && first.next_cursor === '25' && first.rows[0].id === K.ids[0]);
  const last = (await call('list_work', { cursor: '275' })).structuredContent;
  ok('last page: 5 rows, next_cursor null', last.count === 5 && last.next_cursor === null && last.rows[4].id === K.ids[279]);
  const exact = (await call('list_work', { cursor: '260', limit: 20 })).structuredContent;
  ok('a page that ends on the last row: next_cursor null', exact.count === 20 && exact.next_cursor === null);
  for (const c of ['280', '100000']) {
    const past = (await call('list_work', { cursor: c })).structuredContent;
    ok('cursor ' + c + ' (past the end): no rows, next_cursor null, total 280', past.count === 0 && past.rows.length === 0 && past.next_cursor === null && past.total === 280);
  }
  const one = (await call('list_work', { limit: 1, update_path: 'redeploy', cursor: '1' })).structuredContent;
  ok('cursor with a filter: the second row of the filter', one.rows[0].id === K.ids.filter(id => all.find(r => r.id === id).update_path === 'redeploy')[1]);
  // get_item: every row id
  let itemsOk = true, findingsAll = 0, findingsCan = 0, cardsOk = true, bad = '';
  for (const id of K.ids) {
    const r = await call('get_item', { id });
    const s = r.structuredContent;
    if (r.isError || s.row.id !== id || s.findings.length !== K.row_findings[id]) { itemsOk = false; bad = id; }
    findingsAll += s.findings.length; findingsCan += s.findings.filter(f => f.can_start_today).length;
    if (!s.findings.every(f => K.finding_ids[id + '\t' + f.id] === f.can_start_today)) { itemsOk = false; bad = id + ' (finding ids)'; }
    const want = [...new Set([...s.row.card_ids, ...s.findings.map(f => f.card_id)])];
    if (JSON.stringify(s.cards.map(c => c.id)) !== JSON.stringify(want) || !s.cards.every(c => c.t && c.title)) cardsOk = false;
  }
  ok('get_item: all 280 row ids return their row and findings', itemsOk, bad);
  ok('get_item: 483 findings, 234 can start (CSV ' + K.findings_can + ')', findingsAll === K.findings && findingsCan === K.findings_can && K.findings_can === 234, findingsAll + ' ' + findingsCan);
  ok('get_item: each Atlas card that the row or one of its findings names is in the result', cardsOk);
  const fifs = (await call('get_item', { id: 'ensdomains/ens/contracts/FIFSRegistrar.sol' })).structuredContent;
  ok('get_item: a row with no card in ledger.json gets the card of its finding', fifs.row.card_ids.length === 0 && fifs.cards.map(c => c.id).join() === 'A1-T2');
  const web = await call('get_item', { id: 'app.ens.domains' });
  ok('get_item: a website row uses its domain', web.isError === false && web.structuredContent.row.kind === 'website');
  const cardsSrc = JSON.parse(readFileSync(join(homedir(), 'Desktop/ens-pq-audit/review-explainer/data/cards-v3y.json'), 'utf8')).cards;
  const it = (await call('get_item', { id: 'ensdomains/ens-contracts/contracts/registry/ENSRegistry.sol' })).structuredContent;
  ok('get_item: card text is the Atlas text, word for word', it.cards.every(c => Object.entries(cardsSrc[c.id]).every(([k, v]) => c[k] === v)));
  const upd = new Map(readFileSync(join(homedir(), 'Desktop/ens-pq-audit/review-explainer/data/update-path-v3z4.jsonl'), 'utf8').trim().split('\n').map(l => JSON.parse(l)).map(u => [u.id, u.why]));
  ok('get_item: each reason is the why of the audit, word for word', it.findings.every(f => f.reason === (upd.get(f.id) || null)));
  ok('get_item: each finding gives symbol, lines, code link, every path, scope, status', it.findings.every(f => 'symbol' in f && 'line_start' in f && 'line_end' in f && f.code_url && Array.isArray(f.paths) && f.paths.length && 'scope' in f && 'status' in f));
  ok('get_item: the live status of the row', JSON.stringify(it.status) === JSON.stringify(SAMPLE.rows['ensdomains/ens-contracts/contracts/registry/ENSRegistry.sol']) && it.status_source === 'live');
  const un = await call('get_item', { id: 'ensdomains/nope/x.sol' });
  ok('get_item: unknown row id is a tool error that says "unknown row id" and points to list_work', un.isError === true && /unknown row id/.test(un.content[0].text) && /list_work/.test(un.content[0].text));
}

// ---- get_status ----
{
  const s = (await call('get_status', {})).structuredContent;
  ok('get_status: the counts equal status-sample.json', JSON.stringify(s.counts) === JSON.stringify(SAMPLE.counts) && s.generated_at === SAMPLE.generated_at);
  ok('get_status: 280 rows with status and evidence', Object.keys(s.rows).length === 280 && Object.values(s.rows).every(r => STATUSES.includes(r.status) && r.evidence));
  ok('get_status: the rows equal status-sample.json', JSON.stringify(s.rows) === JSON.stringify(SAMPLE.rows));
  const id = Object.keys(SAMPLE.rows).find(k => SAMPLE.rows[k].evidence.prs);
  const one = (await call('get_status', { row_id: id })).structuredContent;
  ok('get_status row_id: that row only, with its pull requests', Object.keys(one.rows).length === 1 && JSON.stringify(one.rows[id]) === JSON.stringify(SAMPLE.rows[id]) && JSON.stringify(one.counts) === JSON.stringify(SAMPLE.counts));
  const un = await call('get_status', { row_id: 'nope' });
  ok('get_status: unknown row id is a tool error', un.isError === true && /unknown row id/.test(un.content[0].text));
  const none = await call('get_status', {}, ENV_EMPTY);
  const st = await worker.fetch(new Request('https://pq-ledger.estmcmxci.co/status.json'), ENV_EMPTY);
  const stBody = await st.json();
  ok('get_status with no status yet: the same error as the 503 of /status.json', none.isError === true && st.status === 503 && none.content[0].text === stBody.error);
  const lw = await call('list_work', { limit: 2 }, ENV_EMPTY);
  ok('list_work with no status yet: rows come back, status_source unavailable', lw.isError === false && lw.structuredContent.status_source === 'unavailable' && lw.structuredContent.total === 280);
  const lws = await call('list_work', { status: 'merged' }, ENV_EMPTY);
  ok('list_work status filter with no status yet: tool error', lws.isError === true && /no status yet/.test(lws.content[0].text));
  const gi = await call('get_item', { id: Object.keys(SAMPLE.rows)[0] }, ENV_EMPTY);
  ok('get_item with no status yet: the row comes back, status_source unavailable', gi.isError === false && gi.structuredContent.status_source === 'unavailable');
}

// ---- tool input errors are tool errors (isError true), so the model can correct the call ----
{
  for (const [args, rx, n] of [
    [{ limit: 101 }, /limit/, 'limit 101'], [{ limit: 0 }, /limit/, 'limit 0'], [{ limit: 2.5 }, /limit/, 'limit 2.5'],
    [{ update_path: 'later' }, /update_path/, 'update_path not one of the six'], [{ status: 'done' }, /status/, 'status not a status'],
    [{ can_start_today: 'yes' }, /can_start_today/, 'can_start_today not a boolean'], [{ priority: 1 }, /not a parameter/, 'unknown parameter'],
    [{ cursor: 'abc' }, /cursor/, 'cursor not a next_cursor'], [{ cursor: '-1' }, /cursor/, 'cursor -1'], [{ repo: 'ens-contracts' }, /unknown repo/, 'unknown repo'],
  ]) { const r = await call('list_work', args); ok('list_work ' + n + ': tool error', r.isError === true && rx.test(r.content[0].text), JSON.stringify(r)); }
  const r = await call('get_item', {});
  ok('get_item with no id: tool error', r.isError === true && /id/.test(r.content[0].text));
  const r2 = await call('get_item', { id: 5 });
  ok('get_item with a number id: tool error', r2.isError === true);
}

// ---- response size cap ----
{
  const sizes = {};
  const big = await modern('tools/call', { name: 'list_work', arguments: { limit: 100 } }); sizes.list_work_100 = big.text.length;
  const gs = await modern('tools/call', { name: 'get_status', arguments: {} }); sizes.get_status_all = gs.text.length;
  let maxItem = 0, maxId = ''; for (const id of [] .concat(JSON.parse(readFileSync(join(SITE, 'ledger/data/mcp-items.json'), 'utf8')).rows.map(r => r.id))) { const r = await modern('tools/call', { name: 'get_item', arguments: { id } }); if (r.text.length > maxItem) { maxItem = r.text.length; maxId = id; } }
  sizes.get_item_max = maxItem;
  info('response bytes: ' + JSON.stringify(sizes) + ' largest get_item: ' + maxId + '; cap ' + MAX_RESULT);
  ok('every real response is under the cap', Object.values(sizes).every(n => n < MAX_RESULT));
  const capped = await callTool('list_work', { limit: 100 }, ENV, 1000);
  ok('a result over the cap is a tool error', capped.isError === true && /larger than/.test(capped.content[0].text));
}

// ---- same order on every call ----
{
  const a = await call('list_work', { limit: 100, cursor: '100' }), b = await call('list_work', { limit: 100, cursor: '100' });
  ok('list_work: the same order on every call', JSON.stringify(a) === JSON.stringify(b));
  const t1 = await legacy('tools/list'), t2 = await modern('tools/list');
  ok('tools/list: the same tools in the same order in both revisions', JSON.stringify(t1.body.result.tools) === JSON.stringify(t2.body.result.tools));
}

// ---- words check: every string the server writes ----
const BANNED = /\b(priority|deadline|price|fee|recommend\w*|should|urgent|best)\b/i;
const written = [TEXT.instructions];
const walk = (o, key) => { if (typeof o === 'string') { if (['name', 'title', 'description'].includes(key)) written.push(o); } else if (Array.isArray(o)) o.forEach(x => walk(x, key)); else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) walk(v, k); };
walk(TOOLS);
for (const [k, f] of Object.entries(MSG)) written.push(f('X', ['a', 'b'], 'Y'));
const hitW = written.filter(s => BANNED.test(s));
ok('words check: ' + written.length + ' written strings, none has a banned word', hitW.length === 0, hitW.join(' | '));
// The served audit and Atlas text is not tested for these words, but a new hit fails: these are the known ones.
const KNOWN = new Set(["card A1-T8 now recommends","card A2-T8 now recommends","card A3-T8 now recommends","card A4-T8 now recommends","card A5-T5 now recommends","card A5-T8 now recommends","card A6-T8 now recommends","card A7-T8 now recommends","card B1-T8 now recommends","card B2-T8 now recommends","card B3-T8 now recommends","card B4-T8 now recommends","card B5-T8 now recommends","card B6-T8 now recommends","card B7-T3 now recommends","card B7-T8 now recommends","card B8-T8 now recommends","card C1-T8 now recommends","card C2-T5 now recommends","card C2-T8 now recommends","card D1-T0 now recommends","card D1-T5 now recommends","card D1-T8 now recommends","card E1-T8 now recommends","card E2-T8 now recommends","card F1-T8 now recommends","card F2-T8 now recommends","card F3-T5 now recommends","card F3-T8 now recommends","card F5-T8 now recommends","card C2-BN254 now should","card B1-T2 code price","reason ens-contracts@e2287fceb943ba06f4cace5c53bb01fa5c7521f1:deploy/ethregistrar/01_deploy_exponential_premium_price_oracle.ts:19:other price"]);
const servedHits = new Set(); let addr = 0; const ADDR = /0x[0-9a-fA-F]{40}(?![0-9a-fA-F])/;
const BANNED_G = /\b(priority|deadline|price|fee|recommend\w*|should|urgent|best)\b/gi;
const outputs = [];
for (const id of JSON.parse(readFileSync(join(SITE, 'ledger/data/mcp-items.json'), 'utf8')).rows.map(r => r.id)) {
  const s = (await call('get_item', { id })).structuredContent; outputs.push(JSON.stringify(s));
  for (const c of s.cards) for (const [k, v] of Object.entries(c)) if (typeof v === 'string') for (const m of v.matchAll(BANNED_G)) servedHits.add('card ' + c.id + ' ' + k + ' ' + m[0]);
  for (const f of s.findings) if (f.reason) for (const m of f.reason.matchAll(BANNED_G)) servedHits.add('reason ' + f.id + ' ' + m[0]);
  const rest = JSON.stringify({ row: s.row, f: s.findings.map(f => ({ ...f, reason: null })), status: s.status });
  for (const m of rest.matchAll(BANNED_G)) servedHits.add('row ' + id + ' ' + m[0]);
}
const newHits = [...servedHits].filter(h => !KNOWN.has(h));
ok('served audit text: no banned word outside the known list (' + servedHits.size + ' known hits served)', newHits.length === 0, newHits.join(' | '));
info('known hits served: ' + [...servedHits].join('; '));
for (let c = 0; c < 280; c += 100) outputs.push(JSON.stringify((await call('list_work', { limit: 100, cursor: String(c) })).structuredContent));
outputs.push(JSON.stringify((await call('get_status', {})).structuredContent), JSON.stringify((await legacy('tools/list')).body), JSON.stringify((await modern('server/discover')).body));
ok('no address in any served output (' + outputs.length + ' outputs)', outputs.every(o => !ADDR.test(o)));

// ---- rate limit (owner ruling 2026-12-19: add a rate limit before the deploy) ----
{
  const limiter = (verdicts) => { const keys = []; return { keys, limit: async (a) => { keys.push(a.key); const v = verdicts.length ? verdicts.shift() : true; if (v === 'throw') throw new Error('limiter down'); return { success: v !== false }; } }; };
  const counted = () => { let n = 0; return { reads: () => n, STATUS_KV: { get: async (k, t) => { n++; return ENV.STATUS_KV.get(k, t); }, put: async () => {} } }; };
  const H26 = { 'mcp-protocol-version': V26, 'mcp-method': 'tools/call', 'mcp-name': 'get_status' };
  const body = () => ({ jsonrpc: '2.0', id: 7, method: 'tools/call', params: { name: 'get_status', arguments: {}, _meta: meta(V26) } });
  const send = (env, ip) => post(body(), { env, headers: { ...H26, ...(ip ? { 'cf-connecting-ip': ip } : {}) } });
  { // both allow
    const a = limiter([true]), b = limiter([true]), c = counted(); const r = await send({ ...c, MCP_PER_CLIENT: a, MCP_ALL: b }, '203.0.113.7');
    ok('rate limit: both limits allow: 200, the client address is the first key, "all" is the second', r.status === 200 && a.keys.join() === '203.0.113.7' && b.keys.join() === 'all', r.status + ' ' + a.keys + ' ' + b.keys);
  }
  { // the client is over its limit
    const a = limiter([false]), b = limiter([true]), c = counted(); const r = await send({ ...c, MCP_PER_CLIENT: a, MCP_ALL: b }, '203.0.113.7');
    ok('rate limit: a client over its limit gets 429 with Retry-After 60', r.status === 429 && r.res.headers.get('retry-after') === '60', r.status + ' ' + r.res.headers.get('retry-after'));
    ok('rate limit: the 429 body is a JSON-RPC error with id null, code -32029 and the message of MSG.rateLimited', r.body && r.body.jsonrpc === '2.0' && r.body.id === null && r.body.error.code === -32029 && r.body.error.message === MSG.rateLimited(), r.text);
    ok('rate limit: the 429 has the CORS header, exposes Retry-After and is not cached', r.res.headers.get('access-control-allow-origin') === '*' && r.res.headers.get('access-control-expose-headers') === 'Retry-After' && r.res.headers.get('cache-control') === 'no-store');
    ok('rate limit: the 429 does not use the overall allowance, and reads no KV key', b.keys.length === 0 && c.reads() === 0, b.keys.length + ' ' + c.reads());
    ok('rate limit: the 429 text does not contain the client address', !r.text.includes('203.0.113.7'));
  }
  { // all clients together are over the limit
    const a = limiter([true]), b = limiter([false]), c = counted(); const r = await send({ ...c, MCP_PER_CLIENT: a, MCP_ALL: b }, '198.51.100.9');
    ok('rate limit: the overall limit gives 429 too, after the client check, with no KV read', r.status === 429 && a.keys.length === 1 && b.keys.length === 1 && c.reads() === 0, r.status + ' ' + a.keys + ' ' + b.keys + ' ' + c.reads());
  }
  { // no client address header
    const a = limiter([true]); await send({ ...ENV, MCP_PER_CLIENT: a });
    ok('rate limit: without cf-connecting-ip the key is "unknown"', a.keys.join() === 'unknown', a.keys);
  }
  { // a limiter that fails, or a binding that is not a limiter
    const r1 = await send({ ...ENV, MCP_PER_CLIENT: limiter(['throw']), MCP_ALL: limiter(['throw']) }, '203.0.113.7');
    ok('rate limit: a check that throws lets the request through (200)', r1.status === 200 && r1.body && r1.body.result, r1.status);
    const r2 = await send({ ...ENV, MCP_PER_CLIENT: {}, MCP_ALL: 'x' }, '203.0.113.7');
    ok('rate limit: a binding without a limit() method is skipped (200)', r2.status === 200, r2.status);
  }
  { // the request body is not read when the limit says no
    // The stream has a high-water mark of 0, so pull runs only when something reads the body. The control request (limit allows) must read it.
    const probe = async (verdict) => { let read = false; const stream = new ReadableStream({ pull(ctl) { read = true; ctl.enqueue(new TextEncoder().encode(JSON.stringify(body()))); ctl.close(); } }, { highWaterMark: 0 });
      const res = await worker.fetch(new Request(URL_MCP, { method: 'POST', headers: { 'content-type': 'application/json', accept: 'application/json', ...H26 }, body: stream, duplex: 'half' }), { ...ENV, MCP_PER_CLIENT: limiter([verdict]) });
      await res.text(); return { status: res.status, read }; };
    const allowed = await probe(true), denied = await probe(false);
    ok('rate limit: the test can see a body read (control: a request that the limit allows reads its body)', allowed.status === 200 && allowed.read === true, JSON.stringify(allowed));
    ok('rate limit: the server does not read the body of a request that is over the limit', denied.status === 429 && denied.read === false, JSON.stringify(denied));
  }
  { // OPTIONS, GET and /status.json are not counted
    const a = limiter([false, false, false, false]), b = limiter([false, false, false, false]); const env = { ...ENV, MCP_PER_CLIENT: a, MCP_ALL: b };
    const o = await worker.fetch(new Request(URL_MCP, { method: 'OPTIONS' }), env), g = await worker.fetch(new Request(URL_MCP, { method: 'GET' }), env);
    const s = await worker.fetch(new Request('https://pq-ledger.estmcmxci.co/status.json'), env);
    ok('rate limit: OPTIONS (204) and GET (405) on /mcp are not counted', o.status === 204 && g.status === 405 && a.keys.length === 0 && b.keys.length === 0, o.status + ' ' + g.status + ' ' + a.keys.length);
    ok('rate limit: /status.json is not counted and is the same (200, the KV text)', s.status === 200 && await s.text() === SAMPLE_TEXT && a.keys.length === 0 && b.keys.length === 0);
  }
  { // the configuration file
    const toml = readFileSync(join(HERE, '../wrangler.toml'), 'utf8');
    const blocks = [...toml.matchAll(/^\[\[ratelimits\]\]\s*\nname = "([A-Z_]+)"\s*\nnamespace_id = "(\d+)"\s*\n\s*\[ratelimits\.simple\]\s*\n\s*limit = (\d+)\s*\n\s*period = (\d+)/gm)].map(m => ({ name: m[1], ns: m[2], limit: +m[3], period: +m[4] }));
    ok('rate limit: wrangler.toml declares MCP_PER_CLIENT and MCP_ALL, with different namespace ids and a period of 10 or 60', blocks.length === 2 && blocks.map(b => b.name).sort().join() === 'MCP_ALL,MCP_PER_CLIENT' && new Set(blocks.map(b => b.ns)).size === 2 && blocks.every(b => b.period === 10 || b.period === 60 && b.limit > 0), JSON.stringify(blocks));
    const pc = blocks.find(b => b.name === 'MCP_PER_CLIENT'), al = blocks.find(b => b.name === 'MCP_ALL');
    ok('rate limit: the limit for all clients is higher than the limit for one client', pc && al && al.limit > pc.limit, JSON.stringify(blocks));
  }
}

// ---- /status.json is unchanged ----
{
  const exp = { 'access-control-allow-origin': '*', 'access-control-allow-methods': 'GET, HEAD, OPTIONS', 'access-control-max-age': '86400', 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=60' };
  const g = await worker.fetch(new Request('https://pq-ledger.estmcmxci.co/status.json'), ENV);
  ok('/status.json: 200, the KV text byte for byte, the same headers', g.status === 200 && await g.text() === SAMPLE_TEXT && Object.entries(exp).every(([k, v]) => g.headers.get(k) === v));
  // Compare with the Worker before this change (the backup), when the backup is on this computer.
  const bk = join(homedir(), 'Desktop/ens-pq-audit/handoff-2026-12-19/backup-before-mcp/index.js');
  if (existsSync(bk)) {
    const d = mkdtempSync(join(tmpdir(), 'mcp-old-'));
    const src = readFileSync(bk, 'utf8').replace(/'\.\/core\.js'/g, JSON.stringify(pathToFileURL(join(HERE, '../src/core.js')).href)).replace(/'\.\.\/\.\.\/data\/([a-z-]+\.json)'/g, (m, f) => JSON.stringify(pathToFileURL(join(HERE, '../../data', f)).href));
    writeFileSync(join(d, 'old.mjs'), src);
    const old = (await import(pathToFileURL(join(d, 'old.mjs')).href)).default;
    let same = true; const cases = [['GET', '/status.json', ENV], ['HEAD', '/status.json', ENV], ['OPTIONS', '/status.json', ENV], ['GET', '/status.json', ENV_EMPTY], ['POST', '/status.json', ENV], ['GET', '/other', ENV], ['GET', '/', ENV], ['DELETE', '/status.json', ENV]];
    for (const [m, p, env] of cases) {
      const a = await old.fetch(new Request('https://pq-ledger.estmcmxci.co' + p, { method: m }), env), b = await worker.fetch(new Request('https://pq-ledger.estmcmxci.co' + p, { method: m }), env);
      const ha = JSON.stringify([...a.headers]), hb = JSON.stringify([...b.headers]); const ta = await a.text(), tb = await b.text();
      if (a.status !== b.status || ha !== hb || ta !== tb) { same = false; console.log('  differs: ' + m + ' ' + p); }
    }
    ok('/status.json and other paths: the same status, headers and body as the Worker before this change (' + cases.length + ' cases)', same);
  } else info('backup-before-mcp/index.js not found: the comparison with the old Worker is skipped');
}

ok('no outside call in any test', outside === 0, outside);
console.log((fails ? 'FAILED ' : 'ALL PASS ') + passes + ' passed, ' + fails + ' failed');
process.exit(fails ? 1 : 0);
