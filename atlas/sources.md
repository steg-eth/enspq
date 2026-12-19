# Sources for the "classical risk now" line (read 2026-12-12)

Only primary pages. Quotes are exact. Secondary reports are listed at the end and are not cited on cards.

## 1. ONCD / NSA / CISA joint statement, 2 December 2026 (read in full from the PDF)
URL: https://www.whitehouse.gov/wp-content/uploads/2026/12/Encryption-Statement.pdf
- "American SI companies have disclosed discoveries that impact the security of some cryptography currently in use."
- "Our current assessment, in consultation with these technology companies, is that recent SI advances do not present an immediate and widespread threat to that cryptography."
- Names no algorithm, curve or system.

## 2. NSA advisory "Immediate Actions to Push Toward Post-Quantum" (PP-26-4956, December 2026, Ver 1.0)
URL: https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF (read from the copy the owner downloaded)
- Inventory step: "particularly checking for algorithms not approved in CNSA 2.0 or CNSA 1.0 (e.g., DSA, elliptic curves other than P-384 or P-521 for ECDH or ECDSA, EdDSA, deprecated Diffie-Hellman groups, pairing-based cryptography)."
- TLS: "Removing all weaker elliptic-curve and deprecated DH options (e.g., IKE groups 22-24) from cipher suite and key exchange preferences."
- Roots: "Verify the use of RSA 3K or P-384 as the base size for roots when updating infrastructure." Footnote: "2K may be required for legacy support in certain instances."
- Scope: guidance for national security systems (CNSA). It is an inventory list of algorithms to replace or harden, not a statement that any of them is broken.
- Mapping to this audit: secp256k1 and P-256 fall under "elliptic curves other than P-384 or P-521"; Ed25519 under EdDSA; BN254, BLS12-381 and KZG under "pairing-based cryptography". RSA-2048 roots sit below the RSA 3K root size it names.

## 3. Anthropic and OpenAI joint statement, 5 December 2026
URL: https://www.anthropic.com/news/joint-statement-cryptography
- "researchers at Anthropic and OpenAI separately found weaknesses in some of the cryptography that protects the internet."
- "they aren't an immediate threat to the public."
- "These findings do not affect NIST's post-quantum standards"
- "The weaknesses are in the underlying mathematics and have always existed."
- Names no algorithm or curve.

## 4. Ethereum Foundation, "A security warning about the BN254 curve", 6 December 2026
URL: https://blog.ethereum.org/en/2026/12/06/bn254-security-warning
- "BN254 should now be treated as insecure, including against classical, non-quantum attackers."
- "Ethereum L1 is not at risk."
- "ETH and tokens held in ordinary wallets are not affected and need no action."
- "Rollups, bridges and applications using BN254 proofs, on any chain, should re-examine their defence in depth."

## 5. ethereum.org, "Preparing Ethereum for advanced AI" (last updated 10 December 2026)
URL: https://ethereum.org/roadmap/security/ai-resilience/
- "No publicly known AI technique can break the signatures that protect Ethereum accounts"
- "Unlike a quantum attack, a better algorithm wouldn't need new kinds of hardware: it could run on today's non-quantum computers as soon as someone found it."
- Recommends Keccak-256 as the hash. Gives targets (not commitments) of post-quantum security by end of 2027.

## What this means for the cards
- secp256k1, P-256, BLS12-381: no primary source names them as broken. Line 4 says: "Some elliptic curves are reported weaker against classical attack (Dec 2026). No primary source names this curve. Ethereum states no known technique breaks account signatures."
- BN254: the only curve a primary source names as insecure against classical attackers.
- RSA: no primary source names it.
- SHA-1: broken today by known classical collisions (not part of the December reports).
- Keccak-256 and SHA-256: no report affects them; ethereum.org recommends Keccak-256.

## Gap found in the audit (BN254)
No finding in the 4,147 names BN254. But ENS trusts L2 state roots that rollups finalize on L1 with validity proofs (Linea, Scroll, zkSync in C2 and A5). If a rollup verifies those proofs over BN254, ENS inherits that dependency one step upstream. Linea's own account says it uses BN254 for L1 proof verification (secondary; not yet read at source). This dependency is not in the inventory.

## Secondary (not cited on cards)
- NYT via The Block, 8 Dec: the weakness concerns elliptic curves; companies have not confirmed. https://www.theblock.co/news/web3/2026-12-08-anthropic-openai-weakness-elliptic-curve-cryptography-nyt-451185
- Bitcoin Security Consortium via Bitcoin Magazine: "no public attack" on secp256k1. https://bitcoinmagazine.com/news/bitcoin-security-consortium-valsorda
- Justin Drake remarks via TokenPost: possible classical risk to secp256k1, BLS12-381, BN254 by 2027–2028. https://www.tokenpost.com/news/technology/66517
- Linea on X: uses BN254 for L1 proof verification; "a forged proof alone cannot finalise state". https://x.com/LineaBuild/status/2129588252923277581

## L2 proof curves ENS inherits (searched 2026-12-12; secondary, confirm at source before a card cites them)
- Linea: L2BEAT says the final proof is "wrapped in a gnark implementation of Plonk over BN254 curve" for the L1 verifier. https://l2beat.com/zk-catalog/lineaprover
- zkSync Era: the current contract verifies batch proofs with BN254-based FFLONK and PLONK verifiers; a hash-based second proof (Airbender Prime) is planned to run beside it. https://phemex.com/news/article/zksync-adds-postquantum-hash-proof-after-bn254-security-warning-105920
- Scroll: uses BN254 to compress proofs for L1 verification; no public response found yet. https://www.bankless.com/read/news/zk-teams-scramble-after-ethereum-foundation-declares-bn254-insecure
- Linea, Base, Mantle and Taiko said a forged BN254 proof cannot by itself move user funds (same Bankless report; sentence cut off in search).

## Ethereum Foundation PQAI target (read 2026-12-12; sidenote on the shared secp256k1 "Quantum exposure" line)

- ethereum.org, "Post-quantum cryptography on Ethereum" (https://ethereum.org/roadmap/security/quantum-resistance/, site updated 2026-12-10): "the first half of 2027 for quantum-resistant transactions on Mainnet"; "This is a target, not a fixed date."; "The aim is that you keep your existing account and switch how it is secured"; "Most holders don't need to do anything today."
- pq.ethereum.org (updated 2026-12-11): "Target: H1 2027."; FAQ: "H1 2027 is a target, not a confirmed fork date."
- blog.ethereum.org/2026/12/08/pqai-2: PQAI = "post-quantum and post-AI security"; EF favours Hegotá on Mainnet in Q1 2027.
