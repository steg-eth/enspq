# enspq: ENS post-quantum audit

This repository holds the record of the post-quantum audit of the ENS protocol: the report, the data files, the Atlas, the Ledger, and the Worker that serves the Ledger status. It records what the audit found. It sets no priority and no deadline, and it makes no recommendation.

As of 2026-12-19: 31 ENS repositories at 42 commits and 12 ENS-run websites. 4,150 findings: 313 out of scope, 3,837 in scope. Of the 3,837 in scope, 483 rely on cryptography that a cryptographically relevant quantum computer could break, 3,352 need no change and 2 are unassessed.

## Contents

| Folder | What it holds |
| --- | --- |
| `report/` | The report, as Markdown (`report-v3.md`) and as a PDF (`ens-pq-audit-report.pdf`). The PDF holds the Report only, not the Atlas or the Ledger. |
| `pdf/` | The script and style sheet that build the PDF, and the ENS wordmark it uses. |
| `data/` | The findings (483 rows) and the Ledger (280 rows) as CSV and JSON, `llms.txt` for agents, and `manifest.json` with a SHA-256 for each file. |
| `atlas/` | The Atlas as frozen: the page (`card-v3.html`), its builder scripts and data, and the freeze record with a SHA-256 for each file. |
| `ledger/` | The Ledger page and its source, the checks, and the Worker (`ledger/worker`) that serves the live status. The Worker also serves an MCP server; see `ledger/worker/MCP.md`. |
| `site/` | The source of the one-page site that joins the Report, the Atlas and the Ledger. |
| `share/` | The share card that link previews show: the source (`card.html`) and the image (`card.png`, 1200 by 630). |
| `tools/` | The script that builds the data files. |

## Live status

`https://pq-ledger.estmcmxci.co/status.json` shows the status of each Ledger row. It updates every 10 minutes.

## Check the files

- Data files: compare `shasum -a 256 data/<file>` with the value in `data/manifest.json`.
- Atlas: `cd atlas && shasum -a 256 -c FREEZE-code-blocks.sha256`.
- Worker: `node ledger/worker/test/run.mjs` and `node ledger/worker/test/mcp.mjs` (Node.js 20 or later and Python 3). The Worker and its tests run from this repository alone.

## What does not run from this repository

The builder scripts (`site/build.py`, `ledger/build.py`, `tools/make_data_files.py`, `pdf/build_pdf.cjs` and the scripts in `atlas/`) read the audit workspace by fixed paths. They are here as the record of how the pages and the data files were made.

## Licences

`LICENSE` (MIT) covers the code. `LICENSE-DATA.md` (CC BY 4.0) covers the report and the data. `NOTICE.md` covers the code excerpts, the font and the ENS wordmark.
