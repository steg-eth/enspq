# Ledger mechanics (steps 1 to 7)

The status of each ledger row comes from one file, `status.json`. A Cloudflare Worker writes it. The page reads it. This file tells you which file does what and how to test it.

## Files

| File | Who edits it | Purpose |
|---|---|---|
| `data/row-keys.json` | `build.py --accept-keys` only | The frozen row IDs (280). A row ID is `repo/path`, or the domain of a website. |
| `data/rows-index.json` | `build.py` | Each row: ID, update path, Gate, can-start, audit baseline, atlas finding IDs. Report finding IDs stay empty until the report exists. |
| `data/pr-links.json` | the owner, by hand | Links a pull request to a row (PRD 7). `counts_by`: opened, reviewed, approved or merged. |
| `data/chain-checks.json` | the owner approves each entry | One read-only `eth_call` per row (decisions 99, 101c). The target address is a Worker secret. |
| `data/deployed-marks.json` | the owner | Marks a merged row "deployed" when no chain call can prove it. Never a wallet-upgrade row. |
| `data/triggers.json` | the owner sets the values | One trigger per outside party (PRD 6a). EIP and IANA fire by themselves. "watch" only flags the owner. |
| `data/trigger-confirm.json` | the owner | Confirms a trigger that is not an EIP or IANA fact. |
| `status.schema.json` | — | The contract between the Worker and the page. |
| `worker/` | — | The Worker. `src/core.js` holds the logic; `src/index.js` holds the handlers. Deployed 2026-12-15. |

## Rules in the code

- The build stops when the row list changes. It prints the added and removed row IDs. Run `python3 build.py --accept-keys` only when the owner accepts the change.
- A pull request counts when it is merged, or when GitHub shows the action that `counts_by` names, by a user with `author_association` OWNER, MEMBER or COLLABORATOR (decision 123c). A pull request that is closed without a merge does not count.
- A status shows only when its evidence exists. If the Worker cannot read GitHub or the chain, it keeps the last good reading. If there is no last reading, the row shows the lower status.
- "Deployed" needs a merged pull request and one sentence of evidence, with no link (decision 123b). A chain check runs only on contract redeploy, DAO swap and config rows.
- A "watch" trigger can name a part of its page: `part: {start, end}`, two literal markers. The Worker then compares only the text between them. If a marker is gone, the Worker keeps the last reading and flags the owner (owner, 2026-12-15). A party can also have several sources: `urls: [{url, part?}]`. Each source keeps its own hash, and a change in any of them flags the owner.
- A trigger link goes only to an EIP or IANA page (PRD 9). A row fires only when every party that it waits on has fired.
- The Worker does not publish a file that fails its self-check. It keeps the last good file and flags the owner.
- Flags go to the KV key `flags`. The Worker does not serve them. Read them with `wrangler kv key get flags --binding STATUS_KV`.
- When the status file does not load, Status shows "unavailable", except the audit chips (Retired, Not yet deployed, Published only). The live-counts line does not show (decision 123e). It does not show when the file loads either (decision 127).

## Test

```sh
sh tests/run_all.sh
```

The script rebuilds the ledger and the joined page, then runs all the tests and the address scan. The page test needs the local server on 127.0.0.1:8765. The tests do not call GitHub, the chain or Cloudflare.

`../site/status-sample.json` is test data. Do not publish it.

## Gates (the owner does these steps, or approves each one)

1. Done (2026-12-15): the KV namespace is made. Its id is in `worker/wrangler.toml`.
2. Done (2026-12-15): the secrets `GITHUB_TOKEN` (fine-grained, read-only) and `RPC_URL` are set. Still to do: set one secret for each approved chain check (`wrangler secret put NAME`).
3. Done (2026-12-15): the Worker is deployed at `pq-ledger.estmcmxci.co`. To deploy a change: `cd worker && wrangler deploy`.
4. Approve each chain call: set `approved_on` in `data/chain-checks.json`, and redeploy.
