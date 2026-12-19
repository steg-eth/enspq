"""Owner text pass 2026-12-15: card C2-T3 limit line, rewritten from the deployer lookup (decision 75) and the two-sets ruling (decision 76a).
Reads data/cards-v3x.json; writes data/cards-v3y.json. Only C2-T3 'lim' changes."""
import json
d = json.load(open('data/cards-v3x.json'))
old = 'The findings do not say whether any deployer account still holds a role. A check of the contracts on the blockchain would answer it.'
new = ("A check of the five live proof checkers found a single-wallet owner for each. "
       "On OP, Base and Arbitrum One, the owner is the wallet that also sent ENS's mainnet deployments. "
       "On Scroll, Unruggable controls the owner wallet. "
       "We could not identify the Linea owner. "
       "The findings do not say who holds the private key that the deploy script uses.")
assert d['cards']['C2-T3']['lim'] == old
d['cards']['C2-T3']['lim'] = new
json.dump(d, open('data/cards-v3y.json', 'w'), ensure_ascii=False)
print('words:', len(new.split()))
