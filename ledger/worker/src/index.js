// enspq.eth ledger status Worker (PRD 8). Scheduled: reads GitHub, approved chain checks and triggers; writes KV.
// fetch: serves the last good status file, read-only, to any origin (a public file).
// Bindings (names only; values live in Cloudflare): STATUS_KV (KV), secrets GITHUB_TOKEN (read-only), RPC_URL,
// and one secret per approved chain check target, named in data/chain-checks.json (target_secret).
import { build, STATUSES } from './core.js';
import index from '../../data/rows-index.json' with { type: 'json' };
import links from '../../data/pr-links.json' with { type: 'json' };
import checks from '../../data/chain-checks.json' with { type: 'json' };
import marks from '../../data/deployed-marks.json' with { type: 'json' };
import triggers from '../../data/triggers.json' with { type: 'json' };
import confirms from '../../data/trigger-confirm.json' with { type: 'json' };
import blocks from '../../data/block-index.json' with { type: 'json' };
import items from '../../data/mcp-items.json' with { type: 'json' };

export const DATA = { index, links, checks, marks, triggers, confirms, blocks };
const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS', 'Access-Control-Max-Age': '86400' };

export async function run(env, http = fetch, now = new Date(), data = DATA) {
  const prev = await env.STATUS_KV.get('last', 'json');
  const out = await build({ data, prev, env, http, now });
  if (out.problems.length) {
    // Never publish a file that breaks the contract; keep the last good one and flag the owner.
    out.flags.push({ kind: 'self-check', msg: out.problems.join('; '), at: out.status.generated_at });
  } else {
    await env.STATUS_KV.put('status.json', JSON.stringify(out.status));
    await env.STATUS_KV.put('last', JSON.stringify({ status: out.status, state: out.state }));
  }
  // Flags are for the owner only; they are not served.
  await env.STATUS_KV.put('flags', JSON.stringify(out.flags));
  return out;
}

export default {
  async scheduled(controller, env, ctx) { ctx.waitUntil(run(env)); },
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/mcp') return handleMcp(request, env);   // MCP server, read-only (PRD 11; owner ruling 2026-12-19)
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (request.method !== 'GET' && request.method !== 'HEAD') return new Response('method not allowed', { status: 405, headers: { ...CORS, Allow: 'GET, HEAD, OPTIONS' } });
    if (url.pathname !== '/status.json') return new Response('not found', { status: 404, headers: CORS });
    const body = await env.STATUS_KV.get('status.json');
    if (!body) return new Response(JSON.stringify({ error: 'no status yet' }), { status: 503, headers: { ...CORS, 'content-type': 'application/json' } });
    return new Response(request.method === 'HEAD' ? null : body, { headers: { ...CORS, 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=60' } });
  },
};

// ==== MCP server (PRD 11; owner ruling 2026-12-19: v1, free, read-only, same Worker, no fee layer) ====
// Streamable HTTP, stateless, JSON-RPC 2.0 over POST /mcp, JSON responses only (no SSE).
// Protocol: 2026-07-28 (the current revision: no handshake, version in each request's _meta), and the earlier
// revisions 2025-11-25, 2025-06-18 and 2025-03-26 (initialize, notifications/initialized, ping) for clients that use them.
// A request reads the bundled data (data/mcp-items.json, made by ../tools/make_mcp_data.py) and the KV key status.json only.
// It makes no outside call. Every string that this part writes is in TEXT, MSG or TOOLS (ASD-STE100; no priority, deadline, price or advice).

const MODERN = ['2026-07-28'];
const LEGACY = ['2025-11-25', '2025-06-18', '2025-03-26'];
const SUPPORTED = [...MODERN, ...LEGACY];
const UPDATE_PATHS = ['user-wallet', 'operator-config', 'redeploy', 'dao-swappable', 'outside-only', 'app-release'];
const MAX_BODY = 65536;        // bytes of one request body
const MAX_RESULT = 524288;     // bytes of one tool result (structured data and its text copy)
const PAGE = { def: 25, max: 100 };
const SERVER_INFO = { name: 'enspq-ledger', title: 'ENS post-quantum ledger', version: '1.0.0' };
const TTL = 3600000;
const PV = 'io.modelcontextprotocol/protocolVersion', CC = 'io.modelcontextprotocol/clientCapabilities', SI = 'io.modelcontextprotocol/serverInfo';

const TEXT = {
  instructions: 'This server gives read-only access to the ENS post-quantum ledger. The ledger has one row for each file or public ENS website that holds at least one finding. A finding is code that relies on cryptography that a cryptographically relevant quantum computer could break. Use list_work to find rows. Use get_item to get one row with its findings, the reason for each finding and the full text of its Atlas cards. Use get_status to get the live status of the rows. Rows come in the order of their row id. The server does not put rows in order of importance. The data names the owner of the code. It does not name who must change the code.',
};

// Messages. Each function gives the text of one error.
const MSG = {
  parse: () => 'Parse error: the body is not valid JSON.',
  batch: () => 'Invalid request: this server does not accept a batch. Send one JSON-RPC message in each POST request.',
  invalid: why => 'Invalid request: ' + why + '.',
  notObject: () => 'the body is not a JSON-RPC object',
  badVersion: () => 'the jsonrpc value is not "2.0"',
  badMethod: () => 'the method is not a string',
  badId: () => 'the id is not a string or a number',
  response: () => 'this server sends no requests, so it does not accept a response',
  contentType: () => 'Invalid request: the Content-Type header must be application/json.',
  accept: () => 'Invalid request: the Accept header must include application/json.',
  tooLarge: n => 'Invalid request: the body is larger than ' + n + ' bytes.',
  origin: () => 'Forbidden: the Origin header is not a valid http or https origin.',
  method: m => 'Method not found: ' + m + '.',
  httpMethod: () => 'Method not allowed. Use POST.',
  rateLimited: () => 'Too many requests. Try again in 60 seconds.',
  params: why => 'Invalid params: ' + why + '.',
  paramsObject: () => 'params is not an object',
  toolName: () => 'params.name is not a string',
  argsObject: () => 'params.arguments is not an object',
  unknownTool: n => 'Unknown tool: ' + n + '. Use tools/list to get the tool names.',
  metaVersion: () => 'Invalid params: _meta does not include ' + PV + '.',
  metaCaps: () => 'Invalid params: _meta does not include ' + CC + '.',
  unsupported: () => 'Unsupported protocol version',
  hdrMissing: h => 'Header mismatch: the ' + h + ' header is missing.',
  hdrDiffers: (h, v, b) => 'Header mismatch: the ' + h + ' header value ' + JSON.stringify(v) + ' is not the same as the body value ' + JSON.stringify(b) + '.',
  // tool errors (result with isError true)
  unknownRow: id => 'unknown row id: ' + id + '. Use list_work to get the row ids.',
  unknownRepo: (r, all) => 'unknown repo: ' + r + '. The repo names are: ' + all.join(', ') + '.',
  noStatus: () => 'no status yet',
  noStatusFilter: () => 'no status yet. The status filter is not available until the Worker writes the first status.',
  resultTooLarge: n => 'The result is larger than ' + n + ' bytes. Use a smaller limit.',
  argUnknown: k => 'Invalid argument: ' + k + ' is not a parameter of this tool.',
  argType: (k, t) => 'Invalid argument: ' + k + ' must be ' + t + '.',
  argEnum: (k, vals) => 'Invalid argument: ' + k + ' must be one of: ' + vals.join(', ') + '.',
  argRange: (k, lo, hi) => 'Invalid argument: ' + k + ' must be an integer from ' + lo + ' to ' + hi + '.',
  argRequired: k => 'Invalid argument: ' + k + ' is necessary.',
  argCursor: () => 'Invalid argument: cursor is not a next_cursor value from list_work.',
};

const RO = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };
const TOOLS = [
  {
    name: 'list_work',
    title: 'List ledger rows',
    description: 'Lists the rows of the ledger. A row is one file, or one public ENS website, that holds at least one finding. You can filter by repo, update_path, can_start_today and status. Rows come in the order of their row id. Each row gives its update path, its gate (kind, name, waits_on), can_start_today, its status, the file link, the code link of each finding (lines at the audited commit), the card titles, and the reason for each finding. The result also gives total (the number of rows that agree with the filters) and next_cursor. To get the next page, send next_cursor as cursor. When next_cursor is null, there are no more rows.',
    inputSchema: {
      type: 'object', additionalProperties: false,
      properties: {
        repo: { type: 'string', description: 'Repository name, for example ensdomains/ens-contracts. Gives only the rows of this repository. Website rows have no repository.' },
        update_path: { type: 'string', enum: UPDATE_PATHS, description: 'Update path of the row: user-wallet, operator-config, redeploy, dao-swappable, outside-only or app-release.' },
        can_start_today: { type: 'boolean', description: 'true gives the rows that can start today (the gate waits on nobody). false gives the rows that wait for a party outside ENS.' },
        status: { type: 'string', enum: STATUSES, description: 'Live status of the row: ' + STATUSES.join(', ') + '.' },
        limit: { type: 'integer', minimum: 1, maximum: PAGE.max, default: PAGE.def, description: 'Maximum number of rows on one page. Default ' + PAGE.def + '. Maximum ' + PAGE.max + '.' },
        cursor: { type: 'string', description: 'The next_cursor value of the previous page.' },
      },
    },
    annotations: { title: 'List ledger rows', ...RO },
  },
  {
    name: 'get_item',
    title: 'Get one ledger row',
    description: 'Gets one row of the ledger by its row id. The row id of a file is repo/path, for example ensdomains/ens-contracts/contracts/registry/ENSRegistry.sol. The row id of a website is its domain, for example app.ens.domains. The result gives the row; its findings (symbol, lines, code link, each update path with its gate, scope, status); the reason for each finding; the full text of each Atlas card that the row or one of its findings names; and the live status of the row. The card text and the reasons are the audit text, word for word. The card fields have the names of the Atlas data file: t, title, code, q, brk, now, do, lim and group. Use list_work to get row ids.',
    inputSchema: {
      type: 'object', additionalProperties: false, required: ['id'],
      properties: { id: { type: 'string', description: 'Row id, from list_work.' } },
    },
    annotations: { title: 'Get one ledger row', ...RO },
  },
  {
    name: 'get_status',
    title: 'Get live status',
    description: 'Gets the live status of the ledger. The Worker updates it every 10 minutes from GitHub pull requests and from approved read-only chain checks. The result gives generated_at, the number of rows for each status, and the status and evidence (pull requests, deployed mark) of each row. Send row_id to get one row only. This is the same data as https://pq-ledger.estmcmxci.co/status.json.',
    inputSchema: {
      type: 'object', additionalProperties: false,
      properties: { row_id: { type: 'string', description: 'Row id, from list_work. Optional. Without it, the result gives all rows.' } },
    },
    annotations: { title: 'Get live status', ...RO },
  },
];

// ---- data ----
const ROWS = items.rows;   // sorted by row id in tools/make_mcp_data.py
const BY_ID = new Map(ROWS.map(r => [r.id, r]));
const REPOS = [...new Set(ROWS.map(r => r.repo).filter(Boolean))].sort();

async function readStatus(env) {
  const body = await env.STATUS_KV.get('status.json');
  if (!body) return null;
  try { return JSON.parse(body); } catch { return null; }
}
function rowStatus(r, doc) {
  if (doc && doc.rows && doc.rows[r.id]) return doc.rows[r.id];
  return { status: r.baseline_status };   // no live status: the audit baseline, or null
}
const statusHead = doc => doc ? { status_source: 'live', status_generated_at: doc.generated_at } : { status_source: 'unavailable', status_generated_at: null };

// ---- argument checks: an error here is a tool error (isError true), so the model can correct the call ----
class ArgError extends Error {}
function check(args, tool) {
  const props = tool.inputSchema.properties;
  for (const k of Object.keys(args)) if (!(k in props)) throw new ArgError(MSG.argUnknown(k));
  for (const k of tool.inputSchema.required || []) if (args[k] === undefined) throw new ArgError(MSG.argRequired(k));
  for (const [k, s] of Object.entries(props)) {
    const v = args[k]; if (v === undefined) continue;
    if (s.type === 'string' && typeof v !== 'string') throw new ArgError(MSG.argType(k, 'a string'));
    if (s.type === 'boolean' && typeof v !== 'boolean') throw new ArgError(MSG.argType(k, 'true or false'));
    if (s.type === 'integer' && !(Number.isInteger(v) && v >= s.minimum && v <= s.maximum)) throw new ArgError(MSG.argRange(k, s.minimum, s.maximum));
    if (s.enum && !s.enum.includes(v)) throw new ArgError(MSG.argEnum(k, s.enum));
  }
}

// ---- tools ----
const toolErr = text => ({ error: text });
async function listWork(a, env) {
  if (a.repo !== undefined && !REPOS.includes(a.repo)) return toolErr(MSG.unknownRepo(a.repo, REPOS));
  const limit = a.limit ?? PAGE.def;
  let start = 0;
  if (a.cursor !== undefined) {
    if (!/^(0|[1-9][0-9]{0,5})$/.test(a.cursor)) throw new ArgError(MSG.argCursor());
    start = +a.cursor;
  }
  const doc = await readStatus(env);
  if (a.status !== undefined && !doc) return toolErr(MSG.noStatusFilter());
  const hit = ROWS.filter(r => (a.repo === undefined || r.repo === a.repo)
    && (a.update_path === undefined || r.update_path === a.update_path)
    && (a.can_start_today === undefined || r.can_start_today === a.can_start_today)
    && (a.status === undefined || rowStatus(r, doc).status === a.status));
  const page = hit.slice(start, start + limit);
  const next = start + limit < hit.length ? String(start + limit) : null;
  return {
    total: hit.length, count: page.length, next_cursor: next, ...statusHead(doc),
    rows: page.map(r => ({
      id: r.id, repo: r.repo, path: r.path, kind: r.kind, update_path: r.update_path, gate: r.gate,
      can_start_today: r.can_start_today, status: rowStatus(r, doc).status, file_url: r.file_url,
      card_titles: r.card_titles,
      findings: r.findings.map(f => ({ id: f.id, line_start: f.line_start, line_end: f.line_end, code_url: f.code_url, reason: f.reason })),
    })),
  };
}
async function getItem(a, env) {
  const r = BY_ID.get(a.id); if (!r) return toolErr(MSG.unknownRow(a.id));
  const doc = await readStatus(env);
  const { findings, ...row } = r;
  return {
    // the cards that the row names, then any other card that one of its findings names (two rows name none in ledger.json)
    row, findings, cards: [...new Set([...r.card_ids, ...findings.map(f => f.card_id)])].map(id => ({ id, ...items.cards[id] })),
    status: rowStatus(r, doc), ...statusHead(doc),
  };
}
async function getStatus(a, env) {
  if (a.row_id !== undefined && !BY_ID.has(a.row_id)) return toolErr(MSG.unknownRow(a.row_id));
  const doc = await readStatus(env); if (!doc) return toolErr(MSG.noStatus());
  const out = { generated_at: doc.generated_at, counts: doc.counts };
  if (doc.sample) out.sample = true;
  out.rows = a.row_id === undefined ? doc.rows : { [a.row_id]: doc.rows[a.row_id] };
  return out;
}
const HANDLERS = { list_work: listWork, get_item: getItem, get_status: getStatus };

async function callTool(name, args, env, cap = MAX_RESULT) {
  const tool = TOOLS.find(t => t.name === name);
  let out;
  try { check(args, tool); out = await HANDLERS[name](args, env); }
  catch (e) { if (e instanceof ArgError) out = toolErr(e.message); else throw e; }
  if (out.error) return { content: [{ type: 'text', text: out.error }], isError: true };
  const text = JSON.stringify(out);
  if (2 * text.length > cap) return { content: [{ type: 'text', text: MSG.resultTooLarge(cap) }], isError: true };
  return { content: [{ type: 'text', text }], structuredContent: out, isError: false };
}

// ---- HTTP ----
const MCP_CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Accept, Mcp-Session-Id, MCP-Protocol-Version, Mcp-Method, Mcp-Name, Last-Event-ID',
  'Access-Control-Max-Age': '86400',
};
const json = (status, obj) => new Response(JSON.stringify(obj), { status, headers: { ...MCP_CORS, 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const rpcErr = (status, id, code, message, data) => json(status, { jsonrpc: '2.0', ...(id === undefined ? {} : { id }), error: { code, message, ...(data === undefined ? {} : { data }) } });

// Origin (spec, Security): an Origin header that is present must be a valid http or https origin, else 403.
// Any valid origin is accepted: see MCP.md and the report for the reason.
function originOk(o) {
  if (o === null) return true;
  try { const u = new URL(o); return (u.protocol === 'https:' || u.protocol === 'http:') && u.origin === o; } catch { return false; }
}
async function readBody(request) {
  const len = request.headers.get('content-length');
  if (len !== null && +len > MAX_BODY) return null;
  if (!request.body) return '';
  const reader = request.body.getReader(); const parts = []; let n = 0;
  for (;;) {
    const { done, value } = await reader.read(); if (done) break;
    n += value.byteLength; if (n > MAX_BODY) { try { await reader.cancel(); } catch {} return null; }
    parts.push(value);
  }
  const all = new Uint8Array(n); let o = 0; for (const p of parts) { all.set(p, o); o += p.byteLength; }
  return new TextDecoder().decode(all);
}
// Mcp-Name may use the Base64 form =?base64?...?= (spec, Value Encoding).
function decodeName(v) {
  const m = /^=\?base64\?([A-Za-z0-9+/=]*)\?=$/.exec(v || ''); if (!m) return v;
  try { return new TextDecoder().decode(Uint8Array.from(atob(m[1]), c => c.charCodeAt(0))); } catch { return null; }
}

// ---- Rate limit (owner ruling 2026-12-19: add a rate limit before the deploy) ----
// Two Workers Rate Limiting bindings (wrangler.toml, [[ratelimits]]). MCP_PER_CLIENT uses the client address as its key. MCP_ALL uses one fixed key.
// Cloudflare counts in each of its locations, and the count is approximate. The second check runs only when the first one allows the request, so
// a client that is over its own limit does not use up the allowance of the others. A request over a limit gets 429 before the server reads
// the body or KV. A binding that is missing (a local test) is skipped. A check that throws lets the request through: the limit must not
// take the server down. /status.json has no limit in the Worker.
const RETRY_AFTER = '60';
async function overLimit(request, env) {
  const ip = request.headers.get('cf-connecting-ip') || 'unknown';
  for (const [name, key] of [['MCP_PER_CLIENT', ip], ['MCP_ALL', 'all']]) {
    const lim = env[name];
    if (!lim || typeof lim.limit !== 'function') continue;
    try { const r = await lim.limit({ key }); if (r && r.success === false) return true; } catch { /* the check failed: let the request through */ }
  }
  return false;
}

async function handleMcp(request, env) {
  if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: MCP_CORS });
  if (request.method !== 'POST') return new Response(MSG.httpMethod(), { status: 405, headers: { ...MCP_CORS, Allow: 'POST, OPTIONS' } });
  if (await overLimit(request, env)) {
    const r = rpcErr(429, null, -32029, MSG.rateLimited());
    r.headers.set('Retry-After', RETRY_AFTER); r.headers.set('Access-Control-Expose-Headers', 'Retry-After');
    return r;
  }
  if (!originOk(request.headers.get('origin'))) return rpcErr(403, undefined, -32600, MSG.origin());
  const ct = (request.headers.get('content-type') || '').split(';')[0].trim().toLowerCase();
  if (ct !== 'application/json') return rpcErr(415, undefined, -32600, MSG.contentType());
  const acc = request.headers.get('accept');
  if (acc && !/(application\/json|application\/\*|\*\/\*)/i.test(acc)) return rpcErr(406, undefined, -32600, MSG.accept());
  const raw = await readBody(request);
  if (raw === null) return rpcErr(413, undefined, -32600, MSG.tooLarge(MAX_BODY));
  let msg; try { msg = JSON.parse(raw); } catch { return rpcErr(400, null, -32700, MSG.parse()); }
  if (Array.isArray(msg)) return rpcErr(400, null, -32600, MSG.batch());
  if (!msg || typeof msg !== 'object') return rpcErr(400, null, -32600, MSG.invalid(MSG.notObject()));
  const hasId = 'id' in msg, id = msg.id;
  const idOk = typeof id === 'string' || (typeof id === 'number' && Number.isFinite(id));
  const rid = idOk ? id : null;
  if (msg.jsonrpc !== '2.0') return rpcErr(400, rid, -32600, MSG.invalid(MSG.badVersion()));
  if (!('method' in msg) && ('result' in msg || 'error' in msg)) return rpcErr(400, rid, -32600, MSG.invalid(MSG.response()));
  if (typeof msg.method !== 'string') return rpcErr(400, rid, -32600, MSG.invalid(MSG.badMethod()));
  if (hasId && !idOk) return rpcErr(400, null, -32600, MSG.invalid(MSG.badId()));
  if (!hasId) return new Response(null, { status: 202, headers: MCP_CORS });   // a notification (notifications/initialized and others): accepted, no body
  const params = msg.params === undefined ? {} : msg.params;
  if (!params || typeof params !== 'object' || Array.isArray(params)) return rpcErr(400, id, -32602, MSG.params(MSG.paramsObject()));

  // Which revision? initialize: the earlier handshake. _meta version or a header that is not an earlier revision: 2026-07-28.
  const meta = params._meta && typeof params._meta === 'object' ? params._meta : {};
  const mv = meta[PV], hv = request.headers.get('mcp-protocol-version');
  let modern = false;
  if (msg.method === 'initialize') modern = false;
  else if (mv !== undefined && !(LEGACY.includes(mv) && hv === mv)) modern = true;
  else if (hv !== null && !LEGACY.includes(hv)) modern = true;

  if (modern) {
    if (hv === null) return rpcErr(400, id, -32020, MSG.hdrMissing('MCP-Protocol-Version'));
    if (!SUPPORTED.includes(hv)) return rpcErr(400, id, -32022, MSG.unsupported(), { supported: SUPPORTED, requested: hv });
    if (typeof mv !== 'string') return rpcErr(400, id, -32602, MSG.metaVersion());
    if (mv !== hv) return rpcErr(400, id, -32020, MSG.hdrDiffers('MCP-Protocol-Version', hv, mv));
    if (!MODERN.includes(mv)) return rpcErr(400, id, -32022, MSG.unsupported(), { supported: SUPPORTED, requested: mv });
    if (!meta[CC] || typeof meta[CC] !== 'object') return rpcErr(400, id, -32602, MSG.metaCaps());
    const hm = request.headers.get('mcp-method');
    if (hm === null) return rpcErr(400, id, -32020, MSG.hdrMissing('Mcp-Method'));
    if (hm !== msg.method) return rpcErr(400, id, -32020, MSG.hdrDiffers('Mcp-Method', hm, msg.method));
    if (msg.method === 'tools/call') {
      const hn = request.headers.get('mcp-name');
      if (hn === null) return rpcErr(400, id, -32020, MSG.hdrMissing('Mcp-Name'));
      if (decodeName(hn) !== params.name) return rpcErr(400, id, -32020, MSG.hdrDiffers('Mcp-Name', hn, params.name));
    }
  }
  // Earlier revisions: no header means 2025-03-26 (spec). A header that is present is one of LEGACY here.

  const ok = result => json(200, { jsonrpc: '2.0', id, result: modern ? { resultType: 'complete', ...result, _meta: { [SI]: SERVER_INFO } } : result });
  const discover = () => ({ supportedVersions: SUPPORTED, capabilities: { tools: { listChanged: false } }, serverInfo: SERVER_INFO, instructions: TEXT.instructions, ttlMs: TTL, cacheScope: 'public' });
  switch (msg.method) {
    case 'initialize': {
      if (modern) break;
      const asked = params.protocolVersion;
      return ok({ protocolVersion: LEGACY.includes(asked) ? asked : LEGACY[0], capabilities: { tools: { listChanged: false } }, serverInfo: SERVER_INFO, instructions: TEXT.instructions });
    }
    case 'ping': if (modern) break; return ok({});
    case 'server/discover': { const d = discover(); if (modern) delete d.serverInfo; return ok(d); }
    case 'tools/list': return ok(modern ? { tools: TOOLS, ttlMs: TTL, cacheScope: 'public' } : { tools: TOOLS });
    case 'tools/call': {
      if (typeof params.name !== 'string') return rpcErr(modern ? 400 : 200, id, -32602, MSG.params(MSG.toolName()));
      if (!TOOLS.some(t => t.name === params.name)) return rpcErr(modern ? 400 : 200, id, -32602, MSG.unknownTool(params.name));
      const args = params.arguments === undefined ? {} : params.arguments;
      if (!args || typeof args !== 'object' || Array.isArray(args)) return rpcErr(modern ? 400 : 200, id, -32602, MSG.params(MSG.argsObject()));
      return ok(await callTool(params.name, args, env));
    }
  }
  return rpcErr(modern ? 404 : 200, id, -32601, MSG.method(msg.method));
}

// One named export for the tests. The Workers runtime accepts only handlers and objects as named exports of the main module
// (a number or an array there stops the Worker at load), so the MCP part exports this one object.
export const MCP = { handleMcp, callTool, originOk, TOOLS, TEXT, MSG, MODERN, LEGACY, SUPPORTED, UPDATE_PATHS, MAX_BODY, MAX_RESULT, PAGE, SERVER_INFO, MCP_CORS, REPOS };
