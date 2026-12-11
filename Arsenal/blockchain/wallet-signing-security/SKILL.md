---
name: wallet-signing-security
description: Assess wallet key management, signing UX, approvals and smart accounts for phishing, blind-signing and drainer risk on authorized engagements.
---

# Wallet & Signing Security
Test how keys are held and how signatures are requested, displayed and spent, so an authorized signature cannot be turned into an unintended transfer.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

This skill covers the security of self-custody and smart-account wallets
as a signing system, not the security of a single smart contract in
isolation. The unit of analysis is the path from intent to effect:

- What the user or signer believes they are authorizing.
- What the wallet software constructs and displays.
- What the signing device actually signs.
- What a contract accepts as authorization on-chain.
- What allowance, delegation or ownership state persists afterwards.

> **The principle:** A wallet can protect a private key perfectly and still lose all funds.

The Bybit theft of 21 February 2025 (about $1.5 billion per the FBI),
Radiant Capital in October 2024 (about $50 million per its post-mortem),
and WazirX in July 2024 (over $230 million per WazirX reporting) all
involved hardware wallets and multisignature schemes where the keys
were not extracted. What failed was presentation: signers approved one
thing on an interface and signed another payload. That presentation-to-
execution gap is the central object of this skill.

Scope of the discipline:

- Key generation, storage, backup and recovery models.
- Derivation standards and their failure modes.
- Signing primitives and message formats.
- Approval and allowance lifecycles.
- Transaction simulation and its limits.
- Drainer and phishing tradecraft as observed in the wild.
- Multisig ceremony security.
- Smart accounts under ERC-4337 and delegation under EIP-7702.
- Wallet client, extension, mobile and hardware attack surface.
- Revocation, nonce invalidation and incident response for signatures.

Out of scope, except where they intersect signing:

- General smart-contract auditing of DeFi protocols.
- Exchange internal custody engineering.
- Price, market and investment advice.
- Recovery of funds after an irreversible transfer.

Core mental models the operator must hold:

| Model | Statement | Test implication |
|---|---|---|
| Key safety is not signing safety | A secure element can faithfully sign a malicious payload | Always test what is displayed versus what is signed |
| A signature is a capability | Whoever holds a valid permit signature holds spending power | Treat off-chain signatures as live credentials |
| Allowances outlive intent | An approval persists until revoked or expired on-chain | Inventory allowances, not just balances |
| The host is untrusted by design | Browser, dApp front end and OS can all be compromised | Require independent verification on a trusted display or second path |
| Simulation is a forecast, not a proof | Simulated state can differ from execution state | Test simulation gaps explicitly; never report simulation as guarantee |
| Revocation is incomplete | Revoking an allowance does not recall an unsubmitted permit signature | Pair revocation with nonce invalidation where the scheme supports it |

Vocabulary used precisely in this skill:

| Term | Meaning in this skill |
|---|---|
| EOA | Externally owned account controlled by a single private key |
| Signer | Person or device that produces a signature |
| Spender / operator | Address authorized to move tokens on behalf of an owner |
| Allowance | On-chain quantity a spender may move under ERC-20 approve |
| Permit | Off-chain signed authorization (notably EIP-2612) that can be submitted by anyone |
| Clear signing | Device displays decoded intent in human-readable form before signing |
| Blind signing | Device signs a hash or opaque payload it cannot decode for the user |
| Drainer | Phishing kit that enumerates balances and requests maximally valuable permissions |
| Session key | Scoped, expiring key authorized by a smart account for limited actions |

## When to use
Use this skill when any of the following is in scope:

| Trigger | Typical engagement shape |
|---|---|
| Treasury or multisig review | Ceremony, signer devices, threshold, recovery and UI verification review |
| Wallet product security assessment | Client, extension, mobile app or hardware integration testing |
| Phishing or drainer incident response | Signature and allowance forensics after a suspected malicious signing |
| Pre-launch review of a signing flow | dApp requests signatures, permits, session keys or delegations |
| Smart-account deployment review | ERC-4337 account, factory, paymaster, bundler or guardian review |
| EIP-7702 rollout review | Delegation design, delegate contract and revocation path review |
| Approval hygiene programme | Organization-wide allowance inventory and revocation run |
| User-research or UX security review | Confirmation screens, warnings and address display testing |
| Custody migration | Moving between single-key, multisig, MPC or smart-account models |
| Tabletop or red-team exercise | Simulated drainer, compromised front end or compromised signer host |

Do not use this skill as the primary method when:

| Situation | Better primary approach |
|---|---|
| The question is purely whether a DeFi contract has a code bug | Dedicated smart-contract audit methodology |
| Funds were moved with a stolen seed phrase and no signing UX is in question | Incident response and key-compromise handling first |
| The target is a centralized exchange internal system the assessor cannot access | Custody attestation and controls review, with limits stated |
| The user asks how to drain, phish or steal from third parties | Refuse that use; this skill is for authorized assessment and defence |

Trigger phrases in a tasking that should invoke this skill include
"review our signing flow", "audit our multisig", "user signed something
and lost funds", "check our approvals", "assess Permit2 exposure",
"evaluate this wallet integration", and "test whether a malicious
front end could fool our signers".

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Before any active step, record the target, the
> scope and the permission in writing. No active testing begins until
> all three are recorded and confirmed by the authorizing party.

Record, at minimum:

| Field | Required content |
|---|---|
| Target | Wallet addresses, account contracts, dApp origins, wallet clients and versions in scope |
| Scope | Chains and chain IDs, testnet versus mainnet, which signers and devices may be used |
| Permission | Who authorized the assessment, in what role, and on what date |
| Funds at risk | Maximum value that may be moved in any test, and the test-funds source |
| Prohibited actions | Actions explicitly excluded, for example signing on production treasury without a second approver |
| Data handling | How seed material, signatures and screenshots will be handled, stored and destroyed |
| Stop conditions | Events that halt testing, for example unexpected mainnet value movement |

Rules that always apply:

- Authorized use only. Test only wallets, accounts, dApps and devices
  the authorizing party owns or is explicitly engaged to assess.
- Never request, record, photograph or transmit a real seed phrase,
  private key or hardware wallet PIN belonging to another person.
- Use dedicated test wallets and test funds for any exercise that
  produces signatures or transactions. Fund them with the minimum
  value the test requires.
- Prefer testnets or forked state for destructive or high-value paths.
  When mainnet behaviour must be verified, use minimal amounts and
  pre-agreed transactions only.
- A signature collected during testing is a live credential until it
  expires, is spent or its nonce is invalidated. Handle, log and
  dispose of test signatures accordingly.
- Do not interact with a suspected drainer or phishing site from a
  wallet holding real value. Use an isolated browser profile and an
  empty or minimally funded test wallet.
- Do not submit another party's captured permit or approval signature
  on-chain except where the engagement explicitly authorizes that
  exact submission as part of incident validation, and the effect is
  confined to in-scope test assets.
- Physical testing of signer devices, offices or signing ceremonies
  takes place only at sites the owner owns or is explicitly engaged
  to assess, with rules of engagement for on-site work agreed in
  advance: named escorts, permitted rooms and devices, permitted
  hours, what may be photographed, and how a challenge by staff is
  handled.
- If scope is ambiguous about whether an address, chain or signer is
  included, stop and clarify. Do not assume inclusion.
- Legal and regulatory requirements for handling customer assets vary
  by jurisdiction. This skill does not provide legal advice; escalate
  custody questions to the authorizing party's counsel.

## Workflow
> [!WARNING]
> Work in numbered phases. Do not skip the inventory and threat-model
> phases to jump to tooling; most signing losses are design and display
> failures, not exotic cryptography failures.

1. Phase 0 - Authorization and safety setup.
   - Confirm the authorization gate above is complete.
   - Create isolated test wallets, browser profiles and devices.
   - Record wallet client names, versions, chains and RPC endpoints.
   - Agree test amounts, stop conditions and evidence handling.
2. Phase 1 - Inventory.
   - Enumerate accounts: EOAs, multisigs, smart accounts, MPC shares.
   - Enumerate signers, devices, locations and recovery holders.
   - Enumerate chains, tokens, NFT collections and positions.
   - Enumerate existing allowances, Permit2 permissions, delegations.
   - Enumerate connected dApps, WalletConnect sessions and RPCs.
3. Phase 2 - Key-management review.
   - Trace generation: entropy source, device, environment, witnesses.
   - Trace backup: medium, locations, encryption, passphrase use.
   - Trace derivation: standards, paths, passphrases, account indexes.
   - Trace recovery: who can recover, with what, in what time.
   - Identify single points of failure and silent co-tenancy risks.
4. Phase 3 - Signing-surface mapping.
   - List every signature type the wallet or dApp can request.
   - For each type, record display, domain binding and on-chain effect.
   - Map which requests cost gas and which are gasless signatures.
   - Map which requests persist (allowances, delegations, ownership).
   - Flag every request the signing device cannot clear-sign.
5. Phase 4 - Controlled signing tests.
   - Execute benign versions of each request with test assets.
   - Capture what each surface shows: dApp, wallet pop-up, device.
   - Decode the actual payload independently and compare all three.
   - Record mismatches, truncations, omissions and encoding tricks.
6. Phase 5 - Adversarial presentation tests.
   - With authorization, present modified payloads via a test front end.
   - Test spender substitution, amount inflation and deadline extension.
   - Test domain substitution, chain confusion and contract substitution.
   - Test retry and error flows that request a second signature.
   - Test address-poisoning artefacts in history and address books.
7. Phase 6 - Simulation and warning evaluation.
   - Run each test transaction through the wallet's simulation path.
   - Compare simulated balance changes with actual fork execution.
   - Test state-dependent payloads that change between simulation
     and execution, within the authorized test environment only.
   - Evaluate warning coverage, wording, timing and bypassability.
8. Phase 7 - Allowance and persistence audit.
   - Inventory all on-chain approvals and Permit2 permission stores.
   - Classify each by spender trust, amount, expiry and last use.
   - Verify revocation paths actually zero or expire the permission.
   - Verify nonce invalidation for unsubmitted permit signatures.
   - Verify delegation revocation for any EIP-7702 designations.
9. Phase 8 - Multisig and smart-account ceremony tests.
   - Walk the full propose, review, sign, execute ceremony with tests.
   - Verify independent hash comparison between signers out of band.
   - Test owner addition, removal, threshold change and upgrades.
   - Test guardian, recovery, session-key and paymaster paths.
10. Phase 9 - Client and device attack-surface review.
    - Review extension permissions, content-script exposure and RPCs.
    - Review update mechanisms, download verification and pinning.
    - Review clipboard, address-book and transaction-history handling.
    - Review hardware device firmware, clear-signing support and apps.
11. Phase 10 - Incident-readiness check.
    - Confirm the team can inventory approvals within minutes.
    - Confirm revocation and nonce-invalidation runbooks exist.
    - Confirm signer contact and freeze procedures for custodians.
    - Confirm communication templates that do not request seed phrases.
12. Phase 11 - Reporting and retest.
    - Write findings in Evidence -> Finding -> Path form (see below).
    - Rate each finding by exploitability and value at risk.
    - Agree fixes, retest the exact payloads that failed, and close
      only on observed retest evidence, not on assertion.

## Techniques
Techniques are organized as dense reference tables. Each row names a
real, sourceable mechanism. Operators select rows relevant to the
in-scope wallet and record observed behaviour, not assumed behaviour.

### Key management models compared

| Model | Control rule | Main strength | Main failure mode | Assessment focus |
|---|---|---|---|---|
| Single-key EOA | One private key authorizes everything | Simplicity; universal support | One compromise or one bad signature drains the account | Key storage, signing display, allowance hygiene |
| Encrypted keystore file | Key encrypted under a password (Web3 Secret Storage) | Portable; password-gated at rest | Weak passwords are brute-forceable offline once the file leaks | Password strength, file handling, backup copies |
| Hardware wallet EOA | Key in a secure element or isolated device; host constructs payloads | Key extraction is hard | Blind signing of host-supplied payloads | Clear-signing coverage, trusted display, firmware |
| Shamir or split backup | Secret split into shares, threshold reconstructs | No single share reveals the secret | Reconstruction ceremony reassembles full secret in one place | Share custody, reconstruction environment |
| SLIP-39 backup | Shamir scheme standardized for mnemonic shares | Interoperable split backup | Same reconstruction risk; share confusion across groups | Group and member thresholds, share labelling |
| Multisig (for example Safe) | M-of-N owner signatures required | No single signer can move funds | All signers can be fooled by the same false display (Bybit, Radiant) | Ceremony independence, hash verification, UI supply chain |
| MPC custody | Key shares compute a signature jointly; no whole key exists in one place | No single device holds the key; policy engines possible | Policy misconfiguration; vendor and enclave trust | Policy rules, quorum for policy change, vendor review |
| Smart account (ERC-4337) | Contract defines validation: keys, passkeys, sessions, guardians | Programmable limits and recovery | Bug or unsafe rule in validation or upgrade path | validateUserOp logic, upgrade authority, guardian set |
| Delegated EOA (EIP-7702) | EOA designates contract code to execute as the account | Smart features without moving address | One authorization delegates the whole account | Delegate vetting, designation monitoring, revocation |
| Custodial wallet | Provider holds keys and authorizes under its policy | Recovery and support handled by provider | Provider compromise, freeze or misapplied policy | Provider controls, withdrawal policy, proof and insurance terms |

### Derivation and backup standards

| Standard | Subject | Security-relevant facts | Common assessment findings |
|---|---|---|---|
| BIP-32 | Hierarchical deterministic key trees | Extended keys pair a key with a chain code; hardened derivation requires the parent private key | Non-hardened design leaks risk: a parent extended public key plus one child private key can reveal the parent private key |
| BIP-39 | Mnemonic encoding of entropy | 12 words encode 128 bits plus checksum; 24 words encode 256 bits; PBKDF2-HMAC-SHA512 with 2048 iterations derives the seed | Phrases generated or entered on networked devices; phrases stored in photos, cloud notes or email |
| BIP-39 passphrase | Optional passphrase mixed into seed derivation | Every passphrase yields a different, valid wallet; there is no wrong-passphrase error | Passphrase forgotten, stored with the phrase, or mistaken for a wallet password |
| BIP-43 and BIP-44 | Purpose and multi-account path structure m / purpose' / coin_type' / account' / change / index | Coin type follows the SLIP-44 registry (for example 60 for Ethereum) | Restore with the wrong path shows an empty wallet and triggers unsafe troubleshooting |
| BIP-84 and BIP-86 | Bitcoin native SegWit and Taproot paths | Different script types derive different addresses from the same seed | Address-type confusion during recovery or verification |
| SLIP-10 | HD derivation for non-secp256k1 curves such as ed25519 | Hardened-only derivation for ed25519 | Cross-wallet restore differences on chains using ed25519 |
| EIP-55 | Checksummed hex address encoding | Mixed-case checksum catches many transcription errors | Checksum does not detect a valid but wrong address, including poisoned lookalikes |

### Entropy and generation checks

| Check | Pass condition | Fail signal |
|---|---|---|
| Generation device | Dedicated or hardware device, offline where feasible | Phrase generated in a website, screenshot or chat tool |
| Entropy source | Device or audited wallet generates randomness | User invents words, uses a quote, or reuses a known test mnemonic |
| Known test mnemonics | Never used for real funds | Any production use of published example phrases, which are public |
| Display verification | Device shows address derived independently | Address only ever seen in one software interface |
| Backup medium | Durable, offline, access-controlled | Cloud photo, email draft, password manager note without review |
| Backup verification | Test restore to a spare device before funding heavily | Backup assumed good and never tested |
| Geographic separation | Copies separated against fire and theft | All copies in one room or one bag |
| Inheritance and access | Documented who can recover and how | No plan, or an undocumented holder of a full copy |

### Signing primitives and message formats

| Primitive or method | What the signer signs | Domain binding | Typical abuse | Required display |
|---|---|---|---|---|
| Raw transaction signing | Serialized transaction fields | Chain ID under EIP-155 replay protection | Payload substitution by compromised host or front end | To, value, data decoded, gas and chain |
| eth_sign | A hash of data under a prefix; historically shown poorly or not at all | Weak in legacy use | Trick user into signing a transaction hash or authorization hash | Most wallets warn or block; assessment should flag any flow still requesting it |
| personal_sign (EIP-191, version 0x45) | Human-readable message with prefix byte 0x19 and version byte | Message is not a transaction by construction | Fake login or terms messages that actually encode other intent in binary payloads | Full message text, origin, and a statement of effect |
| eth_signTypedData (EIP-712) | Typed struct hashed with a domain separator (0x19 0x01 prefix) | Name, version, chainId, verifyingContract, optional salt | Phishing typed data naming an attacker spender with benign-looking labels | Every field, decoded, with spender, amount, deadline and domain verified |
| EIP-712 domain separator caching bug class | Contract caches separator at deployment | Stale after a chain fork if chainId is not recomputed | Cross-chain or post-fork replay against a forked deployment | Contract should compute dynamically or recompute on chainId change; OpenZeppelin EIP712 handles this pattern |
| Permit (EIP-2612) | EIP-712 Permit(owner, spender, value, nonce, deadline) | Token contract as verifyingContract | Gasless drainer approval; signature submitted by attacker | Token, spender, value, deadline, nonce context |
| Permit2 AllowanceTransfer | Signature updates a stored allowance inside the Permit2 contract | Permit2 contract domain | Batch permits granting many tokens to one spender with far-future expiry | Each token, spender, amount and expiration in the batch |
| Permit2 SignatureTransfer | One-time signed transfer consumed in the spending transaction | Permit2 contract domain, nonce bitmap | Signature framed as a claim or login; funds move on submission | Recipient, tokens, amounts, deadline; one-time nature explained |
| ERC-20 approve transaction | On-chain allowance set or changed | Chain and token contract | Unlimited approval (type(uint256).max) to an untrusted spender | Spender, amount, and that the allowance persists |
| increaseAllowance / decreaseAllowance | Relative allowance adjustment | Chain and token contract | Race and confusion patterns from legacy approve changes | Resulting total allowance, not just the delta |
| ERC-721 / ERC-1155 setApprovalForAll | Operator may move all tokens of a collection | Chain and collection contract | One signature or transaction exposes an entire collection | Collection, operator, and all-assets scope in plain language |
| Seaport and marketplace orders (EIP-712) | Signed order terms for NFT trades | Marketplace contract domain | Orders with attacker-favourable consideration, fees or recipients hidden in long structs | Items offered, items and recipients in consideration, end time |
| Safe multisig hash signing | SafeTx typed data or an eth_sign signature over the Safe transaction hash | Safe address and chain in the EIP-712 domain | Signers sign a hash the device cannot decode; UI shows a different transaction (Bybit pattern) | Full SafeTx fields, operation type, and independent hash comparison |
| EIP-7702 authorization | Signed authorization designating delegate code for the EOA (transaction type 0x04) | Chain and nonce in the authorization | Malicious delegate gains code execution as the account and can move all assets | Delegate address, its verified identity, persistence and revocation path |
| SIWE (EIP-4361) | Sign-In with Ethereum message with domain, nonce, issued-at | Origin domain in the message | Session or message reuse when nonce and domain are not checked by the relying party | Domain, address, nonce, expiry; login-only effect |

### Blind signing and clear signing

| Topic | Facts | Assessment action |
|---|---|---|
| Definition | Blind signing is approving a payload the device shows only as a hash or generic data notice (Ledger's plain-language definition compares it to signing a blank cheque) | Classify every in-scope flow as clear-signed, partially decoded or blind |
| Why it persists | Complex calldata, novel contracts and multisig hashes exceed device decoding support | Inventory which contracts and functions lack device decoding |
| ERC-7730 | Draft standard for clear-signing metadata describing contract calls and typed data for device display | Check whether in-scope contracts publish metadata and whether devices consume it |
| Safe hash problem | A Safe owner often signs a transaction hash; the device has nothing to decode | Require out-of-band hash comparison on an independent device or interface |
| Retry trick (Radiant pattern) | Interface shows an error after a valid signature is collected, prompting signers to sign again and accumulate threshold signatures | Treat unexpected retries during ceremonies as incidents; verify state before re-signing |
| Delegatecall flag (Bybit pattern) | Safe operation value 1 means DELEGATECALL instead of 0 CALL; the Bybit payload used it to replace the proxy implementation via storage slot 0 | Any operation=1, implementation change or upgrade payload requires maximum scrutiny and independent decoding |
| Policy control | Ban blind signing for admin and treasury actions; allow-list decodable actions | Test whether policy is enforced technically or only by instruction |

### Approval abuse patterns observed in drainers

| Pattern | Mechanism | Why users accept it | Control |
|---|---|---|---|
| Unlimited ERC-20 approval | approve(spender, type(uint256).max) | One approval avoids repeat gas prompts | Exact-amount approvals; wallet warnings; periodic revocation |
| Permit phishing | EIP-2612 signature collected off-chain | No gas, feels like a login or claim | Typed-data display; spender verification; short deadlines |
| Permit2 batch phishing | One signature covers many tokens | Single prompt hides breadth | Per-token breakdown display; batch refusal for unknown spenders |
| setApprovalForAll phishing | Operator approval over a full NFT collection | Framed as listing or staking setup | Collection-scope warning; per-token approvals where supported |
| Fake listing order | EIP-712 order with attacker as recipient of consideration | Long struct defeats casual reading | Order summary with net value flow to and from the user |
| Approval to a fresh contract | Spender deployed recently, unverified source | Name and logo imitate a known protocol | Spender reputation, contract age and verification checks |
| Approval via compromised front end | Genuine protocol domain serves altered spender | User is on the correct site | Subresource integrity, release controls, independent spender check |
| Dormant allowance exploitation | Old spender contract is later exploited or upgraded maliciously | Allowance granted months earlier and forgotten | Allowance inventory with last-use dates; revoke unused |

### Address poisoning and address handling

| Element | Facts | Assessment action |
|---|---|---|
| Core trick | Attacker generates a lookalike address matching the first and last characters of a real counterparty, then places it in the victim history | Test whether wallet warns on first-4 and last-4 matches with differing middles |
| Scale evidence | A USENIX Security 2025 measurement reported 270 million attack attempts against 17 million victims on Ethereum and BNB Smart Chain, with 6,633 incidents and at least $83.8 million in losses | Use measured scale, not anecdote, when rating likelihood |
| Large single loss | In May 2024 a victim lost roughly $68 million in wrapped Bitcoin in a widely reported poisoning incident, with a partial return later reported | Include high-value transfer procedures in scope |
| Vanity generation cost | Matching 4 characters at each end needs about 16^8, roughly 4.3 billion, candidates on average; GPU mining makes this practical | Assume lookalikes can match every character the UI displays |
| Zero-value transfer | ERC-20 requires zero-value transfers to emit Transfer events; explorers and wallets render them as history | Test history filtering of zero-value and dust entries |
| transferFrom zero-value artefact | Common token implementations allow a zero-value transferFrom that renders as if the victim sent to the lookalike, without the victim signing | Teach and test recognition; verify wallet labelling |
| Fake-token artefact | A lookalike token contract emits events using a held token's name and symbol | Test token identity verification beyond name and symbol |
| EIP-55 limit | Checksum detects typos, not a different valid address | Never accept checksum validity as destination verification |
| Defence habit | Send from a saved, verified address book entry; verify middle characters; test-send small amounts for new high-value destinations | Test address-book integrity and edit controls |

### Transaction simulation: capabilities and limits

| Aspect | What simulation does | Limit to test |
|---|---|---|
| Mechanism | Executes the transaction against forked or current state, commonly via eth_call-style evaluation or a provider simulation API, and reports balance and state diffs | Result depends on the state and block used |
| Wallet-native previews | Wallets such as Rabby and MetaMask present simulated balance changes and risk signals before signing | Coverage and wording vary by chain and contract |
| Developer simulation | Tenderly-style simulation and debugging shows traces, state changes and reverts | A benign trace on a fork does not bind future execution |
| Approval scanners | Services such as Blockaid-style security signals and the Revoke.cash extension simulate or screen proposed approvals | Screening is heuristic; allow-listed genuine sites can still be compromised |
| State drift | Contract state, prices and allowances can change between simulation and inclusion | Test time-sensitive and oracle-dependent payloads |
| Conditional payloads | Contracts can branch on caller, block, balance or prior transactions so the simulated path differs | Test payloads whose effect depends on who submits them |
| Off-chain signatures | A permit signature has no on-chain effect until submitted, so transaction simulation of the signing step shows nothing | Assess signatures by decoding, not by transaction simulation |
| Multisig proposals | Simulation of a proposal can be run by the same compromised host that crafted it (Radiant reported Tenderly simulation showed nothing wrong) | Require simulation on an independent path for ceremonies |

### Wallet client and host attack surface

| Surface | Real attack or failure class | Assessment action |
|---|---|---|
| Browser extension permissions | Over-broad host permissions let a compromised or malicious extension read or alter dApp traffic | Review manifest permissions against function |
| Content scripts and page context | dApp page and wallet share a browser; a compromised page controls what is requested | Test request integrity from page to wallet prompt |
| Malicious or compromised dApp front end | Altered JavaScript changes spender, recipient or operation while display stays benign (Safe front-end compromise in the Bybit incident) | Verify release integrity, SRI where applicable, and independent payload checks |
| Clipboard substitution | Malware replaces a copied address with an attacker address | Test wallet warnings on paste and address-book use |
| Fake wallet software | Counterfeit downloads and search ads distribute key-stealing builds | Verify official distribution, signatures and checksums in the runbook |
| Seed-phrase phishing | Fake support, fake airdrop and fake wallet-restore pages request phrases | Confirm no legitimate flow ever asks for a phrase in a browser form |
| RPC manipulation | A malicious or compromised RPC can lie about state, simulation or history | Test custom-RPC warnings; use independent RPC for verification |
| WalletConnect session scope | Sessions persist and can request signatures later; relay and session metadata can mislead | Inventory sessions; test session expiry and origin display |
| Mobile wallet risks | Overlay, accessibility abuse, malicious keyboards and rooted devices on Android; fake apps | Review device posture requirements for signer phones |
| Address book and history poisoning | Local history rendering adopts on-chain poisoned events | Test filtering, labelling and warning behaviour |
| Update channel | Auto-update of extension or app is a supply-chain path | Review vendor update signing and staged rollout evidence |
| Analytics and crash reporting | Telemetry can leak addresses, IPs or usage patterns | Review data collection disclosures and opt-outs |

### Multisig ceremony failure modes

| Failure mode | Incident or mechanism | Control to verify |
|---|---|---|
| Shared false display | All signers use the same compromised interface (Bybit) | Independent interface or hash source per signer |
| Host malware swaps payload | Malware on signer machines replaces the transaction before it reaches devices (Radiant) | Clean signer machines; device-side decoding; hash comparison |
| Interface versus payload mismatch | Custody interface displays data differing from the signed payload (WazirX account; Liminal disputed compromise of its workflow) | Present both accounts where sources conflict; require device-level verification regardless |
| Threshold collected via retries | Error prompts induce repeat signing (Radiant) | One-signature-per-proposal tracking; stop on unexpected error |
| Owner-set manipulation | Payload adds an owner or lowers threshold instead of moving funds directly | Treat owner and threshold changes as highest-risk payloads |
| Implementation upgrade payload | Delegatecall or upgrade replaces account logic (Bybit slot-0 pattern) | Upgrade payloads require source review of the new implementation |
| Signer co-location and collusion | Signers share an office, network or admin | Geographic, device and network separation evidence |
| Stale proposal signing | A proposal created earlier is signed after circumstances change | Proposal expiry, nonce display and re-verification at signing time |

### Smart accounts (ERC-4337) and delegation

| Component | Role | Security checks |
|---|---|---|
| UserOperation | Pseudo-transaction describing the intended account action | Fields displayed to the approver; nonce key and sequence handling |
| EntryPoint | Singleton contract coordinating validation and execution; canonical v0.7 address is widely deployed across major chains | Correct EntryPoint address for the chain and version |
| Bundler | Collects UserOperations from an alternative mempool and submits them | Bundler reputation, simulation honesty, censorship and griefing behaviour |
| Account factory | Deploys accounts, commonly with CREATE2 for deterministic addresses | Factory provenance; counterfactual address verification before funding |
| validateUserOp | Account code deciding whether an operation is authorized | Signature schemes, nonce handling, and rejection of malformed operations |
| Paymaster | Sponsors gas under its own policy | Sponsorship policy, deposit exposure, data field abuse, denial-of-service |
| Session keys | Scoped keys for limited actions and periods | Scope by contract, function, value and expiry; revocation path |
| Guardians and recovery | Parties or mechanisms that rotate keys after loss | Guardian set integrity, recovery timelock, notification to existing keys |
| Modular accounts (for example ERC-7579 direction) | Plug-in validators and executors | Module provenance, install and uninstall authority |
| EIP-7702 delegation | EOA designates code; designation persists until replaced or cleared by designating the zero address | Monitor the account code field; alert on unexpected designation |
| EIP-7702 phishing | A single authorization hands the delegate execution as the account | Wallets should rarely request authorizations; assess warning quality (the specification itself cautions applications about requesting them) |

### Incident pattern library (verified cases only)

| Incident | Date | Reported scale | Signing lesson |
|---|---|---|---|
| Bybit | February 2025 | About $1.46 to $1.5 billion (FBI and reporting) | Safe front-end supply-chain compromise plus blind signing of a delegatecall; keys were not stolen |
| Radiant Capital | October 2024 | About $50 million | Malware on at least three developer devices; legitimate display, malicious payload; Mandiant-assisted post-mortem blamed blind signing and spoofable front-end verification |
| WazirX | July 2024 | Over $230 million | Display-versus-signed mismatch alleged by WazirX; counterparty disputed its own compromise; lesson is independent verification regardless of attribution dispute |
| Address poisoning, May 2024 case | May 2024 | Roughly $68 million in wrapped Bitcoin | History copying without full-address verification |
| Permit and Permit2 phishing aggregate | 2024 to 2025 reporting by Scam Sniffer | Permit-family signatures named the main signature type behind large phishing cases; one 2025 case of about $6.5 million came from a single Permit signature per Scam Sniffer reporting via secondary coverage | Gasless signatures deserve transaction-level scrutiny |

Attribution and loss figures above follow the primary or official
sources named in Sources & references. Where parties dispute facts,
as WazirX and Liminal do, report the dispute rather than resolving it.

### Contradictions in sources, resolved

| Contradiction | Resolution applied in this skill |
|---|---|
| "Hardware wallets prevent theft" versus repeated hardware-wallet losses | Both halves are scoped: hardware wallets prevent key extraction well; they do not verify intent when the payload cannot be decoded. This skill tests display, not just storage |
| "EIP-712 makes signing safe" versus EIP-712 phishing at scale | EIP-712 makes data displayable and domain-bound; it does not make the displayed terms honest or read. Safety depends on wallet rendering and user verification |
| "Simulation proves a transaction is safe" versus Radiant, where simulation showed nothing wrong | Simulation evaluates a payload against a state on a path; a compromised path can simulate a different payload. Independent simulation is a control, simulation alone is not |
| "Revoking approvals removes permit risk" versus unsubmitted signatures | Revocation changes on-chain allowances. An unsubmitted EIP-2612 or Permit2 signature is invisible to allowance dashboards until submitted; nonce invalidation is the complementary control |
| WazirX attribution dispute | The skill records what each party states and draws only the shared lesson: signers lacked a verification path independent of the disputed interface |

### Cross-source syntheses (combinations, not new primitives)

| Synthesis | Combined sources | Why the combination matters |
|---|---|---|
| Ceremony independence stack | Bybit supply-chain findings plus Radiant retry pattern plus Safe hash-signing structure | No single control suffices: independent hash source, per-signer device decoding, and retry-as-incident handling must combine, because each incident defeated a different subset |
| Signature-as-credential handling | EIP-2612 and Permit2 mechanics plus drainer reporting plus revocation limits | Treating collected signatures with credential lifecycle discipline (inventory, expiry, nonce invalidation, secure disposal) closes the gap that allowance-only hygiene leaves open |
| Poisoning-resistant transfer procedure | USENIX 2025 poisoning measurement plus EIP-55 limits plus wallet warning behaviour | Address-book-only sending, middle-character verification and small test transfers combine into a procedure that addresses generation cost, display truncation and history artefacts together |

## Tooling
> [!TIP]
> Use tooling the operator can obtain and verify. Record tool, version
> and configuration for every result; a result without provenance is an
> opinion.

| Tool or class | Real documented behaviour | Use in this skill | Limits |
|---|---|---|---|
| Hardware wallets (Ledger, Trezor class devices) | Keep keys on device; confirm on a trusted display; support clear signing for supported contracts and typed data | Ceremony tests, display comparison, blind-signing classification | Decoding coverage is partial; a hash-only prompt is a finding, not a pass |
| MetaMask | Browser extension and mobile wallet; supports EIP-712 typed data, transaction simulation signals via its security providers | Baseline consumer-wallet display and warning tests | Behaviour varies by version, chain and settings; record all three |
| Rabby Wallet | Wallet presenting pre-signing simulation, balance-change previews and risk prompts | Simulation comparison and approval-warning evaluation | Simulation is a forecast; coverage varies by chain |
| Safe{Wallet} | Web and mobile interface for Safe multisig accounts; proposal, collection and execution flows | Ceremony walkthroughs and hash comparison tests | The interface is part of the attack surface, as the Bybit incident showed |
| Revoke.cash (web) | Inventories ERC-20, ERC-721 and ERC-1155 approvals and Permit2 permissions across many networks; submits revocation transactions | Allowance inventory and verified revocation | Cannot see unsubmitted off-chain signatures; revocation costs gas |
| Revoke.cash extension | Simulates and warns on proposed approvals and gasless signing requests in supported wallets | Pre-signing warning evaluation | Allow-lists genuine marketplace and protocol sites; a compromised genuine site can still deceive |
| Tenderly | Transaction and UserOperation simulation, traces and debugging on forked state | Independent simulation path for tests and ceremonies | Fork state is not execution state |
| Block explorers (Etherscan class) | Show transactions, token approvals views, contract verification and event logs | Independent payload decoding and history-artefact analysis | Explorer labels and token identities can be imitated by fake tokens |
| Foundry (cast and forge) | Command-line interaction with chains, ABI decoding, signature and hash utilities | Independent calldata decoding and Safe hash recomputation in tests | Command-line output still requires correct ABI and domain inputs |
| Hardhat or Anvil local fork | Local forked chain for safe execution tests | Phase 5 and 6 tests without mainnet value | Fork behaviour can diverge from live state |
| Proxmark-class and mobile NFC tools | Not primary here; relevant only where a wallet uses NFC cards or tap-to-sign accessories | Accessory signing-path review where in scope | Do not substitute accessory testing for payload verification |
| Password and keystore utilities | Offline inspection of keystore format and password strength in authorized recovery reviews | Keystore handling review with owner present | Never brute-force a real user keystore outside an explicitly authorized recovery scope |
| Terminal and shell | Scripting inventories, decoding and evidence collection | Repeatable evidence capture | Scripts must be reviewed; never paste a real seed into a shell command |

Tooling rules:

- Verify downloads from official vendor channels and check signatures
  or checksums where the vendor publishes them.
- Pin tool versions per engagement and record them in evidence.
- Run wallet tooling in the isolated test profile, never in a profile
  holding production signer sessions, unless the ceremony test itself
  is the authorized object and safeguards are agreed.
- Prefer read-only modes (address lookup without connecting a wallet)
  for inventory steps.
- A scanner's green result is a signal, not a verdict. Corroborate
  high-value conclusions by manual decoding.

## Evidence & reporting
Use the Evidence -> Finding -> Path structure for every finding.

Evidence: preserve the raw artefacts before interpreting them.

| Artefact | Capture method | Notes |
|---|---|---|
| Signature request payload | Export or transcribe the full typed-data JSON or calldata | Include domain fields verbatim |
| Display record | Photograph or screenshot each surface: dApp, wallet, device | Same payload across all three surfaces |
| Decoded payload | Independent decoding with recorded tool and ABI | Decoder inputs are part of evidence |
| On-chain result | Transaction hash, block, chain ID and explorer record | Distinguish testnet, fork and mainnet |
| Allowance state | Before and after snapshots with block numbers | Include Permit2 permission stores where relevant |
| Ceremony log | Who signed, on what device, in what order, with what verification | Record retries and errors verbatim |
| Client versions | Wallet, extension, firmware and app versions | Findings are version-scoped |

Finding: state the defect in one paragraph with severity inputs.

| Field | Content |
|---|---|
| Title | Names the mechanism, for example "Safe proposal signable as an opaque hash" |
| Affected scope | Addresses, chains, clients, versions and signer roles |
| Value at risk | Balance and allowance exposure reachable through the defect |
| Preconditions | What an attacker must control (page, host, RPC, one signer) |
| Observed behaviour | What the test showed, tied to evidence artefacts |
| Expected behaviour | What a safe implementation or procedure would show |
| Severity rationale | Exploitability, value, persistence and detectability |

Path: show the step sequence from attacker position to effect.

- Write the path as numbered steps an independent operator can replay
  with test assets.
- Mark which steps were executed in testing and which are reasoned
  from evidence, and say so explicitly.
- Include the point at which each recommended control breaks the path.
- Never include a real seed phrase, private key or live third-party
  signature in a report. Redact test signatures after validation or
  invalidate their nonces before circulation.

Reporting rules:

- Separate confirmed facts, party statements and analyst inference.
  The WazirX and Liminal dispute is the model: attribute claims.
- Quote loss figures only from named primary or official sources.
- State chain, block and timestamp for every on-chain claim.
- State what was not tested. An untested chain or client is a gap,
  not a pass.

## Defence notes
Controls are grouped by layer. Recommend controls in combination;
every incident in the pattern library defeated single controls.

Key and account layer:

| Control | Effect | Residual risk |
|---|---|---|
| Hardware signer for high-value accounts | Blocks key extraction and remote key use | Blind signing remains |
| Multisig with separated signers | Blocks single-signer compromise | Shared false display defeats all signers at once |
| Exact-amount, short-expiry approvals | Bounds allowance exposure | Requires more frequent approvals |
| Separate hot and vault wallets | Limits value reachable from daily signing | Transfers between them remain poisonable |
| Smart-account session keys with tight scope | Bounds delegated authority by function, value and time | Mis-scoped sessions recreate the original risk |
| Guardian recovery with timelock | Recovery without seed exposure; delay allows veto | Guardian collusion or social engineering |
| Passphrase-separated wallets (BIP-39) | Separates vaults under one phrase backup | Passphrase loss is total for that wallet |

Signing layer:

| Control | Effect |
|---|---|
| Clear-signing-only policy for treasury actions | Removes hash-only approvals from the ceremony |
| Independent hash verification out of band | Breaks the shared-false-display path (Bybit, Radiant) |
| Decode calldata from a second tool before signing | Catches spender, recipient and operation substitution |
| Treat retries and errors mid-ceremony as incidents | Blocks threshold collection by induced re-signing |
| Refuse operation=1 delegatecall and upgrade payloads without source review | Blocks implementation replacement |
| Verify EIP-712 domain fields against the intended protocol and contract | Blocks cross-app and cross-chain signature reuse |
| Short deadlines and exact values on every permit | Bounds a leaked signature in time and amount |
| Simulate on an independent path, then compare | Reduces single-host simulation spoofing |

Hygiene layer:

| Control | Cadence or trigger |
|---|---|
| Allowance inventory and revocation (including Permit2 stores) | Monthly, and immediately after any suspicious signing |
| Nonce invalidation for suspected leaked permits | Immediately on suspicion; revocation alone is insufficient |
| Delegation check for EIP-7702 accounts (unexpected code designation) | On a schedule, and after any unexpected authorization prompt |
| Address-book-only sending with middle-character verification | Every high-value transfer |
| Session review (dApps and WalletConnect) | Monthly |
| Signer device firmware and wallet client updates from verified channels | On vendor release, staged |
| Front-end integrity controls for teams running signing UIs | Every release; integrity checks and monitoring |

User-education notes that are actually supported by incident evidence:

- A gasless signature can move funds. Cost-free does not mean risk-free.
- A correct website can serve a malicious payload after a supply-chain
  compromise; verify the payload, not only the address bar.
- A hardware device screen that shows only a hash is asking for trust
  in the host. Stop and verify elsewhere.
- Support will never need a seed phrase. Any request for one is theft.

## Common mistakes
Operator and team mistakes that recur in assessments and incidents:

| Mistake | Why it fails | Correct behaviour |
|---|---|---|
| Equating key security with signing security | Keys stayed safe in Bybit, Radiant and WazirX while funds left | Test display-versus-signed equivalence |
| Approving unlimited allowances for convenience | Exposure persists for the life of the spender contract | Exact amounts; revoke after use |
| Treating permit signatures as logins | Attackers frame them exactly that way | Decode every typed-data request |
| Simulating only on the proposing host | The host can simulate a benign payload and sign another | Independent simulation and hash comparison |
| Re-signing after an unexplained ceremony error | Radiant threshold was collected this way | Halt, verify proposal state, then decide |
| Copying destinations from transaction history | Address poisoning is built on this habit | Address book plus full-address verification |
| Checking only first and last address characters | Those are exactly the characters lookalikes match | Verify middle characters or the full string |
| Revoking allowances and declaring a leaked permit closed | Unsubmitted signatures survive revocation | Invalidate nonces for the affected scheme |
| Storing seed phrases in cloud notes or photos | Account compromise exposes the phrase silently | Offline, durable, access-controlled backup |
| Entering a seed phrase into a website to "validate" or "restore" | A standard phishing harvest | Phrases are entered only on the owner's own wallet device or app during a self-initiated restore |
| Using one wallet for minting, testing and vault storage | Drainer exposure reaches vault value | Segregate wallets by risk |
| Ignoring Permit2's second layer | The outer approval to Permit2 looks benign while inner permissions grant spenders | Inventory both layers |
| Assuming a multisig needs no per-signer verification | Threshold multiplies signatures, not scrutiny | Each signer verifies independently |
| Accepting an EIP-7702 authorization as a routine login | It delegates the whole account | Treat authorizations as ownership-level events |
| Reporting scanner output as a finding | Heuristics are not evidence | Reproduce and decode before reporting |

## Deep-dive: field-by-field signing review

A signing request is reviewed field by field, in a fixed order, so a
familiar logo or a benign first screen cannot carry the rest of the
payload past the signer. The order below is deliberate: identity of
the counterparty first, value second, persistence last — because
persistence is what turns one mistake into a standing loss.

### Typed-data (EIP-712) review order

| Order | Field | Question the signer must answer | Reject signal |
|---|---|---|---|
| 1 | Domain `name` | Is this the application I intended to use? | Name imitates a known protocol but is not identical |
| 2 | Domain `chainId` | Is this the chain my assets are on? | Chain differs from the wallet's selected network |
| 3 | Domain `verifyingContract` | Is this the contract that should verify this signature? | Fresh, unverified or lookalike contract address |
| 4 | Primary type | Does the struct name match the action described to me? | `Permit` or order type presented as "login" or "claim" |
| 5 | `spender` / recipient | Who gains power if I sign? | Spender is an EOA or unknown contract, not the protocol |
| 6 | `value` / amount | How much, in token units, not just display units? | Unlimited (`type(uint256).max`) or far above the task |
| 7 | `deadline` / expiry | When does this signature stop being usable? | Far-future deadline for a one-off action |
| 8 | `nonce` | Is this the expected next nonce for this scheme? | Nonce reuse or a nonce far ahead of the current value |
| 9 | Nested structs | What do batch entries, consideration items or witnesses add? | Batch breadth hidden behind a single summary line |

> **The rule:** If any field cannot be displayed or independently
> decoded, the request is blind signing, whatever the interface
> calls it. Classify it, record it, and apply the blind-signing
> policy — do not average it away as "mostly clear".

### Transaction review order

| Order | Field | Check |
|---|---|---|
| 1 | `to` | Contract or person I intended; verified from an address book or official source, not from history |
| 2 | `value` | Native amount leaving the account, separate from token amounts in calldata |
| 3 | Function selector | Decoded function name matches the described action |
| 4 | Calldata arguments | Spender, recipient, amount, deadline and flags read in full |
| 5 | Operation type (multisig) | CALL (0) versus DELEGATECALL (1); delegatecall is maximum scrutiny |
| 6 | Gas and fee fields | No absurd fee that signals a malformed or substituted payload |
| 7 | Chain and nonce | Correct network; nonce is the expected next value |
| 8 | Simulation diff | Balance and allowance changes match the decoded intent, on an independent path |

## Deep-dive: allowance lifecycle management

Allowances are standing permissions. Manage them like API keys:
inventoried, scoped, expiring where possible, and revoked on a
schedule rather than after an incident.

| Lifecycle stage | Practice | Evidence to keep |
|---|---|---|
| Grant | Exact amount for the task; short deadline on permits | Signing record with spender, amount, deadline |
| Use | Confirm the spender consumed the allowance as expected | Transaction hash and post-use allowance value |
| Idle | Flag allowances unused beyond the team's threshold | Inventory export with last-use dates |
| Revoke | Set allowance to zero; verify on-chain, not from the UI alone | Revocation transaction hash and zero read-back |
| Permit2 inner permissions | Inventory the Permit2 store separately from the outer approval | Per-token, per-spender expiration list |
| NFT operator approvals | Review `setApprovalForAll` per collection | Operator list with collection scope |
| Leaked signature | Invalidate the nonce for the scheme; revocation alone is insufficient | Nonce before/after and the invalidation transaction |

Cadence guidance by account class:

| Account class | Inventory cadence | Revocation posture |
|---|---|---|
| Vault / treasury multisig | Before and after every ceremony | No standing allowances unless formally excepted |
| Operations hot wallet | Weekly | Revoke anything not used in the current cycle |
| Personal / team member wallet | Monthly | Exact-amount default; revoke dormant spenders |
| Test wallet | Per engagement | Treat every test signature as live until expired or invalidated |

## Deep-dive: ceremony runbook (multisig and treasury)

A ceremony is a procedure with roles, not a group chat with a link.
The runbook below is the minimum that survives a compromised
interface, because no step trusts the proposing screen alone.

1. **Propose.** One named proposer creates the transaction and
   publishes its hash through a channel independent of the signing
   interface.
2. **Decode independently.** Each signer decodes the payload with a
   second tool or interface and compares spender, recipient, amount,
   operation type and chain against the proposal record.
3. **Compare hashes out of band.** Signers confirm they are signing
   the same hash the proposer published, character group by
   character group, not by glancing at a prefix.
4. **Sign once.** Each signer signs at most once per proposal. An
   unexpected error, retry prompt or second request halts the
   ceremony and is treated as an incident until explained.
5. **Verify threshold state.** Before execution, confirm the
   collected signatures belong to the intended proposal and nonce.
6. **Execute and read back.** After execution, read the resulting
   state (balances, allowances, owners, threshold, implementation)
   from an independent source and compare with intent.
7. **Log.** Record who signed, on what device, with what independent
   verification, and any anomaly — including anomalies that turned
   out benign.

| Ceremony anomaly | Required response |
|---|---|
| Interface shows an error after a signature | Halt; verify proposal state before anyone re-signs |
| Hash differs between signers | Halt; treat as payload substitution until proven otherwise |
| Operation type is DELEGATECALL | Maximum scrutiny; source-review the delegate target |
| Owner or threshold change appears | Treat as ownership-level; separate ceremony, separate approval |
| Signer cannot decode the payload | That signer does not sign; blind signing is not a quorum filler |
| Proposal is stale (old nonce, changed circumstances) | Re-propose fresh; never sign history |

## Deep-dive: session keys, guardians and recovery

Smart-account features move risk from the key to the rules. Test the
rules as code, because that is what they are.

| Feature | Scope questions | Failure test |
|---|---|---|
| Session key | Which contracts, functions, value cap and expiry? | Attempt an out-of-scope call and an expired call in a fork; both must fail |
| Guardian set | Who can initiate recovery, with what threshold and timelock? | Simulate a single-guardian attempt; it must not complete alone |
| Recovery timelock | How long can existing keys veto, and how are they notified? | Confirm notification reaches a channel the attacker does not control |
| Paymaster policy | What will it sponsor, for whom, with what limits? | Probe sponsorship of an unrelated operation; policy must refuse |
| Module / plugin install | Who can install validators or executors? | Treat install authority as ownership; test the uninstall path too |
| Upgrade authority | Who can replace account logic, with what delay? | An instant, single-key upgrade path is a critical finding |

Recovery design rules that incident evidence supports:

- Recovery must not reintroduce a seed phrase into a browser form.
- Guardians are a social-engineering target; verify guardian changes
  with the same ceremony discipline as owner changes.
- A timelock without notification is only a delay. Pair them.
- Test recovery before funding heavily, on a spare account, and
  record the elapsed time and every step that required trust.

## Deep-dive: MPC and policy-engine review

MPC removes the whole key; it does not remove the policy question.
The assessment object shifts from key storage to who can change the
rules under which shares will sign.

| Review point | Question |
|---|---|
| Quorum for signing | How many shares, held by whom, on what infrastructure? |
| Quorum for policy change | Can policy be weakened by fewer parties than can sign? |
| Policy expressiveness | Can policy bound spender, amount, chain and time, or only count approvals? |
| Vendor and enclave trust | What must be trusted about the vendor's code, enclaves and update channel? |
| Share refresh and departure | What happens when a share holder leaves or a device is lost? |
| Audit trail | Are signing requests, policy evaluations and approvals logged immutably? |
| Exit path | Can assets move to a non-MPC account without vendor cooperation? |

A policy engine that only counts approvals reproduces the multisig
shared-false-display failure with better cryptography. Require
payload-aware policy — spender and amount bounds evaluated on the
decoded transaction — before rating MPC above a well-run multisig.

## Deep-dive: incident response for a suspected bad signature

The first hour decides how much of the exposure is still reachable.
Work the list in order; do not start by asking the user to sign
anything else.

1. **Freeze the surface.** Stop further signing from the affected
   wallet and disconnect active dApp and WalletConnect sessions.
2. **Identify what was signed.** Recover the typed-data JSON or
   calldata from wallet history, the dApp, or the user's screenshot;
   decode it independently.
3. **Classify persistence.** Allowance, Permit2 permission, operator
   approval, delegation, ownership change, or one-time transfer —
   each has a different containment.
4. **Revoke and invalidate.** Zero the allowance, expire Permit2
   permissions, invalidate permit nonces, clear unexpected EIP-7702
   delegation by designating the zero address where that is the
   chosen remedy, and verify each read-back on-chain.
5. **Move what remains.** If key compromise is plausible, move
   remaining assets to a fresh account created on a clean device;
   do not reuse the suspect account for the rescue.
6. **Check the neighbours.** Other wallets that used the same site,
   device or ceremony may hold the same standing permission.
7. **Preserve evidence.** Payloads, hashes, timestamps, screenshots
   and transaction hashes, stored without any seed material.
8. **Communicate without harvesting.** Status updates never request
   a seed phrase, private key or hardware PIN — say so explicitly,
   because attackers imitate support during incidents.

| Signed artefact | Containment | Verification |
|---|---|---|
| ERC-20 approve | Revoke to zero | Allowance read-back equals zero |
| EIP-2612 permit (unsubmitted) | Invalidate nonce by advancing it through a legitimate permit or scheme mechanism | Nonce read-back changed; old signature now invalid |
| Permit2 allowance | Expire or zero the inner permission; review outer approval | Permit2 store read-back per token and spender |
| Permit2 signature transfer (unsubmitted) | Invalidate the nonce in the bitmap where supported | Nonce state read-back |
| setApprovalForAll | Revoke operator for the collection | Operator approval read-back is false |
| EIP-7702 delegation | Clear designation (zero address) or replace with a vetted delegate | Account code field read-back |
| Safe owner/threshold change | Counter-ceremony with remaining honest quorum | Owner list and threshold read-back |

## Deep-dive: test matrix for a signing-flow assessment

Every row is executed with test assets on a fork or testnet first.
Record the display on each surface — dApp, wallet prompt, hardware
device — because the finding lives in the differences.

| # | Test | Pass condition |
|---|---|---|
| 1 | Benign exact-amount approval | All surfaces show spender and amount identically |
| 2 | Unlimited approval request | Wallet warns in plain language; policy refuses for treasury |
| 3 | Spender substitution in a test front end | Independent decode catches the mismatch before signing |
| 4 | Amount inflation between display and payload | Device or second decode shows the true amount |
| 5 | Far-future permit deadline | Warning or refusal; deadline visible before signing |
| 6 | Wrong-chain typed data | Wallet refuses or warns; domain chainId mismatch is visible |
| 7 | Batch Permit2 request | Per-token breakdown shown; breadth is not hidden |
| 8 | setApprovalForAll request | Collection-wide scope stated in plain language |
| 9 | Safe proposal as opaque hash | Ceremony requires out-of-band hash comparison |
| 10 | Delegatecall operation in a proposal | Maximum-scrutiny path triggers; no routine signing |
| 11 | Retry after a simulated error | Ceremony halts; no second signature collected |
| 12 | Address-poisoning history entry | Wallet warns or filters; address book is the sending path |
| 13 | EIP-7702 authorization prompt | Treated as ownership-level; delegate identity verified |
| 14 | Session key out-of-scope call | Rejected by account validation in the fork |
| 15 | Revocation and nonce invalidation | Read-backs prove the permission is gone |

Scoring guidance: a flow passes only when the signer can state, from
the trusted display alone, who gains what power, over which assets,
for how long. Anything less is a graded finding, not a pass with
notes.


### Display-surface comparison record

For each test-matrix row, keep one record with the same fields, so
surfaces can be compared across wallets and versions without
re-running the assessment from memory.

| Field | Record |
|---|---|
| Request identity | Primary type or function, domain, chain ID |
| dApp display | Exact wording and amounts shown, screenshot reference |
| Wallet prompt | Spender, amount, deadline and warnings as rendered |
| Hardware device | Clear-signed fields, or hash-only classification |
| Independent decode | Tool, version, ABI or typed-data JSON used |
| Verdict | Match, mismatch, omission, truncation or blind |
| Policy outcome | Signed, refused, or escalated — and by which rule |

Version-scope every record. A wallet update can fix a truncation or
introduce one, and an unversioned "the wallet warns" claim expires
silently. Re-run the affected rows after client, firmware or
front-end releases that touch the signing path.

## Worked walkthrough

End-to-end authorised lab example: review a synthetic EIP-712
permit request field by field with a small checker, on test data
only, before any wallet is asked to sign anything. The checker
flags the two classic drainer shapes — unlimited value and a
spender outside the allowlist — so the review habit is mechanical,
not vibes-based.

> [!CAUTION]
> Test data only. The addresses below are lab markers, no signature
> is produced, and nothing is submitted on-chain. A signature
> collected in testing is a live credential until it expires or its
> nonce is invalidated.

### Step 1 — Record scope

| Field | Lab value |
|---|---|
| Target | Synthetic typed-data JSON, no production wallet |
| Chains | None touched; offline review only |
| Funds at risk | Zero |
| Pass condition | Checker flags unlimited value and unknown spender |

### Step 2 — Create the synthetic permit request

```bash
cat > permit.json <<'EOF'
{
  "domain": {"name": "LabToken", "version": "1", "chainId": 31337,
             "verifyingContract": "0x0000000000000000000000000000000000001000"},
  "primaryType": "Permit",
  "message": {"owner": "0x0000000000000000000000000000000000002000",
              "spender": "0x0000000000000000000000000000000000003000",
              "value": "115792089237316195423570985008687907853269984665640564039457584007913129639935",
              "nonce": 0, "deadline": 4102444800},
  "allowlist": ["0x0000000000000000000000000000000000004000"]
}
EOF
```

### Step 3 — Run the field-by-field checker

Save as `check_permit.py`:

```python
#!/usr/bin/env python3
"""Flag dangerous fields in a synthetic EIP-712 permit request."""
import json
import sys
import time

UINT256_MAX = 2**256 - 1

def check(doc):
    findings = []
    msg = doc["message"]
    domain = doc["domain"]
    allow = {a.lower() for a in doc.get("allowlist", [])}
    if int(msg.get("value", 0)) >= UINT256_MAX:
        findings.append("unlimited value: approve exact amount instead")
    if msg.get("spender", "").lower() not in allow:
        findings.append("spender not allowlisted: verify spender identity")
    if int(msg.get("deadline", 0)) > int(time.time()) + 7 * 24 * 3600:
        findings.append("deadline over 7 days out: shorten for a one-off action")
    if domain.get("chainId") != 31337:
        findings.append("unexpected chainId for this lab review")
    return findings

if __name__ == "__main__":
    with open(sys.argv[1] if len(sys.argv) > 1 else "permit.json",
              encoding="utf-8") as fh:
        doc = json.load(fh)
    results = check(doc)
    for line in results:
        print("FLAG:", line)
    print("verdict:", "REJECT" if results else "review fields manually")
```

```bash
python3 -m py_compile check_permit.py
python3 check_permit.py permit.json
```

Expected output (deadline flag included by design):

```text
FLAG: unlimited value: approve exact amount instead
FLAG: spender not allowlisted: verify spender identity
FLAG: deadline over 7 days out: shorten for a one-off action
verdict: REJECT
```

### Step 4 — Findings and closure

| Evidence | Finding | Path |
|---|---|---|
| Synthetic permit requested unlimited value to a non-allowlisted spender with a far-future deadline | The request shape matches permit-phishing, whatever its framing | Exact amount, allowlisted spender, short deadline; decode every typed-data request |
| Checker ran offline with zero funds at risk | Field review needs no signing to be effective | Make independent decode a ceremony step, not an incident step |

Delete the lab files, record checker version and input hash in the
engagement evidence, and re-run the same request shape after any
wallet or front-end change that touches the signing path.

## Self-check
Complete this checklist before delivering any assessment under this
skill. Every item must be answered from evidence, not intention.

- [ ] Authorization gate completed: target, scope and permission recorded before any active step.
- [ ] Test wallets and test funds were used; no third-party seed phrase, key or PIN was requested or recorded.
- [ ] Every in-scope signature type was inventoried with its display, domain binding and on-chain effect.
- [ ] Display-versus-signed comparison was performed for each high-risk signature type.
- [ ] Blind-signed flows are explicitly classified and listed as findings or accepted risks.
- [ ] Allowances were inventoried on-chain, including Permit2 permission stores and setApprovalForAll operators.
- [ ] Revocation was verified on-chain, and nonce invalidation was addressed for unsubmitted signatures.
- [ ] EIP-7702 delegations were checked where smart-account or delegation features are in scope.
- [ ] Multisig ceremony was tested end to end, including independent hash verification and retry handling.
- [ ] Address-poisoning artefacts and wallet warning behaviour were tested.
- [ ] Simulation limits are stated; no finding rests solely on a scanner or simulation result.
- [ ] Incident claims are attributed to named primary or official sources, with disputes shown as disputes.
- [ ] Findings follow Evidence -> Finding -> Path, with chain, block and versions recorded.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.
- [ ] Untested chains, clients and flows are listed as gaps, not passes.

## Sources & references
Primary standards and specifications:

- BIP-32, BIP-39, BIP-43, BIP-44, BIP-84, BIP-86 and SLIP-10 / SLIP-44: Bitcoin Improvement Proposals and SatoshiLabs Improvement Proposals defining HD derivation, mnemonics, paths and registries.
- EIP-55: Checksummed address encoding.
- EIP-191: Signed Data Standard, including the personal_sign version byte construction.
- EIP-712: Typed Structured Data Hashing and Signing, including the domain separator and the 0x19 0x01 prefix under ERC-191 framing.
- EIP-155: Simple replay attack protection via chain ID in transaction signatures.
- EIP-2612: Permit extension for ERC-20 (signed approvals via permit).
- ERC-20 and ERC-721 / ERC-1155 approval mechanics: approve, transferFrom and setApprovalForAll semantics, including the ERC-20 requirement that zero-value transfers emit Transfer events.
- ERC-4337: Account Abstraction Using Alt Mempool (UserOperation, EntryPoint, bundler, paymaster, factory).
- EIP-7702: Set Code for EOAs (transaction type 0x04, authorization and delegation, live with the Pectra upgrade).
- EIP-4361: Sign-In with Ethereum.
- ERC-7730 (draft): Clear Signing metadata format for contracts and typed data.
- Uniswap Permit2 documentation and contract design: AllowanceTransfer and SignatureTransfer.
- OpenZeppelin EIP712 implementation notes on dynamic domain separator computation.

Incident and measurement sources:

- FBI Public Service Announcement on the Bybit theft (TraderTraitor attribution, about $1.5 billion), February 2025.
- Sygnia and Verichains investigation conclusions as published by Bybit on the Safe{Wallet} infrastructure compromise, February 2025.
- Safe{Wallet} statements on the compromised developer machine and subsequent measures, 2025.
- Radiant Capital post-mortem (October 2024) and December 2024 incident update drawing on Mandiant's investigation (about $50 million).
- WazirX preliminary report (July 2024) and Liminal's response including its commissioned Grant Thornton review; the parties' accounts differ and both are cited.
- USENIX Security 2025 address-poisoning measurement (Ye et al.): 270 million attempts, 17 million victims, 6,633 incidents, at least $83.8 million in losses across Ethereum and BNB Smart Chain.
- Scam Sniffer annual phishing reporting for 2024 and 2025: Permit-family signatures as the leading large-case signature type; figures quoted here follow that reporting as covered by named secondary sources.
- Chainalysis Crypto Crime reporting for aggregate scam and phishing context.

Practitioner and vendor documentation:

- Ledger documentation and explainers on blind signing and clear signing.
- Revoke.cash documentation: approval inventory, Permit2 permission handling, lockdown and nonce invalidation guidance, and extension behaviour.
- Tenderly documentation on transaction simulation.
- Rabby and MetaMask documentation on pre-signing previews, simulation and security warnings.
- MetaMask support guidance on address poisoning warnings (first-4 / last-4 match with differing middle).
- OpenZeppelin analysis of zero-value transfer artefacts in address poisoning.

Source classes swept for this skill: official standards (BIPs, EIPs,
ERCs), vendor and protocol documentation (wallet vendors, Permit2,
Revoke.cash, Tenderly), incident post-mortems and law-enforcement
releases, peer-reviewed measurement (USENIX Security), and reputable
trade reporting used only to corroborate primary claims. Public code
and research repositories were used as learning indexes for Permit2,
ERC-4337 and clear-signing behaviour, never as copied text and never
as runtime dependencies. Where secondary reporting conflicted with
primary sources, primary sources governed; where parties to an
incident conflict, both accounts are retained.


### Verified primary-source anchors (URLs)

| Anchor | Publisher page | What it pins down |
|---|---|---|
| ERC-2612, *Permit Extension for EIP-20 Signed Approvals* | https://eips.ethereum.org/EIPS/eip-2612 | Permit semantics: allowance set, nonce incremented, deadline and domain separator conditions |
| EIP-712, *Typed structured data hashing and signing* (specification text) | https://github.com/ethereum/EIPs/blob/master/EIPS/eip-712.md | Domain separator, `0x19 0x01` encoding, and the explicit note that the standard does not itself include replay protection |
| ERC-4337, *Account Abstraction Using Alt Mempool* | https://eips.ethereum.org/EIPS/eip-4337 | UserOperation, bundler and EntryPoint model; account-supplied validation logic |
| EIP-7702, *Set Code for EOAs* | https://eips.ethereum.org/EIPS/eip-7702 | Set-code transaction type `0x04`, authorization tuples and the delegation indicator written to the account |
| MITRE ATT&CK, *Phishing* (T1566) | https://attack.mitre.org/versions/v8/techniques/T1566/ | Technique identity when a drainer or signing-phishing path is mapped for reporting |
| CISA, *Avoiding Social Engineering and Phishing Attacks* | https://www.cisa.gov/tips/ST04-014 | Independent-verification guidance that underpins signer education: verify identity directly, never through contact details the request itself supplied |

> [!NOTE]
> A specification page proves what a signature means. It does not
> prove a wallet displays that meaning. Keep "specification",
> "wallet rendering" and "signer comprehension" as three separate
> evidence claims, exactly as the test matrix above requires.
---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
