#!/bin/sh
# All ledger mechanics checks. Needs the server on 127.0.0.1:8765 for the page test (not started here).
set -e
cd "$(dirname "$0")/.."
python3 build.py > /dev/null
python3 ../site/build.py > /dev/null
python3 tests/test_keys.py
python3 tests/test_links.py
python3 tests/test_status.py
python3 tests/test_data.py
python3 tools/check_data.py
python3 tools/make_sample.py > /dev/null && python3 tools/check_status.py ../site/status-sample.json
node worker/test/run.mjs
node worker/test/mcp.mjs
node tests/page_status.js
python3 tools/scan.py index.html rows.json template.html build.py status.schema.json data/*.json tools/*.py tests/* worker/src/*.js worker/test/*.mjs worker/wrangler.toml worker/MCP.md ../tools/make_mcp_data.py ../site/status-sample.json ../site/index.html
