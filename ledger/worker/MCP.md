# MCP server of the ENS post-quantum ledger

The ledger Worker has a read-only MCP server. An agent can use it to read the ledger rows, the findings, the audit reason for each finding, the Atlas card text and the live status.

**The server is available only after the owner deploys the Worker.** Until then, the endpoint below does not answer.

## Endpoint

`POST https://pq-ledger.estmcmxci.co/mcp`

- Transport: Streamable HTTP, stateless. The body is one JSON-RPC 2.0 message. The server answers with JSON. It does not use SSE.
- Protocol versions:
  - `2026-07-28` (the current revision). There is no handshake. Each request has `_meta` with `io.modelcontextprotocol/protocolVersion` and `io.modelcontextprotocol/clientCapabilities`, and the headers `MCP-Protocol-Version`, `Mcp-Method` and (for `tools/call`) `Mcp-Name`. Use `server/discover` to get the versions and the tools capability.
  - `2025-11-25`, `2025-06-18` and `2025-03-26` (the earlier revisions). The client sends `initialize`, then `notifications/initialized`. The server also answers `ping`. A request with no `MCP-Protocol-Version` header is a `2025-03-26` request.
- No session. The server does not send `Mcp-Session-Id`. It ignores that header.
- No sign-in and no cost.
- A request reads the data in the Worker bundle and the KV key `status.json`. It makes no outside call.
- The same Worker serves `/status.json`. The MCP server does not change it.

## Rate limit

The server limits the POST requests to `/mcp`. One client address may send 60 requests in 60 seconds. All clients together may send 600 requests in 60 seconds. Cloudflare counts the requests in each of its locations, and the count is approximate. A request over a limit gets HTTP 429, the header `Retry-After: 60` and this body:

```json
{"jsonrpc":"2.0","id":null,"error":{"code":-32029,"message":"Too many requests. Try again in 60 seconds."}}
```

The server reads no body and no KV key for a request that is over a limit. A preflight (`OPTIONS`) request and a `GET` request are not counted. `/status.json` has no limit in the Worker.

## Tools

All three tools are read-only (`readOnlyHint: true`, `destructiveHint: false`, `openWorldHint: false`). Each result has `structuredContent` and the same JSON as text.

Rows come in the order of their row id. The server does not put rows in order of importance.

### list_work

Lists the rows. A row is one file, or one public ENS website, that holds at least one finding.

| Parameter | Type | Meaning |
| --- | --- | --- |
| `repo` | string | Repository name, for example `ensdomains/ens-contracts`. Website rows have no repository. |
| `update_path` | string | `user-wallet`, `operator-config`, `redeploy`, `dao-swappable`, `outside-only` or `app-release`. |
| `can_start_today` | boolean | `true`: the gate waits on nobody. `false`: the row waits for a party outside ENS. |
| `status` | string | Live status: `not_started`, `in_progress`, `merged`, `deployed`, `retired`, `not_yet_deployed`, `published_only`. |
| `limit` | integer | Rows on one page. Default 25. Maximum 100. |
| `cursor` | string | The `next_cursor` value of the previous page. |

Each row gives: `id`, `repo`, `path`, `kind`, `update_path`, `gate` (`kind`, `name`, `waits_on`), `can_start_today`, `status`, `file_url`, `card_titles`, and `findings` (`id`, `line_start`, `line_end`, `code_url`, `reason`). The result also gives `total`, `count`, `next_cursor`, `status_source` and `status_generated_at`. When `next_cursor` is `null`, there are no more rows.

Example call:

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"list_work","arguments":{"repo":"ensdomains/ens-contracts","can_start_today":true,"limit":3}}}
```

### get_item

Gets one row by its row id. The row id of a file is `repo/path`. The row id of a website is its domain.

The result gives `row`, `findings` (`symbol`, `line_start`, `line_end`, `code_url`, `paths` with each update path and its gate, `scope`, `status`, `can_start_today`, `card_id`, `reason`), `cards` (the full text of each Atlas card that the row or one of its findings names), `status` (the live status and evidence of the row), `status_source` and `status_generated_at`.

The card text and the reasons are the audit text, word for word. The card fields have the names of the Atlas data file: `t`, `title`, `code`, `q`, `brk`, `now`, `do`, `lim`, and `group`. 10 of the 483 findings have no reason in the audit data. For them, `reason` is `null`.

An unknown row id gives a tool error (`isError: true`) with the text `unknown row id: ... Use list_work to get the row ids.`

Example call:

```json
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_item","arguments":{"id":"ensdomains/ens-contracts/contracts/registry/ENSRegistry.sol"}}}
```

### get_status

Gets the live status. This is the same data as `/status.json`. The Worker updates it every 10 minutes.

| Parameter | Type | Meaning |
| --- | --- | --- |
| `row_id` | string | Optional. Gives one row only. |

The result gives `generated_at`, `counts` (rows for each status) and `rows` (the status and the evidence of each row: pull requests, deployed mark). When the Worker has not yet written a status, the tool gives the error `no status yet`. This is the same error as the 503 response of `/status.json`.

Example call:

```json
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_status","arguments":{"row_id":"app.ens.domains"}}}
```

### A full request (2026-07-28)

```sh
curl -s https://pq-ledger.estmcmxci.co/mcp \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2026-07-28' -H 'Mcp-Method: tools/call' -H 'Mcp-Name: get_status' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_status","arguments":{"row_id":"app.ens.domains"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}'
```

## Add the server to a client

Claude Code:

```sh
claude mcp add --transport http enspq-ledger https://pq-ledger.estmcmxci.co/mcp
```

A client that reads a JSON list of servers:

```json
{
  "mcpServers": {
    "enspq-ledger": { "type": "http", "url": "https://pq-ledger.estmcmxci.co/mcp" }
  }
}
```

## Errors

| Case | HTTP | JSON-RPC |
| --- | --- | --- |
| Body is not valid JSON | 400 | -32700 |
| Batch (a JSON array) | 400 | -32600 |
| Not a JSON-RPC request | 400 | -32600 |
| Content-Type is not `application/json` | 415 | -32600 |
| Accept does not include `application/json` | 406 | -32600 |
| Body larger than 65536 bytes | 413 | -32600 |
| Origin header is not a valid http or https origin | 403 | -32600 |
| Unknown method | 404 (2026-07-28), 200 (earlier) | -32601 |
| Bad params, unknown tool, missing `_meta` field | 400 (2026-07-28), 200 (earlier) | -32602 |
| Header missing, or not the same as the body (2026-07-28) | 400 | -32020 |
| Unsupported protocol version (2026-07-28) | 400 | -32022, with `data.supported` |
| Bad tool argument, unknown row id, unknown repo, no status yet, result too large | 200 | result with `isError: true` |
| GET, HEAD, PUT or DELETE on `/mcp` | 405, `Allow: POST, OPTIONS` | none |
| OPTIONS on `/mcp` | 204, with CORS headers | none |

## Limits

- Request body: 65536 bytes.
- Tool result: 524288 bytes (the structured data and its text copy). A larger result gives a tool error. With the current data, the largest result is about 316000 bytes (`list_work` with `limit` 100).
- Page: 100 rows.

## What the server does not do

- It does not write or change any data. It has no fee, claim or stake.
- It gives no priority, deadline, price, ranking or "start here".
- It names the owner of the code. It does not name who must change the code. It does not name a project, team or person as at fault.
- It serves no address, key, token or host name of a private server.
- It does not edit, shorten or reword the audit text or the Atlas card text.
- It makes no outside call (no GitHub, no RPC, no fetch).
- It has no resources, prompts, SSE streams, sessions, subscriptions or batches.

## Data

The server serves `ledger/data/mcp-items.json`. To make this file again after a change to its sources, run this command from `~/Desktop/enspq-site`:

```sh
python3 -I tools/make_mcp_data.py
```

Sources: `ledger/data/rows-index.json`, `data/findings.json`, `data/ledger.json`, the field `why` of `~/Desktop/ens-pq-audit/review-explainer/data/update-path-v3z4.jsonl`, and `~/Desktop/ens-pq-audit/review-explainer/data/cards-v3y.json`. The file holds links and line ranges only, no code text. The live status comes from KV.

## Tests

```sh
node ledger/worker/test/mcp.mjs
```
