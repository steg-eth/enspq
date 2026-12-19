"""Scan text for values that must not be in any ledger file: addresses, 32-byte hex (keys), tokens, RPC URLs with a key.
Use: python3 tools/scan.py FILE...   (exit 1 when it finds one; it prints the file and the pattern name, never the value)."""
import re, sys
PATTERNS = {
    'address': re.compile(r'0x[0-9a-fA-F]{40}(?![0-9a-fA-F])'),
    '32-byte hex (key or hash)': re.compile(r'0x[0-9a-fA-F]{64}(?![0-9a-fA-F])'),
    'GitHub token': re.compile(r'\b(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})'),
    'bearer value': re.compile(r'Bearer\s+[A-Za-z0-9._~+/-]{16,}'),
    'RPC URL with a key': re.compile(r'https?://[^\s"\']*(infura\.io/v3/|alchemy\.com/v2/|quiknode\.pro/|ankr\.com/[^\s"\']*/[0-9a-f]{32}|drpc\.org/[^\s"\']*\?dkey=)[A-Za-z0-9_-]+', re.I),
}
def scan(text):
    return sorted({name for name, rx in PATTERNS.items() if rx.search(text)})
if __name__ == '__main__':
    bad = 0
    for f in sys.argv[1:]:
        hits = scan(open(f, encoding='utf-8', errors='replace').read())
        if hits: bad = 1; print(f'{f}: {", ".join(hits)}')
    print('scan: 0 hits' if not bad else 'scan: HITS FOUND'); sys.exit(bad)
