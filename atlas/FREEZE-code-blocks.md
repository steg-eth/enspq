# Atlas freeze with code blocks, 2026-12-15

This record adds to the freeze of decision 139 (`FREEZE.md`, `FREEZE.sha256`, page SHA-256 starts `be22abf3`). Those two files are not changed. This record is for decision 142 (the atlas quotes each finding's code block).

- Page: `card-v3.html`, SHA-256 starts `48f931ffb3b0`. The files before the change are kept: `card-v3.before-code-blocks.html` and `build_v3.before-code-blocks.py`.
- What changed in the page: four insertions and nothing else (the inserted script also keeps the plain Left and Right arrow keys inside a focused code block, so the code scrolls sideways and the card stays). Owner's change, 2026-12-15 evening: each file row that has code gets the ledger's chevron and its block row is closed until the chevron opens it; the caption of a block shows the function name and "Open these lines" only (checked: the new page without them is identical to the old page). A style block; the block data and the code that shows it; one block row under each file row. Counts, cards and text are unchanged.
- Blocks: 471 blocks in 269 file rows. 14 blocks are masked in the source file; the page shows the `code` field as stored (CRLF line ends become LF). 12 findings have no block (10 website findings, 1 file name withheld in the audit data, 1 symbol not found).
- Source file (read only, not in this folder): `enspq-site/ledger/data/code-blocks.jsonl`, SHA-256 `dd5b244a30e2`, 483 lines, final (owner, 2026-12-15). Each block was checked twice (Codex on the VM, 2026-12-16 in the file's `check` field).
- Render step: `render_blocks.py` (with `hl.py`) turns the source file into `data/code-blocks-rendered.json` with Pygments 2.21.0 (wheel SHA-256 `2363c69b61c4`). Run it with a Python that has Pygments. The atlas build itself needs no Pygments: `python3 build_v3.py` reads the rendered file (stage 4, `code_blocks.py`).
- Check of the render: all 471 blocks compared with the `code` field: 0 differences. 6 stray characters in 4 blocks are not colored by the lexer.
- Files and SHA-256 values: `FREEZE-code-blocks.sha256` (check with `shasum -a 256 -c FREEZE-code-blocks.sha256`).
- The data chain, the inputs read from outside this folder and the counts of `FREEZE.md` are unchanged.

## Scoped re-freeze, 2026-12-18

Owner approved canonical unassessed for two DNS-unresolvable websites, presentation-only HCA line 239 under B5-T2, reviewed website wording and the concise Atlas introduction. Assignments, exposure data and code quotations are unchanged. Current counts: 3,837 in scope = 483 need + 3,352 no change + 2 unassessed; 178 local / 305 inherited; 234 can start; 117 cards. Current page SHA-256: `53841b09b6faf4f34ad9e991c69e108f4bf86bc263f57b733b869d4457c3d254`. Both manifests were refreshed before rebuilding the report. See classification.schema.json and data/presentation-2026-12-18.json. Earlier prose above is historical.
