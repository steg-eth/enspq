# Atlas freeze, 2026-12-15

Data for the page `card-v3.html` is frozen at `data/update-path-v3z4.jsonl`, `data/exposure-v3z.json`, `data/cards-v3y.json` and the `*-v3y` assigned and claims files. This freeze replaces the freeze of 2026-12-14 (tag `atlas-freeze-2026-12-14`, commit 164fbe3); that tag stays.

- Findings in production code: 3,837. Need new cryptography: 483 (192 local, 291 inherited). ENS can start today: 234. Cards on the page: 115. All counts are read from the built page.
- Data chain: v3y, then `apply_deployer.py` gives v3z and exposure-v3z, then `apply_verifier.py` gives v3z2, then `apply_unused.py` gives v3z3, then `apply_unused6.py` gives v3z4. `apply_c2t3.py` gives `cards-v3y.json` from `cards-v3x.json`. No earlier file was changed.
- Build: `python3 build_v3.py`. A rebuild in a clean folder that holds only the committed files gives the same page (SHA-256 starts `35121b917137`).
- Table check (`update-path-check/tablecheck/check_table.py`): 1,851 rows, 0 problems. The script counts 117 cards in its own list; the page has 115.
- Files and SHA-256 values: `FREEZE.sha256` (check with `shasum -a 256 -c FREEZE.sha256`).
- Inputs read from outside this folder (SHA-256, first 12 characters):
  - `ens-pq-audit/scope/h1/deployed-scope.jsonl` 138d0c05fc0b
  - `enspq-site/council-export/findings-for-council.jsonl` d99fdf4cfe7a
  - `update-path-check/ownerfn/proposed.json` 7f13a52a5827 (read by `apply_ownerfn.py`)
  - `update-path-check/ownerfn/deployer13-result.jsonl` 585565c1de3d (read by `apply_deployer.py`)
  - `update-path-check/inuse/result.jsonl` 1617a37d025c
  - `update-path-check/inuse/verify-unused/result.jsonl` efe39338ab3d
  - `update-path-check/inuse/relabel46/result.jsonl` c32aef1bf62f
  - `update-path-check/inuse/unused6/result.jsonl` 12bd160fea2d
- Decisions 55-121: `enspq-site/PRD-report-decisions.md`.
- Cover text is final (decisions 82 and 86). The long Verification text moved to the report (decisions 79 and 107).

## Scoped re-freeze, 2026-12-18

Owner approved canonical unassessed for two DNS-unresolvable websites, presentation-only HCA line 239 under B5-T2, reviewed website wording and the concise Atlas introduction. Assignments, exposure data and code quotations are unchanged. Current counts: 3,837 in scope = 483 need + 3,352 no change + 2 unassessed; 178 local / 305 inherited; 234 can start; 117 cards. Current page SHA-256: `53841b09b6faf4f34ad9e991c69e108f4bf86bc263f57b733b869d4457c3d254`. Both manifests were refreshed before rebuilding the report. See classification.schema.json and data/presentation-2026-12-18.json. Earlier prose above is historical.
