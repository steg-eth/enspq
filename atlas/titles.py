"""Card titles (the code each card covers) and subtitles (what it is, and what is exposed)."""
DW = 'They ran from one deployer wallet, controlled by one secp256k1 key.'
HB = 'A quantum computer barely weakens that hash.'
A = {
 'A1-T2': ('ENSRegistry and Root', 'The contracts that record the wallet each name belongs to. That wallet is controlled by one secp256k1 key.'),
 'A1-T3': ('Registry and Root deploy scripts', 'The scripts that created the registry and the root. ' + DW),
 'A1-T8': ('ENS.lll and ENSRegistry', 'The registry code that finds a name by its Keccak-256 hash. ' + HB),
 'A2-T2': ('BaseRegistrarImplementation and RegistrarSecurityController', 'The contracts that hold each .eth name as a token and decide who may register it. Their owners are wallets, controlled by secp256k1 keys.'),
 'A2-T3': ('.eth registrar deploy scripts', 'The scripts that installed the .eth registrar and its controllers. ' + DW),
 'A2-T8': ('ETHRegistrarController and BulkRenewal', 'The contracts that register and renew .eth names. They use Keccak-256 hashes, which a quantum computer barely weakens.'),
 'A3-T2': ('NameWrapper, ERC1155Fuse and Controllable', "The contracts that wrap a name as a token with permission locks. Token owners and the wrapper's owner are wallets, controlled by secp256k1 keys."),
 'A3-T3': ('NameWrapper deploy scripts', 'The scripts that installed the Name Wrapper and its image service. ' + DW),
 'A3-T8': ('NameWrapper.sol', 'The wrapper code that turns names into IDs. It uses Keccak-256, which a quantum computer barely weakens.'),
 'A4-T2': ('PublicResolver and OwnedResolver', "The resolvers that store a name's records, such as its wallet address. The owners, operators and delegates who write records are wallets, controlled by secp256k1 keys."),
 'A4-T3': ('Resolver deploy scripts', 'The scripts that installed the public, owned and extended DNS resolvers. ' + DW),
 'A4-T8': ('Resolver profiles', 'The record types a resolver stores. They are keyed by Keccak-256, which a quantum computer barely weakens.'),
 'A4-T9': ('PubkeyResolver profile (EIP-619)', 'The record that publishes a public key for a name. It holds one secp256k1 key as two 32-byte numbers, and has no room for another key type.'),
 'A5-T0': ('ChainReverseResolver', 'The resolver that reads primary names from L2 chains. Its owner can replace the checker and the gateway addresses. Where that owner is a wallet, a secp256k1 key controls it.'),
 'A5-T1': ('SignatureUtils and L2ReverseRegistrar', "The code that sets an address's primary name from a message that address signed. It checks secp256k1 signatures, or a smart account's own check."),
 'A5-T2': ('ReverseRegistrar and DefaultReverseRegistrar', "The registrars where each address sets its own primary name. The addresses and the registrar's owner are wallets, controlled by secp256k1 keys."),
 'A5-T3': ('Reverse registrar deploy scripts', 'The scripts that installed the primary-name registrars on Ethereum and each L2 chain. They ran from deployer wallets, controlled by secp256k1 keys.'),
 'A5-T4': ('OPBlob.sol and kzg.ts', 'The code that reads OP-chain primary names from blob data. It checks that data with KZG commitments, built on pairing math.'),
 'A5-T5': ('LineaTrie, MerkleTrie and tries.ts', 'The code that proves primary names from L2 storage, with Merkle-Patricia proofs hashed with Keccak-256 and Poseidon2 for Linea. A quantum computer barely weakens those hashes.'),
 'A5-T6': ('OPBatchInboxVerifier and OPFaultVerifier', "The contracts that start L2 proofs from fixed Ethereum sources. They rely on the OP batch poster's secp256k1 key and on KZG parameters."),
 'A5-T7': ('chains.ts and prove.ts', 'The prover scripts that read blockchain data through RPC services. Their access keys sit in the web address. Anyone who reads the file can use them. This is not a quantum risk.'),
 'A5-T8': ('L2ReverseResolver, ReverseRegistrar and the indexer', 'The code that stores and reads reverse names by Keccak-256 ID. ' + HB),
 'A6-T0': ('dnsprovejs prove.ts', 'The tool that builds DNSSEC proofs for ENS. It finds the right DNS key by a 16-bit key tag, which does no security work.'),
 'A6-T1': ('DNSSEC algorithm contracts', 'The contracts that check each DNS signature. They verify RSA and P-256 signatures.'),
 'A6-T2': ('DNSSECImpl and DNSRegistrar', 'The contracts that accept a web name into ENS after the signature check. Their owners can replace the checking code and the allowed suffixes. Where an owner is a wallet, a secp256k1 key controls it.'),
 'A6-T3': ('DNSSEC and DNS registrar deploy scripts', 'The scripts that installed the DNSSEC contract, the DNS registrar and the suffix list. ' + DW),
 'A6-T6': ('DNSSECImpl root keys', 'The two DNS root keys written into the DNSSEC contract. They are RSA-2048 keys.'),
 'A6-T7': ('tldclaims hardhat config', 'An old config file in the tldclaims repo. It holds an Infura access key in the web address. Anyone who reads the file can use it. This is not a quantum risk.'),
 'A6-T8': ('BytesUtils, RRUtils and DNSRegistrar', 'The code that reads DNS records and names. It uses Keccak-256 and SHA-256, and SHA-1 for key fingerprints and NSEC3, where ordinary computers can already make collisions.'),
 'A6-T9': ('ccip-read-dns-gateway OwnedResolver artifact', 'A saved copy of a deployed resolver. It includes the secp256k1 public-key record format, which has no room for a quantum-safe key.'),
 'A7-T0': ('ens-contracts package.json', 'The config that publishes the ens-contracts npm package. It sets no signature or provenance. Someone who takes over the publishing account could publish a changed package. This is not a quantum risk.'),
 'A7-T1': ('UniversalSigValidator', "The shared contract that checks signed messages. It checks secp256k1 signatures, or a smart account's own check (ERC-6492)."),
 'A7-T2': ('MigrationHelper and shared helpers', 'The helper contracts used in migration. A single owner can transfer or give up control. Where that owner is a wallet, a secp256k1 key controls it.'),
 'A7-T3': ('Shared deploy and task scripts', 'The scripts that deploy contracts and seed test data. They send transactions from deployer wallets, controlled by secp256k1 keys.'),
 'A7-T6': ('create_l2_safe script', 'The script that creates the L2 multisig. It sets 1 of 4 signers in test and 2 of 3 in main, each signing with secp256k1.'),
 'A7-T7': ('hardhat.config and rocketh', 'The shared config files. They hold an Infura access key in the web address. Anyone who reads the files can use it. This is not a quantum risk.'),
 'A7-T8': ('BytesUtils, NameCoder and solsha1', 'The shared code that encodes names and compares bytes. It uses Keccak-256, and a bundled SHA-1 library, where ordinary computers can already make collisions.'),
 'A7-T9': ('Legacy PublicResolver (mainnet_9412610)', 'An archived copy of the mainnet public resolver. It includes the secp256k1 public-key record format, which has no room for a quantum-safe key.'),
}

K = 'wallets, controlled by secp256k1 keys.'
B = {
 'B1-T2': ('PermissionedRegistry and StandardRentPriceOracle', 'The contracts that hold ENSv2 names and set their prices. Role holders and owners are ' + K),
 'B1-T8': ('ETHRegistrar and PermissionedRegistry', 'The code that registers, renews and looks up names by Keccak-256 hash. ' + HB),
 'B2-T2': ('PermissionedResolver and UpgradableUniversalResolverProxy', "The resolvers that store records, and the proxy apps use to look up names. Role holders and the proxy's admin are " + K),
 'B2-T8': ('PermissionedResolver and LibResolution', 'The resolver and lookup code that keys records by Keccak-256 hash. ' + HB),
 'B2-T9': ('PermissionedResolver.setPubkey', 'The function that stores a public key for a name. It holds one secp256k1 key, and has no room for another key type.'),
 'B3-T1': ('L2ReverseRegistrar._validateSignature', "The check for primary-name changes relayed with the address's signature. It accepts secp256k1 signatures, or a smart account's own check."),
 'B3-T2': ('L2ReverseRegistrar and ReverseRegistrarAdapter', 'The code where each address, or a namer it approves, sets its primary name. Those addresses are ' + K),
 'B3-T3': ('AccountNamerLib.sol', 'A deploy step for primary names. It sends from a deployer wallet, controlled by one secp256k1 key.'),
 'B3-T8': ('L2ReverseRegistrar and StandaloneReverseRegistrar', 'The registrars that store primary names by Keccak-256 ID. ' + HB),
 'B4-T0': ('DNSTLDResolver.sol', 'The ENSv2 DNS resolver, which points to the ENSv1 DNSSEC contract fixed at deployment. It carries the same RSA and P-256 exposure.'),
 'B4-T1': ('DNSTLDResolver._verifyDNSSEC', 'The function that accepts DNS records only after the ENSv1 DNSSEC check. That check uses RSA and P-256 signatures.'),
 'B4-T2': ('TemporaryDNSRegistrar', 'The temporary registrar for DNS names. Its owner can set the default resolver. Where that owner is a wallet, a secp256k1 key controls it.'),
 'B4-T8': ('DNSTLDResolver, DNSAliasResolver and DNSTXTResolver', 'The DNS resolvers that read names and records by Keccak-256 hash. ' + HB),
 'B4-T9': ('DNSTXTResolver.resolve', 'The function that reads a public key from DNS text into the public-key record. It holds one secp256k1 key, and has no room for another key type.'),
 'B5-T0': ('Nexus.validateUserOp', 'The Nexus smart-account check that hands each action to a validator module. In the setup ENS uses, that module checks secp256k1 signatures.'),
 'B5-T1': ('HCAOwnerAndSessionValidator and HCASignatureLib', 'The module that checks owner and session-key signatures on ENSv2 smart accounts. It checks secp256k1 signatures.'),
 'B5-T2': ('StandaloneSingleOwnerHCA and ModuleManager', "The smart-account contracts that let the account, its modules and its owner make changes. The owner is a wallet, controlled by a secp256k1 key."),
 'B5-T3': ('liveHcaRhinestoneRegistration.ts and HCAFundingSessionValidator', 'The live registration script and its funding check. It sends from local relayer and owner ' + K),
 'B5-T6': ('StandaloneHCAFactory', "The factory that fixes each account's owner when it is created. That owner is a wallet, controlled by a secp256k1 key."),
 'B5-T7': ('liveHcaRhinestoneRegistration.ts', 'The live registration script. It holds API keys for the Circle and Rhinestone services. Anyone who reads the file can use them. This is not a quantum risk.'),
 'B5-T8': ('HCAOwnerAndSessionValidator, HCAFundingSessionValidator and liveHcaRhinestoneRegistration.ts', 'The account code that hashes approvals and lookup keys with Keccak-256. ' + HB),
 'B6-T1': ('setupDevnet, migration utils.ts and uploadCoverage.ts', 'The helpers that sign owner and handover transactions during migration. They sign with secp256k1 keys.'),
 'B6-T3': ('migration.ts, migrate.ts and setup.ts', 'About 200 v1-to-v2 migration and setup steps. They run from deployer and admin ' + K),
 'B6-T5': ('setup.ts', 'A test step that compares two state roots to decide whether to reset a test chain. It uses no cryptography a quantum computer weakens.'),
 'B6-T6': ('uploadCoverage.ts', "The script that downloads a release-signing key for coverage uploads. It doesn't check the key's fingerprint or type, and that key may be RSA or elliptic-curve."),
 'B6-T7': ('uploadCoverage.ts, exportTheGraphRegistrations.ts and migrate.ts', 'The scripts that call Codecov, The Graph and Etherscan. They hold API keys and tokens. Anyone who reads the file can use them. This is not a quantum risk.'),
 'B6-T8': ('migrate.ts and migration.ts', 'The migration scripts that hash names and lookup keys with Keccak-256. ' + HB),
 'B7-T1': ('Solady ECDSA and EIP712', 'Copied libraries that recover signers and sign typed data. They use secp256k1 signatures.'),
 'B7-T2': ('VerifiableFactory and copied ens-contracts helpers', "Copied helpers that trust the caller's address. Where the caller is a wallet, a secp256k1 key controls it."),
 'B7-T3': ('Copied Create2 and VerifiableFactory', "The copied packages' own deploy code. It runs from deployer " + K),
 'B7-T8': ('Solady EfficientHashLib', 'Copied hashing code, mostly Keccak-256. ' + HB),
 'B7-T9': ('lib/ens-contracts PubkeyResolver', 'A copied public-key record from ens-contracts. It holds one secp256k1 key, and no other key type.'),
 'B8-T1': ('DNSSEC.verifyRRSet and RRUtils (copy)', "ENSv2's copy of the DNSSEC check code. It accepts RSA and P-256 signatures."),
 'B8-T2': ('Ownable, Controllable and alto-config.json', "Shared access control, and the local transaction-relay setup. Owners, role holders and Alto's sending keys are " + K),
 'B8-T3': ('rocketh/config.ts and hardhat.config.ts', "The config files that set ENSv2's deployer accounts. Those accounts are " + K),
 'B8-T6': ('DNSSEC.anchors (copy)', "The DNS root keys in ENSv2's copy of the DNSSEC contract, set at deployment. They are RSA keys."),
 'B8-T8': ('PermissionedAddressSet, BytesUtils and NameCoder', 'Shared code that hashes names and labels with Keccak-256. ' + HB),
}
A.update(B)

C = {
 'C1-T1': ('OffchainResolver, SignatureVerifier and gateway server.ts', 'The gateway that signs each offchain answer, and the contracts that check the signature. It signs with a secp256k1 key.'),
 'C1-T2': ('durin L1Resolver and L2Registry', 'The durin resolver and L2 registry contracts, controlled by name, token and contract owners. Where an owner is a wallet, a secp256k1 key controls it.'),
 'C1-T3': ('DeployL1Resolver.sh, DeployL2Contracts.sh and DeployL2Registrar.sh', "The scripts that deploy durin's contracts. " + DW),
 'C1-T6': ('OffchainResolver constructor and DeployL1Resolver.s.sol', 'The code that fixes the accepted gateway signers at deployment. Those signers are secp256k1 keys.'),
 'C1-T7': ('VerifyL1Resolver.sh, VerifyL2Contracts.sh and query.ts', "durin's verify and gateway scripts. They hold block-explorer API keys, an RPC key and the GitHub workflow token. Anyone who reads the files can use them. This is not a quantum risk."),
 'C1-T8': ('durin L2Registry, OffchainResolver and batch-gateway client.js', 'The gateway contracts and client code that hash names and lookup keys with Keccak-256. ' + HB),
 'C2-T1': ('TrustedVerifier and LazyTrustedVerifier', 'The checkers that accept L2 state signed by one configured signer, with no proof. That signer is a secp256k1 key.'),
 'C2-T2': ('LazyOwnable, PolygonPoSVerifier and ZKSyncVerifier', 'The proof checkers whose owner can replace gateway addresses. Where the owner is a wallet, a secp256k1 key controls it.'),
 'C2-T3': ('deploy.ts, serve.ts and evmgateway verifier deploy scripts', 'The scripts that deploy the proof checkers, and a test server that signs L2 state roots. Both use secp256k1 keys.'),
 'C2-T4': ('EuclidRollup, UnfinalizedLineaRollup and beacon.ts', 'The gateway code that links Scroll and Linea data to their blobs on Ethereum. Those blobs are checked with KZG, built on pairing math.'),
 'C2-T5': ('linea.ts, eth.ts and Blake2S.sol', 'The code that proves each L2 answer with Merkle proofs, hashed with Keccak-256, MiMC, Poseidon2 or BLAKE2s. A quantum computer barely weakens those hashes.'),
 'C2-T6': ('OPVerifier and LineaVerifier', 'The checkers that read L2 state from one rollup contract on Ethereum, fixed at deployment. They inherit whatever breaks that L2 chain\'s own proofs, such as BN254 on Linea.'),
 'C2-T7': ('chains.ts, providers.ts and verifier hardhat configs', 'The gateway config files and scripts. They hold Alchemy and dRPC RPC keys and explorer API keys. Anyone who reads the files can use them. This is not a quantum risk.'),
 'C2-T8': ('rows.ts, StarknetRollup.ts, BoLDRollup.ts and MorphRollup.ts', 'The gateway code that hashes names, keys and fingerprints, mostly with Keccak-256. ' + HB),
 'C2-BN254': ('Linea, Scroll and zkSync L1 verifier contracts', "The rollup contracts on Ethereum that check these chains' zero-knowledge proofs. They check over BN254, which the Ethereum Foundation calls insecure today."),
}
A.update(C)

D = {
 'D1-T0': ('multi-delegate package.json', 'The config that pins the pnpm package manager by its SHA-512 hash. ' + HB),
 'D1-T1': ('ENSToken and ENSGovernor', 'The token and governor that accept signed votes, delegations and token approvals. They check secp256k1 signatures.'),
 'D1-T2': ('ERC20MultiDelegate, TokenLock and TokenStream', 'The governance contracts where delegates vote, the timelock carries out proposals and single owners run the token lock, stream and multi-delegate. Where a delegate or owner is a wallet, a secp256k1 key controls it.'),
 'D1-T3': ('00_timelock.js, 00_token.js and 10_governor.js', 'The scripts that created the timelock, token, governor and helpers. ' + DW),
 'D1-T5': ('MerkleAirdrop and merkle.js', 'The airdrop that proves each claim with a Keccak-256 hash tree over address and amount. ' + HB),
 'D1-T8': ('ENSGovernor and ERC20MultiDelegate', 'The governance code that hashes proposals and lookup keys with Keccak-256. ' + HB),
}
A.update(D)

HS = 'A quantum computer barely weakens Keccak-256, and ordinary computers can already make SHA-1 collisions.'
PK = 'That record holds one secp256k1 key, and has no room for another key type.'
E = {
 'E1-T0': ('useRegistrationReducer.ts, push.ts and dqa-server/auth.ts', 'App code with Ed25519 and Ed448 in the DNSSEC debugging tool, AES-GCM session encryption and Web Push message encryption. A quantum computer barely weakens AES-GCM.'),
 'E1-T1': ('registration.machine.ts, crypto.ts and registration.hca.actors.ts', 'The app code that signs in with a wallet (SIWE) and signs for smart accounts and session keys. It uses secp256k1 signatures.'),
 'E1-T2': ('registration.actors.ts, ChoosePrimaryNameDialog.tsx and rules.ts', "The app code that sends transactions from the user's connected wallet and shows actions by matching the user's address. That wallet is controlled by a secp256k1 key."),
 'E1-T3': ('migrationCompletionCheckpoint.ts', 'The NFT renderer check that accepts messages by website origin, not by signature. It uses no cryptography a quantum computer weakens.'),
 'E1-T6': ('walkChain.ts, evaluateZone.ts and constants.ts', "The DNSSEC debugging tool's bundled DNS root keys, and the push server's fixed P-256 key."),
 'E1-T7': ('auth.ts, telegram.ts and issueRhinestoneAccessToken.ts', 'The app and server code that holds login-session tokens (HS256) and API keys for The Graph, SendGrid, Rhinestone and others. Anyone who reads them can use them. This is not a quantum risk.'),
 'E1-T8': ('buildAtomicMigrationBatches.ts, copyMigrationReadiness.ts and subnameRecreation.ts', 'The app code that hashes names, keys and fingerprints, mostly with Keccak-256 and some SHA-1. ' + HS),
 'E1-T9': ('resolverImport.ts and buildMigrationPlan.ts', 'The app code that copies the public-key record when a name moves resolver. ' + PK),
 'E2-T1': ('go-ens signer.go and call.go, ensjs package.json', 'The library code that signs and checks transactions, and the config that publishes ensjs with signed build records (Sigstore). Both use elliptic-curve signatures (secp256k1 and P-256).'),
 'E2-T2': ('go-ens name.go, registry.go and subname.go', "The library code that checks the sender against the registrant or controller before building a transaction. That sender's wallet key is secp256k1."),
 'E2-T8': ('go-ens contract.go and registry.go, ensjs getDnsImportData.ts', 'The library code that hashes names, keys and interface IDs, mostly with Keccak-256 and some SHA-1. ' + HS),
 'E2-T9': ('go-ens resolver.go and publicresolverv2.go', 'The library code that reads and writes the public-key record (EIP-619, ENSIP-5). ' + PK),
}
A.update(E)

SEC2 = 'Anyone who reads them can use them. This is not a quantum risk.'
F = {
 'F1-T1': ('ens-avatar-worker eth.ts, avatar.ts and header.ts', "The upload service that accepts an avatar or header only with the name owner's signed message. It checks secp256k1 signatures, or a smart-account check."),
 'F1-T7': ('webhook.ts, ens-avatar fetch.ts and metadata-service-v2 index.ts', "The image and data services' Infura and OpenSea keys, allowed-website lists and webhook secrets. " + SEC2),
 'F1-T8': ('blockchain.ts, metadata.ts and ens-avatar ethers.ts', 'The service code that hashes names, keys and fingerprints, mostly with Keccak-256 and some SHA-1. ' + HS),
 'F2-T7': ('moonpay-worker index.js, fetchDentityFederatedToken.ts and getNfts.ts', "The services' MoonPay key and HMAC signing secret, Alchemy key and sign-in client secret. " + SEC2),
 'F2-T8': ('ens-cfw dynamic.ts and address.ts', 'The worker code that hashes names and addresses with Keccak-256. ' + HB),
 'F3-T1': ('release-portal.yml and deploy-docs.yml', "The release workflows that hold secp256k1 keys, one signing multisig proposals to repoint the portal's contenthash and one signing Swarm storage receipts."),
 'F3-T3': ('publish.yml, linear-production-release.yml and cointype-worker deploy.yml', 'The workflows that act with GitHub workflow tokens and Cloudflare deploy tokens. ' + SEC2),
 'F3-T5': ('release-portal.yml', 'The workflow that stores each portal release on Swarm under its Keccak-256 Merkle hash. ' + HB),
 'F3-T7': ('release-api-worker.yml, release-manager.yml and pages-deployment.yaml', 'The workflows that hold Slack webhooks, Cloudflare and GitHub tokens and other secrets. ' + SEC2),
 'F3-T8': ('run.mjs, claude-codex-hook.mjs and metadata-service-v2 ci.yml', 'The automation scripts that hash files and keys, mostly with Keccak-256. ' + HB),
 'F4-T7': ('TLS on 12 public ENS websites', "The encrypted connections of ENS's public sites. 9 use a hybrid quantum-safe setup (X25519 plus ML-KEM-768), 1 is classical only and 2 didn't respond. A connection to the classical site could be recorded now and decrypted once a quantum computer exists, and all the certificates use classical signatures."),
 'F5-T2': ('root Controllable.sol, Migrations.sol and Ownable.sol', 'Old organization contracts controlled by one owner or approved account. Where that is a wallet, a secp256k1 key controls it.'),
 'F5-T8': ('root Root.sol', 'An old organization contract that hashes names with Keccak-256. ' + HB),
}
A.update(F)
TITLES = {k: v[0] for k, v in A.items()}
ABOUT = {k: v[1] for k, v in A.items()}
