#!/usr/bin/env python3
"""Six-line cards, plain words (draft 2, Opus, 2026-12-12; titles workshopped with the owner).
Lines: 1 what the code does / 2 why a quantum computer is a problem / 3 what breaks if one exists /
4 the risk today without one (primary sources only, see sources.md) / 5 what someone could do in ENS / 6 what limits it.
No severity, recommendation, deadline, cost or address. Writes data/cards.json."""
import json

GROUP = {
 'A1': 'The ENS registry', 'A2': '.eth names', 'A3': 'The Name Wrapper', 'A4': 'Resolvers', 'A5': 'Primary names in ENS',
 'A6': 'DNS in ENS', 'A7': 'ENS libraries and tooling', 'B1': 'ENSv2 registries and registrars', 'B2': 'ENSv2 resolvers',
 'B3': 'ENSv2 primary names', 'B4': 'ENSv2 DNS in ENS', 'B5': 'ENSv2 accounts', 'B6': 'ENSv2 migration and deployment',
 'B7': 'ENSv2 code copied in from other projects', 'B8': 'ENSv2 other shared code', 'C1': 'Signed gateways', 'C2': 'Proof gateways',
 'D1': 'DAO governance', 'E1': 'ENS apps', 'E2': 'ENS app libraries', 'F1': 'Name image and data services', 'F2': 'Small web services',
 'F3': 'Release and automation workflows', 'F4': 'Public websites', 'F5': 'Old org-level contracts'}

# ---- shared lines ----
K1_Q = "Ordinary Ethereum wallets sign with secp256k1, a type of elliptic-curve signature. A large enough quantum computer could work out a wallet's private key from its public key."
K1_BREAK = "Someone could work out the private key of any account whose public key is visible, and act as that account."
K1_NOW = "No one has reported breaking secp256k1 with ordinary computers, and ethereum.org says no known technique, AI included, breaks account signatures. The NSA lists curves like this one among those U.S. national security systems should replace."
WALLET_LIM = "A wallet's public key only appears on the blockchain after its first transaction, so an unused wallet gives a quantum computer nothing to work on. If the controller is a contract, such as a multisig or the DAO timelock, the risk moves to the keys of the people who sign for it and to any delay it enforces. The findings do not say which controllers are wallets and which are contracts."
DEPLOY_DO = "Only what a deployer account still controls. A deployer that handed over ownership controls nothing."
DEPLOY_LIM = "The findings do not say whether any deployer account still holds a role. A check of the contracts on the blockchain would answer it."
SEC_Q = "It is not, directly. This is a shared secret, like a password, not a key pair or a signature."
SEC_BREAK = "Nothing changes for the secret itself."
SEC_NOW = "Anyone who sees the secret can use it today. A secret sent over a connection without quantum-safe setup could be recorded now and decrypted later."
SEC_LIM = "This is a security-hygiene item, not a quantum one."
HASH_Q = "Barely. A quantum computer's best attack on a hash (Grover's search) halves its strength: Keccak-256 and SHA-256 go from 256 bits to about 128, which is still far out of reach."
HASH_BREAK = "Nothing practical."
HASH_NOW = "No report affects Keccak-256 or SHA-256, and ethereum.org recommends Keccak-256 for the future."
FMT_Q = "The record has room for one secp256k1 public key only, so a quantum-safe key cannot be published in it."
FMT_BREAK = "Keys published in this record could be broken: someone could work out the private key behind each one."
FMT_DO = "Work out the private key behind a published key and act as its holder wherever that key is used outside ENS."
FMT_LIM = "The record only publishes a key. ENS itself checks nothing with it."
RSA_Q = "RSA is safe only because no one can split a very large number into its two prime factors. A large enough quantum computer could do that quickly."
P256_Q = "P-256 is an elliptic-curve signature. A large enough quantum computer could work out the private key from the public key."
KZG_Q = "KZG uses pairing math on the BLS12-381 curve. Pairing math rests on the same kind of problem a quantum computer can solve."
KZG_NOW = "No source reports BLS12-381 broken. The NSA lists pairing-based cryptography among what U.S. national security systems should replace, and the Ethereum Foundation now calls a different pairing curve, BN254, insecure even against ordinary computers."
HPROOF_Q = "Barely. These proofs rest only on hash functions, and a quantum computer only halves a hash's strength."
NOTQ = "It is not. This code uses no cryptography that a quantum computer weakens."

def acct(code, do, sub, lim=WALLET_LIM):
    return dict(t=sub, code=code, q=K1_Q, brk=K1_BREAK, now=K1_NOW, do=do, lim=lim)
def deploy(code, sub="The accounts that deployed the contracts"):
    return dict(t=sub, code=code, q=K1_Q, brk="Someone could work out a deployer account's private key and act as that account.", now=K1_NOW, do=DEPLOY_DO, lim=DEPLOY_LIM)
def secret(code, do, sub):
    return dict(t=sub, code=code, q=SEC_Q, brk=SEC_BREAK, now=SEC_NOW, do=do, lim=SEC_LIM)
def fmt(code, sub="A key format that only fits today's keys"):
    return dict(t=sub, code=code, q=FMT_Q, brk=FMT_BREAK, now=K1_NOW, do=FMT_DO, lim=FMT_LIM)

C = {
# ---- The ENS registry ----
'A1-T2': acct("The registry records an owner for every ENS name. The owner, or an operator the owner approves, can transfer the name, create names under it and choose its resolver. The root of all names and the contracts allowed to create top-level names follow the same rule.",
              "Take over any name whose owner is a wallet with a visible public key: transfer it, create names under it, or point it to a resolver that returns false records.",
              "The owner of each name controls it"),
'A1-T3': deploy("Deploy scripts created the registry and the root contract and handed over control of the root."),
# ---- .eth names ----
'A2-T2': acct("Each .eth name is a token. Its owner, or an approved operator, can transfer it. Only approved contracts can register and renew names, and the registrar's owner decides which contracts are approved. That owner is a security controller: its owner manages the approved contracts, and its emergency controllers can disable one.",
              "Transfer any .eth name owned by an exposed wallet. If the registrar's owner were exposed, approve a contract that registers or renews names at will.",
              "Owners and approved contracts control names"),
'A2-T3': deploy("Deploy scripts installed the .eth registrar, its controllers and bulk renewal, and handed ownership to the security controller."),
# ---- The Name Wrapper ----
'A3-T2': acct("The Name Wrapper turns names into tokens with permission locks. The token owner or an approved operator acts on each wrapped name. Approved contracts register and wrap new .eth names, and the wrapper's owner turns those contracts on and off.",
              "Act on any wrapped name owned by an exposed wallet, within the locks already set on it. If the wrapper's owner were exposed, approve a contract that registers and wraps names.",
              "Owners and approved contracts control wrapped names"),
'A3-T3': deploy("Deploy scripts installed the Name Wrapper and its image service."),
# ---- Resolvers ----
'A4-T2': acct("Resolvers store a name's records, such as its wallet address. The name owner, an approved operator or a delegate can write them. One kind of resolver gives a single owner write access to every name it serves.",
              "Change the records of names whose owner or delegate is an exposed wallet, for example to send payments to a different address.",
              "Name owners and their delegates write records"),
'A4-T3': deploy("Deploy scripts installed the public resolver, the owned resolver and the extended DNS resolver."),
'A4-T9': fmt("The public-key record (defined in EIP-619) stores a secp256k1 public key as two 32-byte numbers."),
# ---- Primary names in ENS ----
'A5-T1': acct("Someone can set the primary name of another address by sending a message that address signed. The contract checks the signature as a secp256k1 signature, or with the account's own check if it is a smart account.",
              "Set the primary name of any exposed wallet to a name of their choice, so apps show that wallet under a false name.",
              "Signed requests use today's wallet signatures",
              "Only wallets whose public key is visible can be affected. Smart accounts depend on the signature check they run."),
'A5-T2': acct("Each address can set its own primary name. Approved contracts and the registrar's owner can set names for others, and the owner can change the default resolver.",
              "Change the primary name of exposed wallets. If a registrar owner were exposed, overwrite primary names for many addresses or change the default resolver.",
              "Each address controls its own name"),
'A5-T3': deploy("Deploy scripts installed the primary-name registrars on Ethereum and on each L2 chain (Arbitrum, Base, Linea and others)."),
'A5-T4': dict(t="L2 names read from blob data that relies on pairing math",
              code="For OP-based L2 chains, primary names are read from the data the chain publishes in blobs (a cheap data format added to Ethereum in 2024). The code checks that data with KZG commitments.",
              q=KZG_Q, brk="Someone could make false blob data pass the KZG check.", now=KZG_NOW,
              do="Make ENS accept a false primary name read from an OP-based L2 chain.",
              lim="The same KZG check protects Ethereum's own blob data, so this exposure is shared with Ethereum itself."),
'A5-T5': dict(t="L2 names proven with hashes", code="Primary names on L2 chains are proven with storage proofs: Merkle-Patricia tries hashed with Keccak-256 for most chains, and Poseidon2 hashes for Linea.",
              q=HPROOF_Q, brk=HASH_BREAK, now=HASH_NOW, do="Nothing practical.", lim="These proofs are only as good as the L2 state root they start from; see \"OPBatchInboxVerifier and OPFaultVerifier\" and \"Linea, Scroll and zkSync L1 verifier contracts\"."),
'A5-T6': dict(t="L2 names trust fixed sources on L1",
              code="The L2 checks start from fixed sources on Ethereum: Ethereum block hashes, the OP chain's dispute-game records, the key of the OP chain's batch poster, and the fixed parameters of the KZG setup.",
              q="Block hashes are hashes and are not a problem. The batch poster signs with secp256k1, which a quantum computer could break. The KZG setup uses pairing math.",
              brk="Someone could work out the batch poster's private key, or make false blob data pass the KZG check.",
              now=K1_NOW + " " + "For KZG: " + KZG_NOW,
              do="Feed false L2 data to ENS through the batch poster's role, and so false primary names.",
              lim="This depends on the OP chain's own design, which ENS does not control. The findings do not say how the chain limits a rogue batch poster."),
'A5-T0': dict(t="The L2 checker can be replaced by its owner",
              code="The resolver for L2 primary names trusts answers only through a checking contract (a verifier) and gateway addresses that its owner can replace.",
              q=K1_Q, brk="Someone could work out the owner's private key, if the owner is an exposed wallet.", now=K1_NOW,
              do="Replace the checker with one that accepts any answer, so ENS shows false primary names for L2 addresses.", lim=WALLET_LIM),
'A5-T7': secret("Prover and test scripts read blockchain data through RPC services with access keys in the web address.", "Use the RPC service under that account.", "RPC access keys in scripts"),
# ---- DNS in ENS ----
'A6-T6': dict(t="The root keys are RSA",
              code="ENS lets owners of ordinary web names, like example.com, claim the same name in ENS. To prove ownership, ENS checks DNSSEC, the system of digital signatures that secures DNS. Every check starts from two keys of the DNS root (the top of the whole DNS system), written into the ENS contract when it was deployed. Both use RSA-2048 with SHA-256.",
              q=RSA_Q, brk="Someone could work out the private keys behind the two root keys and sign fake DNS data that ENS accepts as genuine.",
              now="No one has reported breaking RSA with ordinary computers. The NSA tells U.S. national security systems to use RSA keys of 3,072 bits or more for root keys, and these are 2,048 bits.",
              do="Claim any web name in ENS, or make ENS return false records for names that rely on DNS.",
              lim="Nothing. The root keys are public by design, so an attacker has everything a quantum computer needs."),
'A6-T1': dict(t="Signature checks use RSA and P-256",
              code="The ENS DNSSEC contract checks each DNS signature with the type the key names: RSA (types 5, 7 and 8) or P-256 (type 13). ENS accepts a web name only after this check passes.",
              q=RSA_Q + " " + P256_Q, brk="Someone could forge a valid signature for any DNS zone's key.",
              now="No source says RSA or P-256 is broken. The NSA lists P-256 among curves U.S. national security systems should replace. Types 5 and 7 hash with SHA-1, which ordinary computers can already make collisions for.",
              do="Pass false DNS records through the check, and with them claim or redirect web names in ENS.",
              lim="Zone keys are public, so nothing hides them. The SHA-1 risk only reaches zones that still sign with type 5 or 7."),
'A6-T2': acct("The owner of the DNSSEC contract can replace the code that checks each signature type. The owner of the ENS root can replace the contract the DNS registrar trusts and its list of allowed suffixes. Who may claim a web name comes from a DNS text record that DNSSEC proves.",
              "Install signature-checking code that accepts anything, which would undo every DNSSEC check at once.",
              "Whoever controls the checking contract can change the rules"),
'A6-T3': deploy("Deploy scripts installed the DNSSEC contract, its signature and hash modules, the DNS registrar, the suffix list and the offchain DNS resolver, and set the allowed top-level names."),
'A6-T9': fmt("A saved copy of a deployed resolver includes the public-key record format."),
'A6-T7': secret("An old configuration file holds an access key for Infura (a blockchain data service) in the web address.", "Use the Infura service under that account.", "An RPC access key in an old config file"),
'A6-T0': dict(t="A key ID number that proves nothing", code="The proof tool uses a 16-bit key ID number (the key tag) to find the right DNS key among several.",
              q=NOTQ, brk="Nothing.", now="None.", do="Nothing. The number only helps find a key; the signature check does the security work.", lim="The number only helps find a key. It protects nothing on its own."),
# ---- ENS libraries and tooling ----
'A7-T1': dict(t="One signature checker for wallets and smart accounts",
              code="A shared contract checks signed messages: secp256k1 for ordinary wallets, and the account's own check for smart accounts, including accounts not yet created (ERC-6492). Two deploy scripts also send transactions that were signed in advance.",
              q=K1_Q, brk=K1_BREAK, now=K1_NOW, do="Make the checker accept a forged message from any exposed wallet, wherever ENS or apps rely on it (for example, setting primary names by signature).",
              lim="Smart accounts depend on the check they run themselves. Transactions signed in advance are already on the blockchain."),
'A7-T2': acct("Shared helper contracts have a single owner who can transfer or give up control. Approved contracts can move names during migration.",
              "Take control of the helper contracts whose owner is an exposed wallet.", "A single owner controls shared helper contracts"),
'A7-T3': deploy("Shared deploy scripts, test-data scripts and the script that creates the L2 multisig send transactions from deployer accounts."),
'A7-T6': dict(t="The L2 multisig's signer list and threshold are fixed in a script",
              code="The script that creates the L2 multisig (a Safe) sets its signers and how many must agree: 1 of 4 in the test setup and 2 of 3 in the main setup.",
              q="Each signer signs with secp256k1. " + K1_Q.split('. ')[1] + ".", brk="Someone could work out signers' private keys. In the main setup, 2 of 3 would be enough to act.",
              now=K1_NOW, do="Approve any action the multisig can take.",
              lim="Signers' public keys only appear on the blockchain after they sign. The findings do not say what the multisig controls."),
'A7-T7': secret("Shared configuration files hold an Infura access key in the web address.", "Use the Infura service under that account.", "RPC access keys in config files"),
'A7-T0': dict(t="A package published without signing", code="An npm package is published with no signature or provenance (a record of who built it) set in the repository.",
              q=NOTQ, brk="Nothing changes.", now="Someone who takes over the publishing account could publish a changed package, and users could not tell from a signature.",
              do="Publish a changed version of the package.", lim="This is a supply-chain hygiene item, not a quantum one."),
'A7-T9': fmt("An archived copy of the mainnet public resolver includes the public-key record format."),
# ---- ENSv2 ----
'B1-T2': acct("ENSv2 registries give control through roles and owners. Role holders can update names, freeze them or nominate who names an account. Owners can replace the price contract and reserve names.",
              "Use any role or ownership held by an exposed wallet: change or freeze names, reserve names, or change prices.", "Roles and owners control names and settings"),
'B2-T2': acct("ENSv2 resolvers let holders of specific roles change records. An admin address can replace the code behind the Universal Resolver, the contract apps use to look up names.",
              "Change records where an exposed wallet holds a role. If the admin were exposed, replace the Universal Resolver so that apps get false answers for every name.",
              "Role holders write records, and an admin can replace the Universal Resolver"),
'B2-T9': fmt("ENSv2 resolvers keep the public-key record format."),
'B3-T1': acct("The ENSv2 L2 primary-name registrar accepts name changes that others relay, if the address signed them. It checks secp256k1 signatures, or the account's own check for smart accounts.",
              "Set the primary name of any exposed wallet on L2 chains.", "Signed requests use today's wallet signatures",
              "Only wallets whose public key is visible can be affected. Smart accounts depend on their own check."),
'B3-T2': acct("Each address, or a namer it approves, sets its own primary name. Smart accounts (HCA) are matched to the owner their factory recorded.",
              "Change primary names of exposed wallets or of accounts whose approved namer is exposed.", "Each address, or a namer it approves, sets its own name"),
'B3-T3': deploy("A deploy step for primary names sends from a deployer account.", "The account that deployed the contract"),
'B4-T1': dict(t="It relies on the ENSv1 DNSSEC checks",
              code="The ENSv2 DNS resolver trusts DNS records only after the ENSv1 DNSSEC contract checks them, so it inherits the same RSA and P-256 checks.",
              q=RSA_Q + " " + P256_Q, brk="The same as for DNS in ENS: someone could forge DNS signatures.",
              now="Same as the DNS in ENS cards: no reported break of RSA or P-256; the NSA lists P-256 for replacement and sets 3,072 bits for RSA roots.",
              do="Make ENSv2 return false records for web names imported into ENS.", lim="It shares the ENSv1 root keys; see \"DNSSECImpl root keys\" under DNS in ENS."),
'B4-T0': dict(t="The ENSv1 DNSSEC contract is wired in at deployment",
              code="The ENSv2 DNS resolver points to the ENSv1 DNSSEC contract, fixed when it was deployed.",
              q="The link itself is not. What it points to uses RSA and P-256; see \"DNSSEC algorithm contracts\" under DNS in ENS.", brk="Nothing new beyond the ENSv1 checks.",
              now="Same as the ENSv1 checks.", do="Nothing new beyond the ENSv1 checks.", lim="The same limits apply as for the ENSv1 DNSSEC checks."),
'B4-T2': acct("The temporary DNS registrar has an owner who can set its default resolver.", "Point newly imported web names to a resolver that returns false records.", "An owner sets the default resolver"),
'B4-T9': fmt("The DNS text-record resolver reads a secp256k1 public key from DNS text into the public-key record format."),
'B5-T1': acct("ENSv2 smart accounts (HCA) check signatures from their owner and from temporary session keys with secp256k1. The registration scripts sign token approvals.",
              "Act as any HCA account whose owner or session key is exposed: move its names and funds, or approve spending.",
              "Owner and session-key signatures use today's signatures",
              "Session keys are temporary, which narrows their window. The owner key is fixed when the account is created; see \"StandaloneHCAFactory\"."),
'B5-T2': acct("Each smart account is controlled by itself, its modules and its owner. Signed approvals tie each change to one account and one chain.",
              "Enable modules or change the account where an exposed key holds control.", "The account, its modules and its owner control it"),
'B5-T6': dict(t="Each account's owner is fixed when it is created",
              code="Each standalone HCA account records one owner address when it is created and checks signatures against it. The default checking module cannot be changed.",
              q=K1_Q, brk="Someone could work out the owner's private key and sign as the owner.", now=K1_NOW,
              do="Take full control of the account, its names and its funds.",
              lim="An owner's public key only appears after the owner signs. The findings do not say whether the owner can be replaced in other ways."),
'B5-T0': dict(t="The validator module picks the signature type, which is secp256k1 today",
              code="Nexus smart accounts accept actions through a validator module, which decides the signature type. In the setup ENS uses, that type is secp256k1.",
              q=K1_Q, brk=K1_BREAK, now=K1_NOW, do="Act as the account through its validator.",
              lim="The module design allows a different signature type later; the code does not set one."),
'B5-T3': deploy("The live registration script sends from local relayer and owner keys.", "Relayer and owner keys in the registration script"),
'B5-T7': secret("The registration script uses API keys for the Circle and Rhinestone services.", "Use those services under the configured accounts.", "Service API keys in the registration script"),
'B6-T3': deploy("About 200 scripts and steps for the v1-to-v2 migration and the ENSv2 setup run from deployer and admin accounts. Some test paths use public test keys.",
                "About 200 deploy and migration steps run from deployer and admin keys"),
'B6-T1': deploy("Migration helpers sign owner and handover transactions with secp256k1. A local test stand-in for the P-256 check verifies nothing.",
                "Migration helpers sign handoff transactions"),
'B6-T6': dict(t="The release-signing key for coverage uploads isn't pinned",
              code="The coverage upload script downloads a release-signing key (OpenPGP) from a fixed web address but does not check its fingerprint, type or size.",
              q="The key type is not set, so it may be RSA or elliptic-curve, both of which a quantum computer could break.",
              brk="Someone could forge a signature for that key.", now="Anyone who can change what that web address serves could swap the key today.",
              do="Make the script trust a changed coverage tool.", lim="This only affects the coverage report, not the contracts."),
'B6-T7': secret("Migration and tooling scripts use API keys and tokens for The Graph, Etherscan and Codecov.", "Use those services under the configured accounts.", "API keys and tokens in scripts"),
'B6-T5': dict(t="A test compares blockchain state fingerprints", code="A migration test compares two state fingerprints (state roots) to decide whether to reset a test chain.",
              q=NOTQ, brk="Nothing.", now="None.", do="Nothing.", lim="This comparison runs only in a test, not in deployed code."),
'B7-T1': acct("Copies of Solady and OpenZeppelin inside ENSv2 supply secp256k1 signature recovery and typed-data signing (EIP-712).",
              "Wherever ENSv2 uses this code, forge a signature from any exposed wallet.", "Copied signature code uses today's signatures",
              "This is library code; the risk depends on where ENSv2 calls it (see \"HCAOwnerAndSessionValidator and HCASignatureLib\" and \"L2ReverseRegistrar._validateSignature\")."),
'B7-T2': acct("Copied helpers use the caller's address: one to work out new contract addresses, and one has a single owner.",
              "Act as the owner of the copied gateway-provider contract, if that owner is an exposed wallet.", "Copied helpers use the caller's address"),
'B7-T3': deploy("The copied packages include their own deploy scripts.", "The copied packages carry their own deploy scripts"),
'B7-T9': fmt("The copied public-key resolver keeps the public-key record format."),
'B8-T1': dict(t="A copy of the DNSSEC signature checks",
              code="ENSv2 keeps a copy of the DNSSEC check code. It accepts RSA with SHA-1 (types 5 and 7), RSA with SHA-256 (type 8) and P-256 (type 13).",
              q=RSA_Q + " " + P256_Q, brk="Someone could forge DNS signatures.",
              now="No reported break of RSA or P-256; the NSA lists P-256 for replacement. SHA-1 collisions are already practical on ordinary computers.",
              do="Same as \"DNSSEC algorithm contracts\" under DNS in ENS.", lim="The same limits apply as for the ENSv1 DNSSEC signature checks."),
'B8-T6': dict(t="A copy of the DNSSEC root keys",
              code="ENSv2's copy of the DNSSEC contract stores the DNS root keys as raw bytes, set when it is deployed.",
              q=RSA_Q, brk="Same as \"DNSSECImpl root keys\" under DNS in ENS.", now="No reported break of RSA; the NSA sets 3,072 bits for root keys.",
              do="Same as \"DNSSECImpl root keys\" under DNS in ENS.", lim="The same limits apply as for the ENSv1 DNSSEC root keys."),
'B8-T2': acct("Shared ENSv2 access-control code gives authority through roles and owners. Local transaction-relay setups (Alto) use their own funding and sending keys.",
              "Use any role held by an exposed wallet.", "Roles and owners control shared contracts"),
'B8-T3': deploy("ENSv2 configuration files set the deployer accounts that send deployments and setup transactions.", "Deployer accounts set in config files"),
# ---- Signed gateways ----
'C1-T1': dict(t="Each answer is signed with today's wallet signatures",
              code="Some ENS names keep their records outside the blockchain. A gateway server answers lookups and signs each answer with a secp256k1 key, and the resolver contract checks that signature (or a smart-account check).",
              q=K1_Q, brk="Someone could work out a gateway's signing key and sign false answers.", now=K1_NOW,
              do="Make ENS return false records, such as a different wallet address, for every name served by that gateway.",
              lim="A gateway's public key is visible once it has signed any answer, so the key is exposed by design."),
'C1-T6': dict(t="Each resolver accepts only signers fixed when it was deployed",
              code="Each signed-gateway resolver accepts answers only from signer addresses set at deployment: a list, or one named address.",
              q=K1_Q, brk="Someone could work out a listed signer's key; a forged answer from that signer would be accepted.", now=K1_NOW,
              do="Make ENS return false records for every name using that resolver.",
              lim="The findings do not say whether the list can be changed after deployment."),
'C1-T2': acct("Gateway resolver contracts give control to the name owner, the Name Wrapper token owner or a contract owner. Deploy scripts send from an operator key.",
              "Change the gateway settings of names or contracts controlled by exposed wallets.", "Name owners and contract owners control the resolvers"),
'C1-T3': deploy("Gateway deploy scripts (Forge and Hardhat) sign deployment transactions."),
'C1-T7': secret("Gateway scripts and automated workflows use block-explorer API keys, an RPC key and the GitHub workflow token.", "Use those services under the configured accounts.", "API keys and tokens in scripts and automated workflows"),
# ---- Proof gateways ----
'C2-T5': dict(t="L2 proofs rest on hashes",
              code="Proof gateways prove each answer from L2 chain data with Merkle proofs: Merkle-Patricia tries hashed with Keccak-256 (OP, Arbitrum, Scroll), and sparse Merkle trees hashed with MiMC or Poseidon2 (Linea) or BLAKE2s (zkSync).",
              q=HPROOF_Q, brk=HASH_BREAK, now=HASH_NOW, do="Nothing practical.",
              lim="A proof is only as good as the L2 state root it starts from; see \"OPVerifier and LineaVerifier\" and \"Linea, Scroll and zkSync L1 verifier contracts\"."),
'C2-T6': dict(t="Each checker trusts one L2 chain's rollup contract on L1, fixed at deployment",
              code="Each proof checker reads the L2 state root from one rollup contract on Ethereum (OP, Arbitrum, Linea or Scroll), fixed when the checker was deployed.",
              q="The link itself is not. What the rollup contract accepts depends on that chain's own proofs and keys.",
              brk="Whatever breaks in the rollup's own proof system passes through to ENS.",
              now="See the BN254 card: three of these chains check their proofs with BN254.",
              do="If a rollup accepted a false state root, make ENS accept false records for names on that chain.",
              lim="ENS does not control these rollups. Their own safeguards (delays, challenge periods) apply."),
'C2-BN254': dict(t="The Linea, Scroll and zkSync proofs ENS trusts are checked on L1 with BN254",
              code="Linea, Scroll and zkSync prove their L2 state to Ethereum with zero-knowledge proofs. Their Ethereum contracts check those proofs over the BN254 curve. ENS's proof gateways for these chains start from those state roots.",
              q="BN254 is a pairing curve. A quantum computer breaks it, as it breaks other elliptic curves.",
              brk="Someone could forge a proof that a rollup contract accepts.",
              now="The Ethereum Foundation says \"BN254 should now be treated as insecure, including against classical, non-quantum attackers\" (December 6, 2026). This is the only curve a primary source calls insecure today.",
              do="If a forged proof finalized a false state root, make ENS accept false records for names on that chain.",
              lim="Each rollup can add its own checks before it accepts a state root. The findings do not show whether a forged proof alone is enough."),
'C2-T4': dict(t="Some L2 answers rely on blob data checked with pairing math",
              code="For Scroll and Linea, the gateway links L2 data to the blobs those chains publish on Ethereum, by hashing their KZG commitments. The KZG check itself happens on Ethereum.",
              q=KZG_Q, brk="Someone could make false blob data pass the KZG check.", now=KZG_NOW,
              do="Feed false L2 data, and so false records, to ENS.",
              lim="The KZG check is Ethereum's own, so this exposure is shared with Ethereum itself."),
'C2-T1': dict(t="\"Trusted\" checkers accept a signed answer with no proof",
              code="Some checkers skip proofs and accept L2 state signed by one configured secp256k1 signer. Their owner can change the signers and gateway addresses.",
              q=K1_Q, brk="Someone could work out the signer's key and sign any L2 state.", now=K1_NOW,
              do="Make ENS accept false records for every name using that checker.",
              lim="The signer's public key is visible once it has signed. The findings do not say which names use these checkers."),
'C2-T2': acct("Proof checkers have an owner who can replace gateway addresses. The Polygon checker trusts a log from one configured contract.",
              "Point a checker to a gateway the attacker runs; proofs would still be checked, so this mainly blocks answers.", "An owner can replace the gateway addresses"),
'C2-T3': deploy("Proof-gateway deploy scripts send from deployer accounts. One test server signs L2 state roots with a secp256k1 key.", "The accounts that deployed the contracts"),
'C2-T7': secret("Gateway servers and scripts put RPC keys (Alchemy, dRPC) and explorer API keys in config files.", "Use those services under the configured accounts.", "RPC and API keys in config files"),
# ---- DAO governance ----
'D1-T1': acct("The ENS token and the governor accept votes, delegations and token approvals sent as signed messages, checked with secp256k1.",
              "Vote, delegate or approve spending on behalf of any exposed token holder.", "Votes, delegations and token approvals can be signed"),
'D1-T2': acct("Governance power comes from the calling account: delegates vote with their voting weight, the timelock (the delay contract) carries out passed proposals, and single owners run the token lock, the token stream and the multi-delegate contract.",
              "Vote with the weight of exposed delegates. With enough of that weight, pass a proposal; the timelock would then carry it out after its delay.",
              "Delegates, the timelock and owners control governance",
              "Votes and the timelock delay are public, so a takeover would be visible before it took effect. Delegates' public keys only appear after their first transaction."),
'D1-T3': deploy("Deploy scripts created the timelock, the token, the governor and helper contracts from a deployer account.", "The accounts that deployed the governance contracts"),
'D1-T5': dict(t="The airdrop proves claims with a hash tree", code="The token airdrop proves each claim with a Merkle tree hashed with Keccak-256 over the address and amount.",
              q=HPROOF_Q, brk=HASH_BREAK, now=HASH_NOW, do="Nothing practical.", lim="The airdrop is historical."),
'D1-T0': dict(t="The package manager is pinned by its hash", code="The governance repository pins the pnpm package manager by its SHA-512 fingerprint.",
              q=HASH_Q, brk=HASH_BREAK, now=HASH_NOW, do="Nothing practical.", lim="SHA-512 keeps about 256 bits of strength against a quantum computer, far out of reach."),
# ---- ENS apps ----
'E1-T2': acct("The ENS apps send transactions from the user's connected wallet. They show or hide actions by comparing the user's address with the name's owner, registrant or role holder.",
              "This comes from the user's wallet, not the app: an exposed wallet can lose its names however the app behaves.",
              "Users act through their connected wallet",
              "The app only reflects what the contracts allow. The real control is on the blockchain (see \"ENSRegistry and Root\" and \"PublicResolver and OwnedResolver\")."),
'E1-T1': acct("The apps make and check signatures: wallet sign-in (SIWE), signing for smart accounts and session keys, and DNSSEC checks in a debugging tool.",
              "Sign in to the apps as an exposed wallet, or sign actions for its smart account.", "The apps make and check signatures",
              "The DNSSEC debugging tool only shows results; it does not change anything on the blockchain."),
'E1-T7': secret("The apps and their servers hold shared secrets: login sessions (HS256 tokens) issued after wallet sign-in, and API keys for The Graph, SendGrid, Rhinestone, Crowdin and others.",
                "Use a stolen session as that user, or use a service under the app's account.", "Login sessions and service keys are shared secrets"),
'E1-T6': dict(t="The DNSSEC debugging tool ships its own copy of the root keys",
              code="The browser DNSSEC debugging tool bundles the DNS root keys (RSA with SHA-256). Push notifications are tied to one fixed P-256 server key.",
              q=RSA_Q + " " + P256_Q, brk="Someone could forge results in the debugging tool, or send push notifications as the server.",
              now="No reported break of RSA or P-256; the NSA lists P-256 for replacement.",
              do="Show a false DNSSEC result in the tool, or send fake notifications.", lim="The tool only shows results. Notifications change nothing on the blockchain."),
'E1-T9': fmt("The apps read and copy the public-key record when they move a name to a new resolver."),
'E1-T3': dict(t="The NFT renderer trusts messages by which website they come from",
              code="The commemorative NFT renderer accepts messages and frames by their website origin, not by a signature.",
              q=NOTQ, brk="Nothing.", now="A bug in the origin check would be a web-security issue.", do="Interfere with NFT image export.", lim="The check uses no key pair or signature, so a quantum computer has nothing to attack."),
'E1-T0': dict(t="Other cryptography not yet sorted",
              code="Ed25519 and Ed448 in the DNSSEC debugging tool, AES-GCM encryption of sessions, encryption of push messages, and random secrets for registration.",
              q="Ed25519 and Ed448 are elliptic-curve signatures, which a quantum computer could break. AES-GCM is symmetric encryption and is only weakened slightly.",
              brk="Someone could forge Ed25519 or Ed448 results in the debugging tool.", now="No reported break. The NSA lists EdDSA (which includes Ed25519) among what U.S. national security systems should replace.",
              do="Show false results in the debugging tool.", lim="The debugging tool only displays results. The findings do not show it changing what ENS accepts onchain."),
'E2-T9': fmt("go-ens and ensjs read and write the public-key record format (EIP-619 and ENSIP-5)."),
'E2-T2': acct("The libraries compare the sending account with the registrant or controller before they build a transaction.",
              "This comes from the user's wallet, not the library.", "The libraries check the sender before building a transaction",
              "The real control is on the blockchain."),
'E2-T1': acct("go-ens signs and checks transactions with secp256k1. One library package is published with signed build records (Sigstore).",
              "Sign transactions as an exposed wallet.", "go-ens signs transactions with today's wallet signatures",
              "The build records use short-lived signing keys, which narrows that window."),
# ---- Services ----
'F1-T1': acct("The avatar and header upload service accepts an image only with a signed message from the name's owner, checked as secp256k1 or a smart-account signature.",
              "Upload a different avatar or header for names owned by exposed wallets.", "Avatar uploads are approved by the name owner's signature"),
'F1-T7': secret("The image and data services use Infura and OpenSea API keys, lists of allowed websites, and webhook secrets.", "Use those services under the configured accounts.", "Service keys, allowed-website lists and webhook secrets"),
'F2-T7': secret("Small web services use a MoonPay API key and signing secret (HMAC-SHA-256), an Alchemy key and a sign-in client secret.", "Use those services under the configured accounts, or sign MoonPay requests.", "Payment and data service keys"),
'F3-T1': acct("Release workflows hold secp256k1 private keys. One signs multisig proposals to change where the portal website points (its contenthash). One signs storage receipts for Swarm, a decentralized file store.",
              "Propose a change to where the portal points; the multisig signers would still have to approve it.", "Release workflows hold private keys that sign app releases",
              "These keys sit in the workflow's secrets, so anyone who can read them can already use them today. The multisig still needs its signers."),
'F3-T3': secret("Release and deploy workflows act with GitHub workflow tokens and Cloudflare deploy tokens.", "Change releases or deploy changed services within the token's scope.", "Workflow tokens for GitHub and Cloudflare"),
'F3-T7': secret("Workflows use Slack webhook addresses, Cloudflare and GitHub tokens and other secrets.", "Post messages or use services under the configured accounts.", "Other workflow secrets"),
'F3-T5': dict(t="Portal releases are stored by their hash on Swarm", code="Each portal release is addressed on Swarm by a Keccak-256 Merkle fingerprint.",
              q=HPROOF_Q, brk=HASH_BREAK, now=HASH_NOW, do="Nothing practical.", lim="The risk is in who can change which fingerprint the name points to; see \"release-portal.yml and deploy-docs.yml\"."),
'F4-T7': dict(t="9 of 12 sites already use quantum-safe connection setup",
              code="Of 12 public ENS websites, 9 set up their encrypted connection with a hybrid quantum-safe method (X25519 plus ML-KEM-768), 1 used a classical method only (ECDH on P-384), and 2 did not respond. The site certificates seen use classical signatures (ECDSA or RSA).",
              q="A classical connection setup could be recorded today and decrypted once a quantum computer exists. Classical certificates could be forged once one exists.",
              brk="Someone could decrypt recorded traffic from the one classical site, and impersonate any of the sites.",
              now="No reported break. The NSA tells U.S. national security systems to move connections to TLS 1.3 with quantum-safe settings.",
              do="Read recorded traffic to the classical site, or pose as an ENS website.", lim="The hybrid sites are protected against record-now, decrypt-later. Impersonation needs a quantum computer to exist at the time."),
'F5-T2': acct("Old organization-level contracts (Controllable, Migrations, Ownable) give control to one owner or approved account.",
              "Use whatever control those old contracts still have.", "A single owner controls each old contract",
              "The findings do not say whether these contracts are still in use."),
}

HASH_CODE = {
 'A1': "The registry finds names by their fingerprints (namehash and labelhash, Keccak-256).",
 'A2': "The .eth registrar uses Keccak-256 for name IDs, commit-reveal registration and interface IDs.",
 'A3': "The Name Wrapper uses Keccak-256 for name IDs and interface IDs.",
 'A4': "Resolvers use Keccak-256 to store records by name and to identify interfaces.",
 'A5': "Primary-name code uses Keccak-256 for reverse-name IDs and storage keys.",
 'A6': "DNS in ENS uses Keccak-256 for records and names, SHA-256 and SHA-1 for DNS key fingerprints (DS records), and SHA-1 for NSEC3 name hashing.",
 'A7': "Shared code uses Keccak-256 for name encoding, byte comparisons and contract addresses. It also bundles a SHA-1 library (solsha1).",
}
def hashcard(c):
    code = HASH_CODE.get(c['component'], f"{GROUP[c['component']]} {'uses' if GROUP[c['component']].endswith(('code', 'projects', 'in ENS', 'governance')) else 'use'} hash functions (mostly Keccak-256) for names, lookup keys, interface IDs and fingerprints.")
    now = HASH_NOW + (f" SHA-1 is the exception: ordinary computers can already make SHA-1 collisions ({c['sha1']} uses here)." if c['sha1'] else "")
    lim = "Most of these are names and lookup keys, not security checks." + (" Where SHA-1 protects DNS data (DS type 1, NSEC3), a collision could matter today." if c['sha1'] else "")
    return dict(t="Hashes" + (", including old SHA-1" if c['sha1'] else ""), code=code, q=HASH_Q, brk=HASH_BREAK, now=now,
                do="Nothing practical." if not c['sha1'] else "Where SHA-1 is used for security, build two inputs with the same fingerprint.", lim=lim)

claims = json.load(open('data/claims.json'))
out = {}
for c in claims:
    out[c['claim']] = hashcard(c) if c['type'] == 'T8' else C.get(c['claim'])
out['C2-BN254'] = C['C2-BN254']

OVERRIDE = {
 'B5-T3': dict(brk="Someone could work out the relayer or owner keys and send transactions as them.",
               do="Send registrations or move funds as those accounts.",
               lim="The findings do not say what else these keys control."),
 'E1-T0': dict(brk="Someone could forge Ed25519 or Ed448 results in the debugging tool, or break the P-256 key exchange behind recorded push messages.",
               do="Show false results in the debugging tool, or read recorded push notifications."),
 'E1-T8': dict(code="ENS apps use hash functions (mostly Keccak-256) for names, lookup keys, interface IDs and fingerprints, and SHA-1 in the DNSSEC debugging tool and the WebSocket handshake.",
               lim="Most of these are names and lookup keys, not security checks. Where the debugging tool checks DNS key fingerprints with SHA-1 (DS type 1), a collision could matter today; the tool only displays results."),
 'E2-T8': dict(code="ENS app libraries use hash functions (mostly Keccak-256) for names, lookup keys and interface IDs, and ensjs uses SHA-1 when it checks DNS import proofs (DS type 1).",
               lim="Most of these are names and lookup keys, not security checks. Where SHA-1 checks a DNS key fingerprint for an import, a collision could matter today."),
 'F1-T8': dict(code="Name image and data services use hash functions (mostly Keccak-256) for names, lookup keys and fingerprints, and SHA-1 for a cache tag (ETag).",
               do="Nothing practical.",
               lim="Most of these are names and lookup keys. SHA-1 appears only in a cache tag, not a security check."),
}
for k, d in OVERRIDE.items(): out[k].update(d)
missing = [k for k, v in out.items() if v is None]
extra = [k for k in C if k not in out]
for k, v in out.items():
    if v: v['title'] = f"{GROUP[k.split('-')[0]]}: {v['t']}"
json.dump({'group': GROUP, 'cards': out}, open('data/cards.json', 'w'), indent=1, ensure_ascii=False)
print('cards', len(out), 'missing', missing, 'extra', extra)
