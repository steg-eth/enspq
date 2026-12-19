"""Validate canonical assessment states without treating unknown as safe."""
import json
from pathlib import Path


def validate(records):
    schema = json.loads(Path(__file__).with_name('classification.schema.json').read_text())
    allowed = set(schema['properties']['needs_new_crypto']['enum'])
    seen = set()
    for r in records:
        assert isinstance(r.get('id'), str) and r['id'] not in seen, 'missing/duplicate finding id'
        seen.add(r['id'])
        state = r.get('needs_new_crypto')
        assert state in allowed, 'unknown classification state'
        sets = r.get('sets')
        assert isinstance(sets, list) and len(sets) <= 2, 'invalid classification sets'
        if state == 'unassessed':
            assert not sets, 'unassessed has an action'
        elif state == 'out-of-scope':
            # Historical excluded records retain prior action evidence. Consumers
            # ignore those sets; this scoped change does not rewrite that history.
            continue
        elif state == 'no':
            assert len(sets) == 1 and sets[0]['ens_action'] == 'none-needed', 'no-change has an action'
        else:
            assert sets and all(s['ens_action'] in ('outside-only', 'dao-swappable', 'redeploy', 'operator-config', 'app-release', 'user-wallet') for s in sets), 'assessed exposure has no valid action'
    return records
