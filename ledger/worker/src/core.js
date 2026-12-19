// enspq.eth ledger status: the pure logic of the Worker (PRD 6, 6a, 7, 8; decisions 95, 99, 101, 123).
// No I/O here except through the injected `http` function, so the tests can mock GitHub, the chain and the trigger sources.
// Read-only: GitHub GET only; the chain is read with eth_call only. Nothing here writes to a third party.

export const STATUSES = ['not_started', 'in_progress', 'merged', 'deployed', 'retired', 'not_yet_deployed', 'published_only'];
const RANK = { not_started: 0, in_progress: 1, merged: 2, deployed: 3 };
const MAINT = new Set(['OWNER', 'MEMBER', 'COLLABORATOR']);          // decision 123c
const CHAIN_PATHS = new Set(['redeploy', 'dao-swappable', 'operator-config']); // decision 99
const PR_RX = /^https:\/\/github\.com\/([A-Za-z0-9_.-]+)\/([A-Za-z0-9_.-]+)\/pull\/([1-9][0-9]*)$/;
const ADDR_RX = /0x[0-9a-fA-F]{40}(?![0-9a-fA-F])/;
const UA = 'enspq-ledger-status';

// Parties of a row's "waits on" value. "browsers and certificate authorities" is one party.
const WHOLE = ['browsers and certificate authorities'];
export function parties(waitsOn) {
  if (!waitsOn) return [];
  let s = waitsOn; const out = [];
  for (const w of WHOLE) if (s.includes(w)) { out.push(w); s = s.replace(w, ''); }
  return out.concat(s.split(/,\s*|\s+and\s+/).map(x => x.trim()).filter(Boolean));
}

// ---- GitHub: is this pull request counted, and in what state? ----
async function readPR(http, token, url, declared) {
  const m = PR_RX.exec(url); if (!m) return { error: 'bad url' };
  const api = `https://api.github.com/repos/${m[1]}/${m[2]}/pulls/${m[3]}`;
  const h = { Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': UA, Authorization: `Bearer ${token}` };
  const pr = await http(api, { method: 'GET', headers: h });
  if (!pr.ok) return { error: `GitHub ${pr.status}` };
  const p = await pr.json();
  if (p.merged_at) return { state: 'merged', counted_by: 'merged' };
  if (p.state !== 'open') return { uncounted: 'closed without merge' };
  const seen = new Set();
  if (MAINT.has(p.author_association)) seen.add('opened');
  if (declared === 'reviewed' || declared === 'approved') {
    const rv = await http(`${api}/reviews?per_page=100`, { method: 'GET', headers: h });
    if (!rv.ok) return { error: `GitHub ${rv.status}` };
    for (const r of await rv.json()) if (MAINT.has(r.author_association)) { seen.add('reviewed'); if (r.state === 'APPROVED') seen.add('approved'); }
  }
  // The owner's link names the maintainer action that makes it count (PRD 7). It counts only when the API shows that action.
  if (declared !== 'merged' && seen.has(declared)) return { state: 'open', counted_by: declared };
  return { uncounted: `the "${declared}" action by a maintainer is not seen` };
}

// ---- discovery: pull requests that change an audited code block (owner, 2026-12-16) ----
// A row moves when a pull request in its repository changes one of its pinned code blocks (data/block-index.json).
// The status states a fact ("the audited code changed") and links the pull request; the maintainer rule (decision 123c) still applies.
const norm = t => t.replace(/\s+/g, ' ').trim();
async function sha256hex(text) {
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(d)].map(x => x.toString(16).padStart(2, '0')).join('');
}
// Where is each block in this version of the file? Exact content first; else its header line (the code moved or changed).
export async function locateBlocks(text, blocks) {
  const lines = text.split('\n'); const out = [];
  for (const b of blocks) {
    const starts = []; for (let i = 0; i < lines.length; i++) if (lines[i].trim() === b.header) starts.push(i);
    let hit = null;
    for (const i of starts) if (await sha256hex(norm(lines.slice(i, i + b.lines).join('\n'))) === b.norm_sha256) { hit = { start: i + 1, end: i + b.lines, exact: true }; break; }
    if (!hit && starts.length === 1) hit = { start: starts[0] + 1, end: starts[0] + b.lines, exact: false };
    out.push({ ...b, at: hit });
  }
  return out;
}
// The exposed lines (the anchor): found by the hash of each line, so the anchor is found after the code around it moves or changes.
export async function lineHashes(text) {
  const out = [];
  for (const l of text.split('\n')) out.push((await sha256hex(norm(l))).slice(0, 16));
  return out;
}
// offs: anchor offsets from the block start; hs: their line hashes. Returns the 1-based lines, null, or 'ambiguous'.
export function findAnchor(H, offs, hs, near) {
  const rel = offs.map(o => o - offs[0]); const found = [];
  for (let i = 0; i < H.length; i++) {
    if (H[i] !== hs[0]) continue;
    if (rel.every((r, k) => H[i + r] === hs[k])) found.push(rel.map(r => i + r + 1));
  }
  if (found.length <= 1) return found[0] || null;
  if (near) { // more than one: take the one inside the located block, if exactly one is
    const inside = found.filter(ls => ls[0] >= near.start && ls[ls.length - 1] <= near.end);
    const want = found.filter(ls => ls[0] === near.start + offs[0]);
    if (want.length === 1) return want[0];
    if (inside.length === 1) return inside[0];
  }
  return 'ambiguous';
}

// Does the diff remove the exposed operation? True if a removed line on the anchor names one of its tokens,
// and no added line of the same hunk names any of them (the operation is gone or replaced, not only edited or moved).
// Forms that still count as the same token: a helper that returns the caller is not a removal of the sender check.
const TOKEN_FORMS = { sender: ['_msgSender', 'msgSender'] };
export function exposedRemoved(patch, anchorLines, tokens) {
  const esc = t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const rxs = tokens.flatMap(t => [t, ...(TOKEN_FORMS[t] || [])]).map(t => new RegExp(`(^|[^A-Za-z0-9_$])${esc(t)}($|[^A-Za-z0-9_$])`));
  const has = l => rxs.some(r => r.test(l));
  const hrx = /^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@/; const A = new Set(anchorLines);
  let old = 0, inH = false, oldHas = false, newHas = false, any = false;
  const end = () => { if (oldHas && !newHas) any = true; oldHas = newHas = false; };
  for (const line of (patch || '').split('\n')) {
    const m = hrx.exec(line);
    if (m) { end(); old = +m[1]; inH = true; continue; }
    if (!inH) continue;
    if (line.startsWith('-')) { if (A.has(old) && has(line.slice(1))) oldHas = true; old++; }
    else if (line.startsWith('+')) { if (has(line.slice(1))) newHas = true; }
    else old++;
  }
  end(); return any;
}

// Old-side line ranges that a unified diff changes. A pure insertion counts at the line it follows.
export function changedOldRanges(patch) {
  const r = []; const rx = /^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@/;
  let old = 0, inHunk = false, runStart = null;
  const close = () => { if (runStart !== null) { r.push([runStart, Math.max(runStart, old - 1)]); runStart = null; } };
  for (const line of (patch || '').split('\n')) {
    const m = rx.exec(line);
    if (m) { close(); old = +m[1]; inHunk = true; continue; }
    if (!inHunk) continue;
    if (line.startsWith('-')) { if (runStart === null) runStart = old; old++; }
    else if (line.startsWith('+')) { if (runStart === null) runStart = Math.max(1, old - 1); }
    else { close(); old++; }
  }
  close(); return r;
}
const GH = token => ({ Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': UA, Authorization: `Bearer ${token}` });
// One pull request: which rows does it touch, and does it count?
async function examinePR(http, token, repo, pr, files, blocksByPath) {
  const touched = new Set(); const notes = [];
  for (const f of files) {
    const blocks = blocksByPath[f.filename]; if (!blocks) continue;
    if (f.status === 'removed') { blocks.forEach(b => touched.add(b.row)); continue; }   // the file with the audited code is deleted
    if (!f.patch) { notes.push(`${f.filename}: no patch from GitHub (diff too large); not counted`); continue; }
    if (f.status === 'added') continue;
    const raw = await http(`https://raw.githubusercontent.com/${repo}/${pr.base_sha}/${f.filename}`, { method: 'GET', headers: { 'User-Agent': UA } });
    if (!raw.ok) { notes.push(`${f.filename}: base file ${raw.status}`); continue; }
    const text = await raw.text();
    const located = await locateBlocks(text, blocks);
    const ranges = changedOldRanges(f.patch);
    const hits = ls => ranges.some(([x, y]) => ls.some(l => x <= l && l <= y));
    let H = null;
    for (const b of located) {
      const blockHit = b.at && ranges.some(([x, y]) => x <= b.at.end && y >= b.at.start);
      if (!b.anchor?.length || !b.anchor_hash?.length) { if (blockHit) notes.push(`${f.filename}: changes the audited block of ${b.row}, which has no exposed lines on record; not counted`); continue; }
      H ||= await lineHashes(text);
      const at = findAnchor(H, b.anchor, b.anchor_hash, b.at);
      if (at === 'ambiguous') { notes.push(`${f.filename}: exposed lines of ${b.row} found more than once in the base version; not counted`); continue; }
      if (!at) { notes.push(`${f.filename}: exposed lines of ${b.row} not found in the base version (changed earlier); not counted`); continue; }
      if (hits(at)) {
        if (!b.tokens?.length) { notes.push(`${f.filename}: changes the exposed lines of ${b.row}, which has no operation name on record; not counted`); continue; }
        if (exposedRemoved(f.patch, at, b.tokens)) touched.add(b.row);
        else notes.push(`${f.filename}: changes the exposed lines of ${b.row} but keeps the exposed operation; not counted`);
      }
      else if (blockHit) notes.push(`${f.filename}: changes the audited block of ${b.row} but not its exposed lines; not counted`);
    }
  }
  return { rows: [...touched], notes };
}
async function countedBy(http, token, repo, pr) {
  if (pr.merged) return { state: 'merged', counted_by: 'merged' };
  if (pr.state !== 'open') return null;
  const rv = await http(`https://api.github.com/repos/${repo}/pulls/${pr.number}/reviews?per_page=100`, { method: 'GET', headers: GH(token) });
  const seen = new Set(); if (MAINT.has(pr.author_association)) seen.add('opened');
  if (rv.ok) for (const r of await rv.json()) if (MAINT.has(r.author_association)) { seen.add('reviewed'); if (r.state === 'APPROVED') seen.add('approved'); }
  for (const k of ['approved', 'reviewed', 'opened']) if (seen.has(k)) return { state: 'open', counted_by: k };
  return { state: 'open', counted_by: null };
}
// Work through the repositories in turn, within the call budget. Keeps a cursor per repository in state.
async function discover({ http: outer, budget: total, cap, token, blockIndex, prevDisc, flag }) {
  // its own share of the run's calls, so the trigger reads after it always have room
  let used = 0; const budget = { left: () => Math.min(total.left(), cap - used) };
  const http = (u, o) => { used++; return outer(u, o); };
  const disc = { cursor: prevDisc?.cursor || 0, since: { ...(prevDisc?.since || {}) }, prs: { ...(prevDisc?.prs || {}) } };
  const repos = Object.keys(blockIndex.repos); if (!repos.length || !token) return disc;
  for (let n = 0; n < repos.length; n++) {
    if (budget.left() < 6) break;
    const repo = repos[disc.cursor % repos.length];
    const since = disc.since[repo] || blockIndex.since;
    const q = encodeURIComponent(`repo:${repo} is:pr updated:>${since}`);
    const sr = await http(`https://api.github.com/search/issues?q=${q}&sort=updated&order=asc&per_page=20`, { method: 'GET', headers: GH(token) });
    if (!sr.ok) { flag('github', `${repo}: search ${sr.status}`); break; }
    const items = (await sr.json()).items || [];
    let done = true;
    for (const it of items) {
      if (budget.left() < 4) { done = false; break; }
      const key = `${repo}#${it.number}`; const url = `https://github.com/${repo}/pull/${it.number}`;
      const pr = await (await http(`https://api.github.com/repos/${repo}/pulls/${it.number}`, { method: 'GET', headers: GH(token) })).json();
      const pinfo = { number: it.number, state: pr.state, merged: !!pr.merged_at, author_association: pr.author_association, base_sha: pr.base?.sha };
      if (pr.state !== 'open' && !pr.merged_at) { delete disc.prs[key]; disc.since[repo] = it.updated_at; continue; }   // closed without merge: does not count
      let rows = disc.prs[key]?.rows;
      if (!rows || disc.prs[key]?.head !== pr.head?.sha) {
        const fr = await http(`https://api.github.com/repos/${repo}/pulls/${it.number}/files?per_page=100`, { method: 'GET', headers: GH(token) });
        if (!fr.ok) { flag('github', `${url}: files ${fr.status}`); done = false; break; }
        const ex = await examinePR(http, token, repo, pinfo, await fr.json(), blockIndex.repos[repo]);
        ex.notes.forEach(m => flag('discovery', `${url}: ${m}`)); rows = ex.rows;
      }
      if (!rows.length) { delete disc.prs[key]; disc.since[repo] = it.updated_at; continue; }
      const c = await countedBy(http, token, repo, pinfo);
      disc.prs[key] = { url, rows, head: pr.head?.sha, state: c?.state, counted_by: c?.counted_by };
      if (c && !c.counted_by) flag('discovery', `${url} changes audited code of ${rows.length} row(s); no maintainer action yet, not counted`);
      disc.since[repo] = it.updated_at;
    }
    if (done) disc.cursor = (disc.cursor + 1) % repos.length; else break;
  }
  return disc;
}

// ---- chain: one approved read-only call (decisions 99, 101c). The target address is a Worker secret, never in a file. ----
const hex32 = n => BigInt(n).toString(16).padStart(64, '0');
function encodeArgs(args) {
  return (args || []).map(a => {
    if (a.type === 'bool') return hex32(a.value ? 1 : 0);
    if (/^uint(8|16|32|64|128|256)$/.test(a.type)) { const v = BigInt(a.value); if (v < 0n) throw new Error('negative uint'); return hex32(v); }
    throw new Error(`argument type ${a.type} is not supported`);
  }).join('');
}
async function runCheck(http, env, c) {
  const to = env[c.target_secret]; if (!to) return { error: `secret ${c.target_secret} is not set` };
  if (!env.RPC_URL) return { error: 'secret RPC_URL is not set' };
  const data = c.selector + encodeArgs(c.args);
  const res = await http(env.RPC_URL, { method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'eth_call', params: [{ to, data }, 'latest'] }) });
  if (!res.ok) return { error: `RPC ${res.status}` };
  const j = await res.json(); if (j.error || typeof j.result !== 'string') return { error: 'RPC error' };
  const word = BigInt('0x' + (j.result.slice(2, 66) || '0'));
  const pass = 'equals' in c.expect ? word === BigInt(c.expect.equals) : word !== 0n;
  return { pass };
}

// ---- triggers (PRD 6a; decisions 95a, 101b) ----
async function sha256(text) {
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(d)].map(b => b.toString(16).padStart(2, '0')).join('');
}
// The part of a watched page to compare: the text between two literal markers (t.part = {start, end}).
// No part: the whole body. A marker that is not in the body: null (the run keeps the last reading and flags the owner).
export function watchedText(body, part) {
  if (!part) return body;
  const i = body.indexOf(part.start); if (i < 0) return null;
  const j = body.indexOf(part.end, i + part.start.length); if (j < 0) return null;
  return body.slice(i, j + part.end.length);
}
async function readTrigger(http, t, prevHash) {
  if (t.kind === 'eip') {
    if (!t.eip) return { unset: true };
    const r = await http(`https://raw.githubusercontent.com/ethereum/EIPs/master/EIPS/eip-${t.eip}.md`, { method: 'GET', headers: { 'User-Agent': UA } });
    if (!r.ok) return { error: `EIP source ${r.status}` };
    const st = (/^status:\s*(.+)$/m.exec(await r.text()) || [])[1]?.trim();
    return { fired: (t.fire_on || ['Final']).includes(st), link: `https://eips.ethereum.org/EIPS/eip-${t.eip}`, observed: st || 'no status' };
  }
  if (t.kind === 'iana') {
    if (!t.mnemonics || !t.mnemonics.length) return { unset: true };
    const r = await http('https://www.iana.org/assignments/dns-sec-alg-numbers/dns-sec-alg-numbers-1.csv', { method: 'GET', headers: { 'User-Agent': UA } });
    if (!r.ok) return { error: `IANA ${r.status}` };
    const text = await r.text();
    const hit = t.mnemonics.find(mn => new RegExp(`(^|,)"?${mn.replace(/[^A-Za-z0-9-]/g, '')}"?(,|$)`, 'm').test(text));
    return { fired: !!hit, link: 'https://www.iana.org/assignments/dns-sec-alg-numbers/', observed: hit || 'none of the listed algorithms' };
  }
  if (t.kind === 'watch') {
    if (!t.url) return { unset: true };
    const r = await http(t.url, { method: 'GET', headers: { 'User-Agent': UA } });
    if (!r.ok) return { error: `source ${r.status}` };
    const text = watchedText(await r.text(), t.part);
    if (text === null) return { error: 'watched part not found' };
    const h = await sha256(text);
    return { hash: h, changed: !!prevHash && prevHash !== h };
  }
  return { error: `unknown kind ${t.kind}` };
}

// ---- self-check before a write: the same rules as tools/check_status.py that the Worker can break ----
export function selfCheck(doc, index) {
  const p = []; const ids = new Set(index.rows.map(r => r.id));
  const keys = Object.keys(doc.rows);
  if (keys.length !== ids.size || !keys.every(k => ids.has(k))) p.push('row IDs differ from the row list');
  const t = Object.fromEntries(STATUSES.map(s => [s, 0])); for (const r of Object.values(doc.rows)) t[r.status]++;
  if (STATUSES.some(s => t[s] !== doc.counts[s])) p.push('counts differ from the rows');
  if (ADDR_RX.test(JSON.stringify(doc))) p.push('an address in the output');
  return p;
}

// ---- one run ----
// data: { index, links, checks, marks, triggers, confirms }   (the bundled data files)
// prev: the last good { status, state } from KV, or null.  env: secrets.  http: fetch.  now: Date.
export async function build({ data, prev, env, http, now }) {
  const at = now.toISOString().replace(/\.\d{3}Z$/, 'Z');
  const flags = []; const flag = (kind, msg) => flags.push({ kind, msg, at });
  const prevRows = prev?.status?.rows || {};
  const state = { watch: { ...(prev?.state?.watch || {}) } };
  const byId = Object.fromEntries(data.index.rows.map(r => [r.id, r]));

  // Call budget for one run (Cloudflare caps outside calls per invocation). SUBREQUEST_BUDGET: a plain number, not a secret.
  const cap = +(env.SUBREQUEST_BUDGET || 0) || Infinity; let used = 0;
  const budget = { left: () => cap - used };
  const rawHttp = http;
  http = async (u, o) => { if (used >= cap) throw new Error('call budget used up'); used++; return rawHttp(u, o); };

  // 1. pull requests (PRD 7, decision 123c)
  const prs = {};   // row -> [{url, state, counted_by}]
  for (const l of data.links.links) {
    if (!byId[l.row]) { flag('link', `link to unknown row ${l.row}`); continue; }
    let r;
    try { r = await readPR(http, env.GITHUB_TOKEN, l.pr, l.counts_by); } catch (e) { r = { error: 'GitHub request failed' }; }
    if (r.error) {
      // Keep the last good reading of this link; with none, it does not count (the lower status shows).
      const old = (prevRows[l.row]?.evidence?.prs || []).find(x => x.url === l.pr);
      if (old) (prs[l.row] ||= []).push(old);
      flag('github', `${l.pr}: ${r.error}${old ? '; kept the last reading' : ''}`);
      continue;
    }
    if (r.uncounted) { flag('link', `${l.pr} does not count: ${r.uncounted}`); continue; }
    (prs[l.row] ||= []).push({ url: l.pr, state: r.state, counted_by: r.counted_by });
  }

  // 1b. pull requests found by the audited code blocks they change (owner, 2026-12-16)
  if (data.blocks) {
    let disc; try { disc = await discover({ http, budget, cap: +(env.DISCOVERY_CALLS || 0) || Infinity, token: env.GITHUB_TOKEN, blockIndex: data.blocks, prevDisc: prev?.state?.discovery, flag }); }
    catch (e) { disc = prev?.state?.discovery || null; flag('discovery', `stopped: ${e.message}; kept the last reading`); }
    if (disc) {
      state.discovery = disc;
      for (const d of Object.values(disc.prs)) {
        if (!d.counted_by) continue;
        for (const row of d.rows) {
          if (!byId[row]) continue;
          const list = (prs[row] ||= []);
          if (!list.some(x => x.url === d.url)) list.push({ url: d.url, state: d.state, counted_by: d.counted_by });
        }
      }
    }
  }

  // 2. deployed: an approved chain check, or the owner's mark (decisions 99, 101c, 123b)
  const deployed = {};
  for (const c of data.checks.checks) {
    const row = byId[c.row];
    if (!row || !c.approved_on) continue;
    if (!CHAIN_PATHS.has(row.update_path)) { flag('chain', `check on ${c.row} skipped: update path ${row.update_path} takes no chain check`); continue; }
    if (!(prs[c.row] || []).some(x => x.state === 'merged')) continue;
    let r; try { r = await runCheck(http, env, c); } catch (e) { r = { error: 'chain request failed' }; }
    if (r.error) {
      const old = prevRows[c.row]?.evidence?.deployed;
      if (old && old.by === 'chain_check') deployed[c.row] = old;
      flag('chain', `${c.row}: ${r.error}${old ? '; kept the last reading' : ''}`); continue;
    }
    if (r.pass) deployed[c.row] = { by: 'chain_check', sentence: c.sentence, checked_at: at };
  }
  for (const m of data.marks.marks) {
    const row = byId[m.row]; if (!row) { flag('mark', `mark on unknown row ${m.row}`); continue; }
    if (row.update_path === 'user-wallet') { flag('mark', `${m.row}: a wallet-upgrade row never shows deployed`); continue; }
    if (!(prs[m.row] || []).some(x => x.state === 'merged')) { flag('mark', `${m.row}: marked deployed but no merged pull request counts; shows the lower status`); continue; }
    if (!deployed[m.row]) deployed[m.row] = { by: 'owner_mark', sentence: m.sentence, checked_at: `${m.marked_on}T00:00:00Z` };
  }

  // 3. triggers (PRD 6a): EIP and IANA fire by themselves; any other source only flags the owner.
  const fired = {};   // party -> {source, link}
  const units = []; for (const t of data.triggers.triggers) { if (t.kind === 'watch' && Array.isArray(t.urls)) units.push({ t, multi: true }); else units.push({ t }); }
  const per = +(env.TRIGGERS_PER_RUN || 0);
  let pick = units;
  if (per > 0 && per < units.length) {
    const c0 = (prev?.state?.trigger_cursor || 0) % units.length;
    pick = Array.from({ length: per }, (_, i) => units[(c0 + i) % units.length]);
    state.trigger_cursor = (c0 + per) % units.length;
    const read = new Set(pick.map(u => u.t.party));
    for (const [party, f] of Object.entries(prev?.state?.fired_auto || {})) if (!read.has(party)) fired[party] = f;
  }
  for (const t of pick.map(u => u.t)) {
    // several sources for one party (owner, 2026-12-15): urls = [{url, part?}]. Each source keeps its own hash; any change flags the owner.
    if (t.kind === 'watch' && Array.isArray(t.urls)) {
      for (const s of t.urls) {
        const key = `${t.party} <${s.url}>`;
        let r; try { r = await readTrigger(http, { kind: 'watch', url: s.url, part: s.part }, state.watch[key]); } catch (e) { r = { error: 'request failed' }; }
        if (r.error) { flag('trigger', `${t.party}: ${s.url}: ${r.error}`); continue; }
        if (r.changed) flag('trigger', `${t.party}: the watched source ${s.url} changed; confirm in data/trigger-confirm.json if the trigger fired`);
        state.watch[key] = r.hash;
      }
      continue;
    }
    let r; try { r = await readTrigger(http, t, state.watch[t.party]); } catch (e) { r = { error: 'request failed' }; }
    if (r.unset) continue;
    if (r.error) {
      const old = prev?.state?.fired?.[t.party];
      if (old) fired[t.party] = old;
      flag('trigger', `${t.party}: ${r.error}${old ? '; kept the last reading' : ''}`); continue;
    }
    if (t.kind === 'watch') { if (r.changed) flag('trigger', `${t.party}: the watched source changed; confirm in data/trigger-confirm.json if the trigger fired`); state.watch[t.party] = r.hash; continue; }
    if (r.fired) fired[t.party] = { source: t.kind, link: r.link };
  }
  state.fired_auto = { ...fired };
  for (const c of data.confirms.confirmed) if (!fired[c.party]) fired[c.party] = { source: 'owner', link: null };
  state.fired = fired;

  // 4. rows
  const rows = {};
  for (const ix of data.index.rows) {
    const p = (prs[ix.id] || []).sort((a, b) => a.url.localeCompare(b.url));
    let status = 'not_started';
    if (p.some(x => x.state === 'merged')) status = deployed[ix.id] && ix.update_path !== 'user-wallet' ? 'deployed' : 'merged';
    else if (p.some(x => x.state === 'open')) status = 'in_progress';
    const ev = {};
    if (status === 'not_started' && ix.baseline) { status = ix.baseline; ev.audit = true; }
    else {
      // A merged row shows only its merged pull requests; an in-progress row shows its open ones.
      const keep = status === 'in_progress' ? p : p.filter(x => x.state === 'merged');
      if (keep.length) ev.prs = keep;
      if (status === 'deployed') ev.deployed = deployed[ix.id];
    }
    const row = { status, evidence: ev };
    if (ix.gate.kind === 'o') {
      const ps = parties(ix.gate.waits_on), f = ps.map(x => fired[x]);
      if (ps.length && f.every(Boolean)) {
        const src = f.every(x => x.source === 'eip') ? 'eip' : f.every(x => x.source === 'iana') ? 'iana' : 'owner';
        const links = [...new Set(f.map(x => x.link))];
        // One link only, and only to an EIP or IANA page (PRD 9). A mix of sources shows no link.
        row.trigger = { state: 'fired', source: src, link: src === 'owner' ? null : links.sort()[0] };
      }
    }
    rows[ix.id] = row;
  }
  const counts = Object.fromEntries(STATUSES.map(s => [s, 0])); for (const r of Object.values(rows)) counts[r.status]++;
  const status = { schema: 1, generated_at: at, counts, rows };
  const problems = selfCheck(status, data.index);
  return { status, state, flags, problems };
}
