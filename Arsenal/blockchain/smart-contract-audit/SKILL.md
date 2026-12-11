---
name: smart-contract-audit
description: Audit EVM smart contracts for reentrancy, access-control, arithmetic, delegatecall, signature and upgradeability flaws using manual review, Slither, Foundry fuzz/invariant tests and fork proof-of-concept tests; use for any authorised Solidity/Vyper contract security review.
---

# Smart Contract Audit

Systematic, evidence-backed security review of EVM smart contracts: manual code review combined with static analysis, fuzz and invariant testing, and executable proof-of-concept tests on local forks.

## Overview

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — smart-contract-audit

| Item | Detail |
|---|---|
| Primary target | Solidity and Vyper contracts executing on the EVM (Ethereum and EVM-equivalent chains) |
| Primary output | Findings with severity, code location, impact, executable proof of concept, and remediation |
| Core method | Threat model first, then manual review, then tooling, then property-based testing, then fork PoC |
| Classification anchors | SWC Registry IDs (SWC-100 to SWC-136), CWE numbers, EIP numbers where a standard defines the behaviour |
| Tooling anchors | Slither (Crytic/Trail of Bits), Foundry (forge, cast, anvil), Echidna, Medusa |
| Historical anchors | The DAO (June 2016), Parity multisig library incidents (July and November 2017), Curve/Vyper (July 2023) |
| Out of scope by default | Live interaction with third-party mainnet protocols, unaudited deployment, economic/governance design review beyond code |

An audit is not a guarantee. It is a bounded search for defects under a stated threat model, a stated commit hash, and a stated time budget.

> **The principle:** Every claim in the final report must be reproducible from the recorded evidence: a failing test, a trace, a detector output that was manually confirmed, or a line-referenced argument about code behaviour.

Three facts shape all EVM audit work:

| Fact | Audit consequence |
|---|---|
| Deployed bytecode is effectively immutable unless an upgrade path exists | Defects cannot be patched quietly; pre-deployment review carries the weight |
| Every external call hands control flow to the callee | Any call, transfer, or token hook is a potential re-entry point until proven otherwise |
| Contract state and code are public | "Private" variables are readable via storage slots; secrecy is never a control |

### Vocabulary used in this skill

| Term | Meaning |
|---|---|
| Entry point | Any externally reachable function, including fallback and receive |
| Value-moving function | A function that transfers ETH, tokens, mint/burn rights, or accounting credit |
| Privileged function | A function whose caller is restricted, or should be restricted, to a role |
| Invariant | A property that must hold after every successful state transition |
| PoC | A test that demonstrates the defect against the real code, on a local fork or local deployment |
| Fork test | A Foundry test executed against a copy of live chain state pinned to a block number |
| Triage | Manual confirmation or rejection of an automated tool result, with a recorded reason |

### Severity model

| Severity | Definition | Typical examples |
|---|---|---|
| Critical | Direct loss or permanent locking of funds, or takeover of a privileged role, exploitable without special position | Unprotected upgrade function; classic reentrancy draining a vault |
| High | Loss or locking under plausible conditions, or privilege escalation needing one precondition | Storage collision on upgrade; signature replay on a value-moving function |
| Medium | Loss limited in scale, or defect needing unlikely but realistic conditions | Read-only reentrancy consumed by one integrator; rounding that leaks value slowly |
| Low | Defect with minimal direct impact, defence-in-depth gap, or dangerous pattern not yet reachable | Missing event on a privileged change; unchecked return value on a non-critical call |
| Informational | No exploitable path found; clarity, gas, or maintainability observation | Floating pragma; unused variable (SWC-131) |

Severity is a function of impact and likelihood under the threat model, not of how interesting the bug is. Record both components separately in every finding so a reader can re-derive the rating.

## When to use

| Trigger | Use this skill? |
|---|---|
| Pre-deployment review of a new protocol or contract system | Yes |
| Review of an upgrade (new implementation for an existing proxy) | Yes — include storage-layout diff and upgrade-path tests |
| Review of a diff after an incident or a bug-bounty report | Yes — scope to the diff plus everything the diff touches |
| Fork, copy, or adaptation of a known protocol (Compound, Uniswap, OpenZeppelin-derived) | Yes — diff against the upstream original is a mandatory phase |
| Token contract review before listing or integration | Yes — include the token-integration quirk checks in Techniques |
| Assessing whether a Slither/Echidna result is a real bug | Yes — triage workflow applies |
| Building a PoC for a disclosed vulnerability in code the client owns | Yes — local fork only |
| Probing a live third-party protocol for weaknesses | No — outside authorisation; see Authorization & scope |
| Auditing a non-EVM chain (Solana, Move, Cosmos) | No — different flaw classes and tooling; this skill is EVM-specific |
| Formal verification engagement as the sole deliverable | Partially — use the invariant work here, but full formal verification is a separate discipline (Certora, Halmos, Kontrol) |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Complete all rows before any active step:

| Gate item | Record before starting |
|---|---|
| Target | Repository, commit hash, contract list, deployed addresses if any |
| Scope | In-scope files/contracts, explicitly out-of-scope files, inherited libraries treated as trusted or reviewed |
| Permission | Written engagement, ownership of the code, or a public bug-bounty scope that covers the target |
| Environment | Local chain, local fork, or public testnet only — never unauthorised interaction with a live protocol |
| Fork source | RPC endpoint and pinned block number for any fork test; fork state is read-only evidence |
| Disclosure route | Who receives findings, embargo expectations, and the client's incident contact |
| Stop conditions | Discovery of an apparently live, exploitable issue in production code triggers immediate client notification, not further experimentation |

Rules that never bend:

| Rule | Reason |
|---|---|
| Audit only contracts the owner owns or has engaged you to assess | Code being public does not make active testing authorised |
| All PoCs run on a local fork, local node (anvil), or testnet | A PoC against live mainnet state from a local fork changes nothing on-chain; a broadcast transaction does |
| Never broadcast an exploit transaction to a live network | Even a "harmless" demonstration moves real state and can be front-run or copied |
| Never use real user funds, real private keys, or production admin keys in tests | Test keys and fork impersonation on a local fork only |
| Treat any mainnet private key found in a repo as compromised and report it immediately | Keys in git history are public knowledge |
| Keep client code and findings confidential until the client releases them | Audit material is itself an attack roadmap before fixes ship |

Fork impersonation note: Foundry cheatcodes such as `vm.prank` and `vm.startPrank` alter `msg.sender` only inside the local fork environment. Using them to reproduce a privileged-call bug locally is standard audit practice; the same calls have no effect on the real chain because the fork is a local simulation.

## Workflow

```mermaid
flowchart TD
    A["1 · Intake and freeze"] --> B["2 · Architecture and threat model"] --> C["3 · Automated first pass"] --> D["4 · Manual review: entry points"] --> E["5 · Manual review: flaw-class sweep"] --> F["6 · Property and fuzz testing"] --> G["7 · Fork proof of concept"] --> H["8 · Upgrade and deployment review (if applicable)"] --> I["9 · Reporting and re-review"]
```

### Phase 1 — Intake and freeze

| Step | Action | Output |
|---|---|---|
| 1.1 | Record the exact commit hash and verify the tree builds (`forge build` or the project's documented build) | Frozen audit target |
| 1.2 | Record compiler version(s), optimiser settings, and EVM version from project config | Build profile |
| 1.3 | Confirm scope list with the client; list excluded files explicitly | Scope statement |
| 1.4 | Identify deployed addresses and verify deployed bytecode matches the audited source where claimed | Deployment map |
| 1.5 | Note any prior audits, known issues, and bug-bounty disclosures the client supplies | Known-issues list (excluded from "new findings" credit) |

### Phase 2 — Architecture and threat model

| Step | Action | Output |
|---|---|---|
| 2.1 | Map contracts, inheritance, and external dependencies (inheritance graph and function summary printers in Slither help) | Architecture map |
| 2.2 | List every asset the system can hold, mint, burn, or move | Asset inventory |
| 2.3 | List every privileged role, who holds it, and how it is assigned and revoked | Role matrix |
| 2.4 | List every external call target and classify it: trusted, semi-trusted, arbitrary | Call-surface map |
| 2.5 | Write the attacker model: unprivileged user, malicious token, malicious callee, compromised role, MEV searcher | Threat model |
| 2.6 | Write the invariants the system must never violate (solvency, supply, access, accounting) before deep review | Invariant list — feeds Phase 6 |

Writing invariants before line-by-line review is deliberate: Trail of Bits' building-secure-contracts guidance treats documented security properties as the single most important audit activity, because they convert reviewer intuition into testable claims.

### Phase 3 — Automated first pass

| Step | Action | Output |
|---|---|---|
| 3.1 | Run Slither with all default detectors; save raw output | Detector report |
| 3.2 | Run Slither printers: `human-summary`, `contract-summary`, `inheritance-graph`, `vars-and-auth` | Structural overview |
| 3.3 | If upgradeable: run `slither-check-upgradeability`; if ERC claims: `slither-check-erc` | Feature checks |
| 3.4 | Triage every detector hit: confirmed, false positive (with reason), or needs-manual-review | Triage log |
| 3.5 | Record compiler warnings; treat warnings as review prompts, not noise | Warning log |

### Phase 4 — Manual review: entry points

| Step | Action |
|---|---|
| 4.1 | Enumerate every external/public function; for each, record caller restrictions, value moved, state written, external calls made |
| 4.2 | For each value-moving function, trace the full call graph including library and inherited code |
| 4.3 | For each external call, ask: what can the callee do with control, and what state is stale at that moment? |
| 4.4 | For each state variable, find every writer; check writers for missing authorisation |
| 4.5 | Review constructors and initialisers for every contract, including implementations behind proxies |

### Phase 5 — Manual review: flaw-class sweep

Work the tables in Techniques class by class. For each class, either find an instance, or record why the class does not apply (for example "no delegatecall anywhere in scope"). A class silently skipped is an audit gap; a class explicitly ruled out is evidence.

### Phase 6 — Property and fuzz testing

| Step | Action | Output |
|---|---|---|
| 6.1 | Convert each Phase 2 invariant into an Echidna property or a Foundry invariant test | Property suite |
| 6.2 | Write handler-based Foundry invariant tests with bounded inputs and ghost variables | Invariant suite |
| 6.3 | Fuzz arithmetic-heavy and boundary functions with Foundry fuzz tests (`testFuzz_*`) | Fuzz suite |
| 6.4 | Run campaigns long enough to be meaningful; record runs, depth, seed, and corpus behaviour | Campaign log |
| 6.5 | Any property failure becomes a candidate finding; minimise and reproduce deterministically | Reproduced failure |

### Phase 7 — Fork proof of concept

| Step | Action |
|---|---|
| 7.1 | For each confirmed High/Critical candidate, write a Foundry test on a local fork pinned to a stated block |
| 7.2 | The PoC must start from realistic state (real balances, real deployed code) and use only attacker-realistic capabilities |
| 7.3 | Assert the impact quantitatively: balances before and after, not just "it reverted / did not revert" |
| 7.4 | Re-run the PoC against the fixed code and show it now fails or reverts — this is the remediation proof |

### Phase 8 — Upgrade and deployment review (if applicable)

| Step | Action |
|---|---|
| 8.1 | Diff storage layouts between old and new implementations |
| 8.2 | Verify initialisation: implementation locked, proxy initialised atomically, reinitialiser versions correct |
| 8.3 | Verify upgrade authorisation and simulate the upgrade on a fork, then re-run the invariant suite against upgraded state |
| 8.4 | Review deployment scripts for key handling, ordering, and front-runnable initialisation |

### Phase 9 — Reporting and re-review

| Step | Action |
|---|---|
| 9.1 | Write findings in the Evidence -> Finding -> Path structure (see Evidence & reporting) |
| 9.2 | Deliver with scope, commit, methodology, and limitations stated |
| 9.3 | After fixes, re-review the diff: confirm each fix, check the fix introduced no new issue, re-run PoCs |
| 9.4 | Close out: residual-risk statement and explicit list of what was not reviewed |

## Techniques

### T1. Reentrancy family (SWC-107, CWE-362)

Reentrancy is possible whenever execution leaves the contract before its state is final. The Solidity documentation's Security Considerations section and Consensys Diligence best practices both anchor on the same core rule: follow Checks-Effects-Interactions, and treat every external call as a handover of control.

| Variant | Mechanism | Where it hides | Primary defence |
|---|---|---|---|
| Single-function reentrancy | Callee re-enters the same function before state update | Withdraw/claim functions that pay before decrementing | Checks-Effects-Interactions (CEI) |
| Cross-function reentrancy | Callee re-enters a different function sharing the same state | One function guarded, its sibling sharing a balance is not | Shared guard across all functions touching the state |
| Cross-contract reentrancy | Re-entry through a second contract that reads or writes shared accounting | Vault + strategy, token + staking pairs | Guard at the shared-state boundary, not per contract |
| Read-only reentrancy | A view function is called mid-execution by a third party and returns stale state | Price/share getters consumed by other protocols while a state-changing call is in flight | Reentrancy lock that view consumers can check; integrators verify lock status |
| Token-hook reentrancy | ERC-777 `tokensReceived`/`tokensToSend` hooks, ERC-721 `onERC721Received`, ERC-1155 receiver hooks hand control to the recipient | Any transfer of hook-bearing tokens treated as a plain ERC-20 transfer | CEI plus guard; assume any token transfer can execute attacker code |
| Native-value reentrancy | Sending ETH via `call` executes the recipient's fallback/receive | Payment, refund, and auction-settlement code | CEI, guard, pull-payment pattern |
| Callback reentrancy via flash loan interfaces | ERC-3156 `onFlashLoan`, Aave `executeOperation`, Uniswap V3 flash callback, Balancer `receiveFlashLoan` callbacks | Protocols that initiate flash loans or implement lender callbacks | Treat callback bodies as untrusted entry points; validate initiator, lender, asset, amount |
| Reentrancy through `msg.value` reuse patterns | Loops or repeated calls assuming `msg.value` is per-call | Deposit loops, multicall with value | Explicit per-iteration accounting; forbid value in multicall or account it once |

Historical anchors for T1:

| Incident | Date | Mechanism | Lesson |
|---|---|---|---|
| The DAO | 17 June 2016 | Recursive call into `splitDAO` before balances were updated; about 3.6 million ETH moved to a child DAO | CEI exists because of this incident; it led to the Ethereum hard fork at block 1,920,000 and the ETH/ETC split |
| Curve pools (Vyper) | 30 July 2023 | Malfunctioning reentrancy lock in Vyper compiler versions 0.2.15, 0.2.16, and 0.3.0; several Curve pools and integrators drained, roughly $62-73M reported across pools | The defect was in the compiler, not the pool source; audits must record exact compiler versions, and a lock present in source is not proof the lock exists in bytecode. Note: early reporting mislabelled this "read-only reentrancy"; Curve corrected that — the July 2023 fault was a broken lock, a distinct mechanism from the read-only variant |
| Cream Finance (second incident) | 30 August 2021 | Reentrancy involving the AMP token's ERC-777-style transfer hooks; about $18.8M reported | Hook-bearing tokens convert "simple transfers" into external calls |

Detection and review procedure for T1:

| Step | Action |
|---|---|
| 1 | Grep/Slither for every external call: `call`, `delegatecall`, `staticcall`, `transfer`, `send`, token `transfer`/`transferFrom`/`safeTransfer`, interface calls |
| 2 | For each call site, list state writes that occur after the call in the same function and in any function sharing that state |
| 3 | Run Slither detectors `reentrancy-eth`, `reentrancy-no-eth`, `reentrancy-unchecked`, `reentrancy-benign`, `reentrancy-events`; triage each |
| 4 | Check guard coverage: which functions carry `nonReentrant` (OpenZeppelin `ReentrancyGuard`, or transient-storage variant `ReentrancyGuardTransient` using EIP-1153), and whether sibling functions sharing state are unguarded |
| 5 | Check view functions that external protocols consume for prices/shares; assess read-only reentrancy exposure |
| 6 | Write a fork/local PoC with an attacker contract whose fallback/receive/hook re-enters; assert extracted value |

False-positive discipline: a Slither reentrancy hit where all post-call writes are to events only, or where the callee is provably trusted and non-reentrant, is triaged as benign with the reason recorded — not silently deleted.

Outdated pattern warning: the belief that `transfer`/`send` are "safe" because of their 2,300 gas stipend is outdated. EIP-1884 (Istanbul, 2019) repriced `SLOAD` and broke the stipend assumption for many fallback functions, and the Solidity documentation no longer recommends relying on the stipend as a security control. `call` with CEI and a guard is the current recommended pattern.

### T2. Access control and authorisation (SWC-105, SWC-106, SWC-115, CWE-862, CWE-863)

| Flaw | Anchor | Detection | Defence |
|---|---|---|---|
| Unprotected value-moving function | SWC-105 (unprotected Ether withdrawal) | Slither `unprotected-upgrade`, `arbitrary-send-eth`, `arbitrary-send-erc20`; manual writer-trace per state variable | Explicit role check on every privileged writer |
| Unprotected `SELFDESTRUCT` | SWC-106 | Slither `suicidal` | Restrict or remove; note EIP-6780 changed `SELFDESTRUCT` semantics in Cancun (code/storage only deleted when created in the same transaction) |
| Unprotected initialiser | Parity-class bug | Check `initializer` modifiers, `_disableInitializers()` in implementation constructor | Lock implementations at deployment; initialise proxies atomically |
| `tx.origin` authorisation | SWC-115 | Slither `tx-origin` | Authorise on `msg.sender` only; `tx.origin` can be a contract's victim via phishing-style intermediate contracts |
| Default visibility (legacy) | SWC-100 | Compiler-era check; Solidity >=0.5 requires explicit visibility | Explicit visibility on every function |
| Missing role revocation/rotation path | Design review | Role matrix from Phase 2 vs code | Two-step ownership transfer (e.g., OpenZeppelin `Ownable2Step`), renounce/transfer tests |
| Centralised single-key privilege | Design review | Role matrix | Multisig and/or timelock on critical roles; document the trust assumption in the report |
| Privilege via unprotected upgrade | See T7 | Slither `unprotected-upgrade` | `_authorizeUpgrade` restricted (UUPS) or admin-only proxy |

Historical anchor: Parity multisig library, July 2017 — an unprotected `initWallet` on the shared library contract let an attacker take ownership and drain about $30M from three multisigs; in November 2017 a second caller made himself owner of the library and called `kill`, freezing roughly $280M across dependent wallets. Both were access-control failures on initialisation and destruction, not cryptography failures.

Access-control review procedure:

| Step | Action |
|---|---|
| 1 | Build the role matrix from code, not documentation: every modifier, every `require(msg.sender == ...)`, every role check |
| 2 | Use Slither's `vars-and-auth` printer to cross-check which functions write which variables under which authorisation |
| 3 | For each privileged function, write a negative test: call from an unprivileged address on a local deployment/fork and assert revert |
| 4 | Fuzz authorisation: Foundry fuzz tests that call value-moving functions from random senders and assert only authorised effects |
| 5 | Check constructor/initialiser assignment of every role; check for roles left as `address(0)` that later compare equal to a failed `ecrecover` result (see T5) |

### T3. Arithmetic and numeric issues (SWC-101, CWE-190, CWE-191)

| Context | Status | Audit action |
|---|---|---|
| Solidity <0.8.0 arithmetic | Wraps silently on overflow/underflow (SWC-101) | Require SafeMath or equivalent; hunt manual arithmetic on user-controlled values |
| Solidity >=0.8.0 arithmetic | Checked by default; overflow reverts | Confirm no compiler downgrade; the risk moves to the rows below |
| `unchecked { ... }` blocks (>=0.8) | Deliberately reintroduces wrapping | Review every `unchecked` block line by line; each needs a proof the wrap cannot occur or cannot matter |
| Inline assembly arithmetic | Never checked | Treat as <0.8 arithmetic regardless of compiler version |
| Vyper | Arithmetic is checked; `@nonreentrant` and overflow behaviour differ by version | Record exact Vyper version; see the Curve compiler lesson in T1 |
| Casting (`uint256` to `uint128`, etc.) | Truncates silently in explicit conversions | Check every narrowing cast for bounds validation before the cast |
| Division and rounding | Integer division truncates toward zero | Determine who benefits from each rounding direction; rounding must favour the protocol, consistently |
| Precision loss in chained operations | Multiply-after-divide loses precision | Require multiply-before-divide ordering; check for division before multiplication |
| Fee/interest accrual math | Compounding and index math drift over time | Fuzz accrual over long simulated horizons (`vm.warp`) and compare against an independent calculation |
| Share-price math (ERC-4626) | First-depositor/inflation attacks via donation and rounding | See T9; require virtual shares/assets or dead shares, and internal accounting not based solely on `balanceOf` |

Historical anchor: the BEC token `batchTransfer` overflow (April 2018) is the canonical pre-0.8 SWC-101 incident — a multiplication overflow in batch transfer logic allowed creating tokens from nothing; it is proven-in-the-wild evidence for the class even though modern compilers mitigate the plain form.

Contradiction resolved: "integer overflow is solved" is true only for plain Solidity >=0.8 code. It is false for `unchecked` blocks, assembly, narrowing casts, and arithmetic whose result is wrong without overflowing (precision/rounding). Audit effort should move, not disappear.

### T4. External calls and return-value handling (SWC-104, SWC-113, CWE-703)

| Flaw | Anchor | Detection | Defence |
|---|---|---|---|
| Unchecked low-level call return value | SWC-104 | Slither `unchecked-lowlevel`, `unchecked-transfer`, `unchecked-send` | Check the boolean, or use a library that reverts on failure (e.g., OpenZeppelin `Address.functionCall`) |
| Unchecked ERC-20 return value | SWC-104 family | Manual: tokens that return `false` instead of reverting; non-standard tokens that return nothing (USDT-style) | `SafeERC20` for all token movements |
| DoS with failed call | SWC-113 | Pattern: a loop pushes payments to many recipients; one reverting recipient blocks all | Pull payments; isolate per-recipient failures |
| Gas-griefing / insufficient-gas forwarding | SWC-134 family | Review fixed gas forwards and relayed calls | Avoid hard-coded gas; validate relay patterns against current gas schedule |
| Return-data bomb | Design review | Callee returns enormous returndata that the caller copies | Use returndata-size-bounded call helpers for untrusted callees |
| Assuming contract existence | EVM behaviour | Low-level calls to an address with no code return success | Check `extcodesize`/use interface calls carefully for critical paths; note `extcodesize` is 0 during construction |
| Reverting recipient blocks a queue | SWC-113 variant | Auction refunds, batch settlements | Pull pattern; per-item try/catch with accounting that survives failure |
| State inconsistency after failed call ignored | Manual trace | Call result stored but not enforced | Enforce result before any dependent state write |

Review procedure: enumerate all call sites (Phase 4), classify callee trust, then for each site confirm (a) return value checked, (b) failure path leaves accounting consistent, (c) no loop can be permanently blocked by one callee, (d) gas forwarding assumptions are not load-bearing for security.

### T5. Signatures, permits, and replay (SWC-117, SWC-121, SWC-122, CWE-347)

Standards anchors: EIP-712 (typed structured data signing), EIP-2612 (ERC-20 permit), EIP-1271 (contract signature validation), EIP-155 (replay protection for transactions, historical context).

| Flaw | Anchor | Mechanism | Defence |
|---|---|---|---|
| Missing nonce in signed message | SWC-121 | Same signature re-submitted indefinitely | Per-signer nonce, consumed and incremented on use |
| Missing chain ID in signed data | SWC-121 / EIP-712 domain | Signature valid on another chain or a fork | EIP-712 domain separator with `chainId` and `verifyingContract`; recompute or cache-invalidate on chain-id change (the EIP-2612 fork-replay caveat) |
| Missing contract binding | SWC-121 | Signature replayed against a sibling deployment trusting the same signer | `verifyingContract` in the domain separator |
| Signature malleability | SWC-117 | ECDSA admits a second valid `s` value (`n - s`); dedup keyed on signature bytes is bypassed | Reject high-`s`; use OpenZeppelin `ECDSA` which enforces lower-`s` and valid `v`; key dedup on the message hash, never on signature bytes |
| Unchecked `ecrecover` zero address | SWC-122 family | Invalid signature recovers `address(0)`; if the authorised signer is unset/`address(0)`, any garbage signature passes | Require recovered signer != `address(0)`; use `ECDSA.recover` which reverts on invalid signatures |
| `abi.encodePacked` hash collision | SWC-133-adjacent (packed encoding ambiguity) | Two dynamic types packed adjacently produce colliding hashes for different inputs | Use `abi.encode` for hashed structs; EIP-712 struct hashing |
| Missing deadline | Design review | Signature valid forever | Deadline field checked against `block.timestamp` |
| Signed fields not covering the action | Design review | Signature covers a hash of part of the calldata; attacker swaps uncovered fields (token, amount, recipient) | Sign every field that affects value movement |
| Permit front-running (griefing) | EIP-2612 behaviour | Anyone can submit a pending permit first; the owner's later transaction reverts if it assumed the permit call would succeed | Treat permit as optional in flows: try/catch the permit call (the pattern used by permit-router helpers such as Permit2-style flows and `selfPermit` wrappers) |
| Permit2 / allowance-target confusion | Design review | Approvals granted to the wrong spender or unlimited by default | Audit approval targets and amounts as value-moving operations |

Signature review procedure:

| Step | Action |
|---|---|
| 1 | Find every `ecrecover`, `ECDSA.recover`, `SignatureChecker`, `permit`, and meta-transaction entry point |
| 2 | Reconstruct the exact hashed payload for each; list every field and every missing field (nonce, chain, contract, deadline, action fields) |
| 3 | Write fork/local tests: replay the same signature twice; replay on a fork with a different chain id (`vm.chainId`); replay against a second deployment |
| 4 | Test the malleable form: submit the flipped-`s` signature and assert rejection |
| 5 | Test garbage signatures and assert they cannot recover to a privileged or zero-address identity |

### T6. Randomness, time, and block properties (SWC-116, SWC-120, CWE-338, CWE-337)

| Source | Anchor | Problem | Acceptable use / defence |
|---|---|---|---|
| `blockhash` | SWC-120 | Known or influenceable; unavailable beyond 256 blocks (returns 0) | Never for value-deciding randomness |
| `block.timestamp` | SWC-116, SWC-120 | Validators can nudge timestamps within protocol bounds; it is a clock, not a dice | Deadlines and coarse time logic with tolerance; never fine-grained fairness |
| `block.prevrandao` | SWC-120 (post-Merge form) | Known to the proposer at proposal time; biasable by withholding | Not a secret; unsuitable alone for high-value draws |
| `block.number` as time proxy | SWC-116 | Block times vary; L2 block cadence differs wildly | Use timestamps for wall-clock semantics; document chain assumptions |
| Commit-reveal | Pattern | Last revealer can abort selectively | Add deposits/slashing or reveal incentives; still weaker than a VRF for high value |
| Chainlink VRF | External service | Verifiable randomness with on-chain proof verification | Request/fulfil pattern; audit the fulfil callback's access control and the subscription funding |
| RANDAO + VDF designs | Research pattern | Adds delay to reduce bias | Only where the protocol genuinely implements it; verify, do not assume |

Rule: any place a block property decides who gets value is a finding until the value at stake is shown to be below the cost of influencing the property. Validators are economically rational actors in the threat model.

### T7. Delegatecall, proxies, and upgradeability (SWC-112, SWC-108, EIP-1967, EIP-1822)

How it works: a proxy holds state and the user-facing address, and forwards calls with `delegatecall` to an implementation, so implementation code executes against proxy storage. Upgrading means changing the stored implementation address. ERC-1967 standardises the storage slots for implementation (`0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`), admin (`0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103`), and beacon (`0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50`) so they cannot collide with ordinary compiler-assigned slots.

| Pattern | Where upgrade logic lives | Key risks |
|---|---|---|
| Transparent proxy (OpenZeppelin `TransparentUpgradeableProxy` + `ProxyAdmin`) | In the proxy/admin side; admin calls are intercepted and never reach the implementation | Admin key compromise; selector-clash misunderstanding; admin cannot call implementation functions through the proxy |
| UUPS (EIP-1822, OpenZeppelin `UUPSUpgradeable`) | In the implementation (`upgradeToAndCall` gated by `_authorizeUpgrade`) | An implementation deployed without the upgrade function permanently ends upgradeability; an unguarded `_authorizeUpgrade` is total takeover; `proxiableUUID` check must not be bypassed |
| Beacon proxy (`BeaconProxy` + `UpgradeableBeacon`) | In a beacon shared by many proxies | One beacon upgrade changes every pointing proxy at once — blast radius is the whole fleet |
| Diamond (EIP-2535) | Facet routing in the proxy | Facet selector collisions, `diamondCut` authorisation, storage sprawl across facets (AppStorage / diamond storage discipline required) |
| Minimal proxy clones (EIP-1167) | Not upgradeable by design | Clone initialisation must be atomic with creation; implementation must be locked if it is initialisable |
| Eternal storage / unstructured storage | Manual slot management | Slot derivation errors corrupt state; every slot constant must be verified |

| Flaw | Anchor | Detection | Defence |
|---|---|---|---|
| `delegatecall` to user-controlled target | SWC-112 | Slither `controlled-delegatecall` | Allowlist targets; never delegatecall arbitrary addresses with proxy storage at stake |
| Storage collision proxy vs implementation | Pre-EIP-1967 pattern | Layout comparison | ERC-1967 slots for proxy metadata |
| Storage layout break across upgrade | Upgrade review | `forge inspect` storage-layout diff; OpenZeppelin Upgrades plugin validation; `slither-check-upgradeability` | Append-only layout changes; never reorder, retype, or delete existing variables; use storage gaps in base contracts |
| Uninitialised implementation | Parity-class | Check implementation's initialiser state on-chain | `_disableInitializers()` in the implementation constructor (OpenZeppelin pattern) |
| Uninitialised proxy | Deployment review | Check proxy state immediately after deployment | Initialise in the same transaction as proxy deployment (deploy-and-initialise atomically) |
| Initialiser callable twice / version misuse | SWC-family design flaw | `reinitializer` version tracing | Strict version increments; test that re-initialisation reverts |
| Function selector clash | Transparent-proxy history | Compare proxy admin selectors vs implementation selectors | Transparent pattern or namespaced admin; test admin and non-admin call paths |
| Constructor logic in implementation | Design flaw | Constructors do not run in proxy context | All setup in initialisers; constructors only to lock the implementation |
| Upgrade to non-UUPS implementation (UUPS) | EIP-1822 behaviour | Fork-simulate the upgrade | `proxiableUUID` compatibility check (built into OpenZeppelin `UUPSUpgradeable`) |
| Missing upgrade authorisation | SWC-105 family | Slither `unprotected-upgrade` | Restrict `_authorizeUpgrade`/admin functions; negative tests from random callers |

Upgrade review procedure:

| Step | Action |
|---|---|
| 1 | Identify the pattern and the exact contracts (`cast storage` reads of the ERC-1967 slots on a fork confirm implementation/admin/beacon) |
| 2 | Diff storage layouts old vs new implementation; flag any non-append change as Critical until disproven |
| 3 | Fork-simulate: perform the upgrade on a local fork, then run the full invariant and PoC suite against post-upgrade state |
| 4 | Verify who can upgrade, through which path, with what delay (timelock), and test unauthorised upgrade attempts |
| 5 | Verify initialisation state of both the new implementation (locked) and the proxy (initialised exactly once) |

### T8. Denial of service and resource bounds (SWC-113, SWC-128, CWE-400)

| Flaw | Anchor | Mechanism | Defence |
|---|---|---|---|
| Loop over unbounded array | SWC-128 | Gas grows with user-grown state until the function exceeds the block gas limit | Pagination, pull patterns, bounded iteration, off-chain aggregation with on-chain verification |
| Block stuffing / gas-limit assumptions | Design review | Logic assumes a call fits in a block | Remove load-bearing gas assumptions |
| Failed-call DoS | SWC-113 | One reverting participant blocks a batch (see T4) | Isolate failures |
| Unexpected ETH balance | SWC-132 | Logic keys on `address(this).balance`; ETH can be force-sent via `SELFDESTRUCT` (still possible for same-transaction creation under EIP-6780) or coinbase payments | Track balances in internal accounting, not raw balance |
| Locked ether | SWC-133 | Contract can receive but never move ETH | Review every payable path for a corresponding exit |
| Griefing via expensive fallback | Manual review | Counterparty forces the audited contract to pay for heavy fallback execution | Cap forwarded gas where safe; pull payments |
| State bloat by dust accounts | Design review | Attacker creates many minimal positions to inflate iteration cost | Minimum position sizes; data structures that avoid global iteration |

### T9. Token integration quirks

Most "the token did it" bugs are integration assumptions. Trail of Bits publishes a token integration checklist for exactly this reason.

| Token behaviour | Risk to integrator | Check |
|---|---|---|
| Fee-on-transfer | Received amount < requested amount; accounting over-credits | Measure balance delta, or reject such tokens explicitly |
| Rebasing (balance changes without transfer) | Internal accounting drifts from real balances | Use share-based accounting; do not cache balances |
| Non-standard ERC-20 (no return value, no bool) | Interface call reverts or misreads | `SafeERC20` everywhere |
| Tokens with transfer hooks (ERC-777) | Reentrancy through transfer (see T1, Cream 2021) | Guards and CEI on all token-touching functions |
| Blocklistable/pausable tokens (e.g., centrally controlled stablecoins) | Transfers can revert or be frozen at the token layer | Failure-path accounting must survive a frozen token |
| Upgradable token behind a proxy | Token behaviour can change under the integrator | Record the trust assumption in the report |
| Deflationary / pair-token interactions | Pool reserves diverge from internal balances | Sync/skim behaviour review for AMM integrations |
| ERC-4626 vault shares as collateral or input | Donation/inflation attacks on share price | Virtual shares offset (OpenZeppelin ERC-4626 implementation uses a virtual shares/assets offset), donation-resistant accounting |
| Weird decimals (non-18) | Scaling errors across integrations | Read `decimals()` per token; never hard-code 18 |
| Same-symbol/same-name fake tokens | Wrong asset accepted | Address allowlists, never symbol matching |

### T10. Logic, accounting, and invariant violations (no single SWC ID)

The highest-value audit findings are usually here: code that does exactly what it says, where what it says is wrong.

| Class | What to trace | Example failure shape |
|---|---|---|
| Solvency | Sum of claims vs assets held, after every operation | A function reduces collateral without a health check (the Euler `donateToReserves` lesson, March 2023: a collateral-reducing function missing the liquidity check its siblings all had) |
| Conservation | Tokens/ETH in minus out equals balance change | Mint path without a matching burn/deposit path |
| Authorisation of accounting | Who can credit whom | Public function that increases any user's internal balance |
| State-machine order | Operations callable in unintended sequences | Claim before vesting starts; withdraw before deposit finalises |
| Cross-function consistency | Two functions computing "the same" value differently | Liquidation uses one price path, borrowing another |
| Fee accounting | Fees taken twice, never, or from the wrong party | Fee-on-transfer token plus fee logic double-charging |
| Lifecycle | Pause, shutdown, migration paths | Emergency withdraw that can be called in normal operation by anyone |
| Oracle consumption (contract level) | Staleness, decimals, sanity bounds on any price read | No `updatedAt` check on a Chainlink-style feed; see the dedicated DeFi skill surface for protocol-level oracle attacks |
| Configuration | Parameters settable post-deployment | Fee or collateral factor changeable instantly by one key with no bounds |
| Replay across functions | One authorisation accepted by two functions with different effects | Signed payload without a function/action identifier (see T5) |

Procedure: for each invariant from Phase 2, walk every function that can affect it and ask "does this function preserve it, in isolation and in sequence with every other function?" Sequence questions are where stateful fuzzing (Phase 6) earns its keep.

### T11. Compiler, EVM, and chain-difference surface

| Item | Audit relevance |
|---|---|
| Exact compiler version and optimiser runs | Bugs and gas behaviour are version-specific (Vyper lock bug, T1); floating pragmas (SWC-103) make the audited build non-reproducible |
| Outdated compiler | SWC-102: known compiler bugs lists are published per Solidity release; check the target version against them |
| EIP-1884 (Istanbul) gas repricing | Broke contracts assuming 2,300 gas stipend sufficiency and fixed `SLOAD` costs |
| EIP-1153 transient storage (Cancun) | Enables transient reentrancy guards (`ReentrancyGuardTransient`); transient state is per-transaction — audit any hand-rolled use |
| EIP-6780 (Cancun) | `SELFDESTRUCT` only fully deletes code/storage when the contract was created in the same transaction; metamorphic-contract assumptions built on CREATE2 + selfdestruct largely break |
| Shanghai `PUSH0` | Bytecode compiled for Shanghai will not deploy on chains without `PUSH0` support |
| L2 differences | Sequencer ordering, delayed finality, different block cadence, L1->L2 message semantics, and (for Chainlink consumers) the need to check sequencer uptime feeds |
| Precompile and opcode availability | Not all EVM chains support identical precompiles at identical addresses |
| Address collision / CREATE2 squatting | CREATE2 addresses are predictable; deployment front-running and salt squatting are design considerations for factories |

### T12. Front-running and transaction-order dependence at contract level (SWC-114)

| Pattern | Contract-level exposure | Contract-level defence |
|---|---|---|
| Approval race | Changing an ERC-20 allowance from N to M lets a spender spend both if front-run | Set allowance to 0 first, or use increase/decreaseAllowance; document for integrators |
| Initialisation front-run | Proxy/factory deployment and initialisation in separate transactions | Atomic deploy-and-initialise |
| Unprotected mint/claim ordering | First-come claims on predictable terms | Commit-reveal or allowlists where fairness matters |
| Sandwich exposure of in-contract swaps | Contract swaps with wide slippage on public mempool | Tight slippage bounds, private submission, TWAP-based execution |

Protocol-scale ordering economics (MEV) are covered as their own attack surface elsewhere; at the single-contract level the auditor's job is the four rows above plus flagging any place where seeing a pending transaction gives a profitable response against this contract.

### T13. Function-archetype checklists

Most contracts are built from a small set of recurring function shapes. Review each instance against its archetype row set.

Deposit / stake functions:

| Check | Failure it prevents |
|---|---|
| Funds actually received are measured (balance delta) or the token is known non-fee-taking | Crediting deposits that never fully arrived (T9) |
| Shares/credit minted use a price computed before the deposit lands | Self-referential pricing where the deposit moves its own exchange rate |
| Zero-amount and zero-address cases handled explicitly | Ghost positions, locked dust, division by a zero total |
| Deposit caps and per-user caps enforced in code, not only in the UI | Cap bypass by direct contract call |
| Reentrancy posture set before the token transfer, not after | Hook/callback re-entry mid-deposit |

Withdraw / redeem functions:

| Check | Failure it prevents |
|---|---|
| Balance decremented before any external call (CEI) | Classic SWC-107 drain |
| Withdrawal cannot exceed entitlement under every rounding path | Rounding-assisted over-withdrawal (T3) |
| Fees computed on the pre-fee amount consistently with deposit-side fees | Fee asymmetry arbitrage against the contract |
| Exit works while paused, or the pause is documented as trapping exits | Locked-funds incident during an emergency stop (SWC-133 shape) |
| Full-withdrawal dust handling defined | Permanent residual positions and accounting drift |

Claim / reward functions:

| Check | Failure it prevents |
|---|---|
| Claim index/checkpoint advanced before payout | Double-claim of the same reward period |
| Reward computation cannot be reset or re-based by a public function | Reward-period replay |
| Merkle-claim leaves bind recipient, amount, and campaign | Claim redirection and cross-campaign replay (T5) |
| Unclaimed-reward sweep is privileged and time-gated | Admin or stranger sweeping live entitlements |

Admin / parameter functions:

| Check | Failure it prevents |
|---|---|
| Every setter is role-gated and emits an event | Silent parameter manipulation |
| New values are range-checked on-chain | Fat-finger or compromised-key parameter set to a destructive value |
| Fee recipient, oracle, and implementation addresses reject `address(0)` unless zero is meaningful | Funds routed to the zero address |
| Time-delayed application for high-impact parameters (timelock) | Instant rug-grade changes by a single key |
| Two-step transfer for ownership/admin roles | Irreversible transfer to a wrong or dead address |

Transfer-hook and callback implementations (when the audited contract is the token or the receiver):

| Check | Failure it prevents |
|---|---|
| Hooks validate the calling token contract | Any contract spoofing a hook invocation to trigger receiver logic |
| Hook execution cannot be forced into unbounded work by a counterparty | Gas-griefing through crafted transfers |
| Receiver hooks (`onERC721Received`, `onERC1155Received`) return the exact required magic value | Silent transfer failures and stuck assets |
| Flash-loan receiver callbacks validate initiator, lender, asset, and amount before approving repayment | Repaying or approving on behalf of a spoofed loan (EIP-3156 callback discipline) |

### T14. Deployment, genesis, and configuration review

| Item | Check |
|---|---|
| Deployment script | Keys come from environment/hardware, never literals in the repo; script is the one reviewed, not a hand-run variant |
| Deployment order | Dependencies deployed and configured before dependents accept users; no window where a contract is live but unconfigured |
| Genesis parameters | Initial fees, caps, oracle addresses, and role assignments match the reviewed specification value-for-value |
| Verification | Contract source verified on the relevant explorer and matching the audited commit's bytecode |
| Multisig setup | Threshold and signer set verified on-chain, not taken from a document; test transaction executed |
| Timelock setup | Delay value, proposer/executor roles, and guardian/canceller assignment verified on-chain |
| Monitoring handover | Events relied on by off-chain monitoring actually exist and fire on the paths tested in Phase 7 |
| Seed liquidity / first-user state | First-depositor conditions tested explicitly for vault-like contracts (see T3/T9 inflation rows) |
| Testnet rehearsal | The full deploy-and-initialise sequence rehearsed on a testnet or fork with the real scripts |
| Rollback plan | A written answer to "what happens if deployment step N fails halfway" exists before mainnet deployment |

### T15. Cross-contract and integration review within one system

| Pattern | Review question |
|---|---|
| Vault + strategy | Can the strategy be replaced, and who can replace it? Are strategy losses socialised correctly in share price? |
| Core + periphery (routers, zappers, helpers) | Does any periphery contract hold standing approvals or balances that outlive a single call? |
| Registry/factory | Can anyone register or deploy instances with malicious parameters that the core then trusts? |
| Oracle adapter inside the system | Does the adapter validate staleness, decimals, and answer sanity, or pass raw values through? (Protocol-scale oracle attack analysis is a separate, dedicated surface.) |
| Timelock + proxy admin | Is the timelock actually the proxy admin on-chain, or does an EOA retain a direct path? |
| Pauser/watcher roles | Can the emergency role also move funds, or is it strictly limited to stopping movement? |
| Migration contracts | One-shot migration helpers are privileged and short-lived: are they disabled or drained of approvals after use? |
| Shared library contracts | Library state (the Parity lesson) — libraries with their own state or initialisers get the full T2 treatment |

### T16. Account abstraction: ERC-4337 accounts, paymasters, and EIP-7702 delegation

Account abstraction moves transaction validity from protocol rules
into audited code, so the account contract itself becomes the
highest-value target in the system. Two schemes are live and must be
audited differently; confusing them is itself a finding.

ERC-4337 (UserOperations through a singleton EntryPoint):

| Check | Failure it prevents |
|---|---|
| `validateUserOp` is callable only by the EntryPoint, and `execute`-style functions only by the EntryPoint or the account itself | Anyone calling `execute` directly drains the account; this remains the most common critical in smart-account audits |
| The signature is verified against the EntryPoint-supplied `userOpHash` (which binds chain ID and EntryPoint address), covering call data **and** gas/paymaster fields | Re-deriving a hash from selected fields leaves unsigned fields malleable: a bundler or attacker raises gas limits or swaps the paymaster and the account pays |
| Signature failure returns the failure value in packed `validationData` instead of reverting, and `validAfter`/`validUntil` are packed in the correct bit positions | Reverting breaks bundler simulation/gas estimation; swapped time fields silently create never-valid or always-valid operations |
| Validation obeys the ERC-7562 validation rules: no banned opcodes, no storage access outside the account's own (and associated) slots, no dependence on block environment that simulation cannot reproduce | Operations that validate in simulation but fail (or are banned by bundlers) on-chain; paymaster/account griefing of bundler infrastructure |
| Nonce handling uses the EntryPoint's nonce manager (including parallel nonce keys) rather than a hand-rolled counter that validation and execution can desynchronise | Replay of a signed operation, or permanent account lockout after a failed execution |
| Factory/`initCode` deployment is deterministic (CREATE2) and the counterfactual address cannot be squatted or initialised by a stranger with attacker-chosen owners | Funds sent to the undeployed account address are captured by whoever deploys it first with their own signer set |
| Paymaster `validatePaymasterUserOp` bounds sponsorship by policy (sender, target, value, rate) checked in validation, and its EntryPoint deposit/stake cannot be drained by operations that validate but revert in execution | Paymaster drain: the classic sponsored-gas bleed, where validation passes, execution burns gas, and the paymaster pays for attacker-chosen work |
| Session keys / scoped permissions encode target, selector, value cap, and expiry in the signed data, and revocation actually invalidates outstanding signed operations | A leaked or over-scoped session key becomes a full account key |

EIP-7702 (an EOA delegates to contract code; live since the Pectra
upgrade, May 2025). A type-`0x04` transaction carries signed
authorisation tuples `[chain_id, address, nonce, y_parity, r, s]`;
the EOA's code becomes the 23-byte delegation designator
`0xef0100 || delegate address`, and calls to the EOA then execute the
delegate's code in the EOA's own context — its balance, its storage,
`msg.sender` equal to the EOA. The delegation persists until the EOA
signs a new authorisation (delegating to the zero address clears it).

| Check | Failure it prevents |
|---|---|
| No audited contract treats `tx.origin == msg.sender`, `extcodesize == 0`, or "caller is an EOA" as a security boundary | All three assumptions are false for a delegated EOA, which runs arbitrary code while remaining `tx.origin`; reentrancy/flash-loan guards built on them are bypassed without any bug in the delegate |
| Delegate contracts are audited as code that will run with **many** EOAs' storage: initialisation is per-account, cannot be front-run on a fresh delegation, and storage layout cannot collide with a previous delegate's leftovers | An attacker initialises a victim's freshly delegated account with attacker owners, or a second delegation inherits poisoned storage from the first |
| Authorisation handling rejects `chain_id == 0` in wallet/protocol flows unless cross-chain delegation is explicitly intended | A chain-ID-zero authorisation is replayable on every chain supporting 7702 where the nonce matches; one phished signature delegates the EOA everywhere at once |
| Revocation and re-delegation are tested, including delegating to a contract that itself expects `delegatecall` semantics or immutable state | A delegate that reads its own immutables/storage behaves differently per EOA; a "revoked" account that still carries designator code is not revoked |
| Protocols that receive calls from EOAs (permit-style flows, claim contracts, allowlists) are re-tested with a delegated caller | Callback/reentrancy behaviour from an address the protocol classified as a plain user |

A complete, minimal delegation detector for fork tests and monitoring
(the designator prefix is the whole check; anything else is not a
7702 delegation):

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

library DelegationCheck {
    /// @notice True iff `account` carries an EIP-7702 delegation
    /// designator (0xef0100 || 20-byte delegate address).
    function isDelegated(address account) internal view returns (bool) {
        bytes memory code = account.code;
        if (code.length != 23) return false;
        return code[0] == 0xef && code[1] == 0x01 && code[2] == 0x00;
    }

    /// @notice The delegate address, or address(0) if not delegated.
    function delegateOf(address account) internal view returns (address) {
        if (!isDelegated(account)) return address(0);
        bytes memory code = account.code;
        address delegate;
        assembly {
            // Skip the 3-byte prefix; the next 20 bytes are the address.
            delegate := shr(96, mload(add(code, 35)))
        }
        return delegate;
    }
}
```

Verify the assembly offset before relying on it: `code` points at a
length word, so byte 0 of the designator is at `code + 32`, and the
delegate address occupies bytes 3..22, i.e. the top 20 bytes of the
word loaded at `code + 35` — hence `shr(96, ...)`. Test both
functions against a delegated EOA, a plain EOA, and a normal contract
on a fork; a detector that has only seen the happy path is not
evidence.


## Tooling

> [!TIP]
> Realistic Muse tooling for this skill: a terminal with the project's own toolchain. No invented utilities; every command below is documented behaviour of the named tool.

| Tool | What it actually does | Canonical use in this skill |
|---|---|---|
| Foundry `forge` | Builds Solidity projects, runs unit/fuzz/invariant tests, runs fork tests | `forge build`, `forge test`, `forge test --match-test <name> -vvvv` for traces |
| Foundry `cast` | CLI for chain interaction: ABI encoding, storage reads, calls against an RPC/fork | `cast storage <addr> <slot>` to read ERC-1967 slots; `cast call` for read-only state checks on a fork |
| Foundry `anvil` | Local EVM node with fork mode | `anvil --fork-url <rpc> --fork-block-number <n>` for interactive local-fork work |
| Slither (Crytic) | Static analyser for Solidity/Vyper with 90+ documented detectors and printers | `slither .` full run; `--detect <list>` targeted runs; `--print human-summary` etc. |
| `slither-check-upgradeability` | Slither companion checking upgradeability pitfalls | Mandatory for proxy systems |
| `slither-check-erc` | Slither companion checking ERC conformance claims | Token and vault reviews |
| Echidna (Crytic) | Property-based fuzzer: executes random transaction sequences against Solidity properties (`echidna_*` functions or assertions) | `echidna <file> --contract <name>`; assertion and property test modes; only true positives by design (a failed property is a real counterexample) |
| Medusa (Crytic) | Coverage-guided fuzzer, Echidna-compatible properties, parallel execution | Longer campaigns on large codebases |
| Halmos | Symbolic testing for Foundry tests (proves properties for all inputs within bounds) | Targeted arithmetic/property proofs where fuzzing is shallow |
| OpenZeppelin Contracts | Reference implementations: `ReentrancyGuard`, `AccessControl`, `Ownable2Step`, `ECDSA`, `SafeERC20`, `UUPSUpgradeable`, proxy suite | Diff hand-rolled equivalents against these; prefer them in remediation |
| OpenZeppelin Upgrades plugins | Validate upgrade safety and storage layout for Foundry/Hardhat | Storage-layout validation in Phase 8 |

### Slither detector quick map (all names are real Slither detectors)

| Detector | Class in this skill |
|---|---|
| `reentrancy-eth`, `reentrancy-no-eth`, `reentrancy-unchecked`, `reentrancy-benign`, `reentrancy-events` | T1 |
| `arbitrary-send-eth`, `arbitrary-send-erc20`, `unprotected-upgrade`, `suicidal`, `tx-origin` | T2, T7 |
| `controlled-delegatecall`, `delegatecall-loop` | T7 |
| `unchecked-lowlevel`, `unchecked-transfer`, `unchecked-send` | T4 |
| `weak-prng`, `timestamp` | T6 |
| `uninitialized-state`, `uninitialized-storage`, `uninitialized-local` | T2, T7 |
| `shadowing-state`, `shadowing-abstract`, `incorrect-equality`, `divide-before-multiply`, `incorrect-modifier`, `missing-zero-check`, `calls-loop`, `low-level-calls` | T3, T8, T10 |

Detector output is a lead, not a finding. A detector hit becomes a finding only after manual confirmation and, for High/Critical, a PoC.

### Foundry testing patterns used in this skill

| Pattern | Mechanism |
|---|---|
| Unit test | Plain `test_*` functions with `vm.prank`, `vm.expectRevert`, `vm.expectEmit` |
| Fuzz test | `testFuzz_*` with typed parameters; bound inputs with `bound()` rather than discarding with `vm.assume` where possible |
| Invariant test | `invariant_*` functions checked after each call in random sequences driven through handler contracts with ghost variables; configured under `[invariant]` in `foundry.toml` (runs, depth, fail_on_revert) |
| Fork test | `vm.createSelectFork("<rpc alias>", <block>)` in `setUp()`; block pinned for reproducibility |
| Impersonation on fork | `vm.prank`/`vm.startPrank` change the caller inside the local fork only |
| Time/block control | `vm.warp`, `vm.roll` for vesting, deadline, and TWAP-window tests |
| Balance seeding on fork | `deal()` for ETH/ERC-20 balances of test actors inside the fork |

### Tool limits to state in every report

| Tool | Known blind spot |
|---|---|
| Slither | Approximates program paths; complex business-logic and cross-contract economic flaws are out of reach; false positives require triage |
| Echidna/Medusa | Random exploration; absence of a counterexample is not proof; quality is bounded by the properties written |
| Foundry invariant | Same property-quality bound; handlers that over-constrain inputs silently shrink the explored space |
| Fork tests | Prove behaviour at one pinned block and state; they do not prove behaviour under future state |

## Evidence & reporting

Structure every finding as Evidence -> Finding -> Path.

### Evidence (collect before writing)

| Evidence type | Requirement |
|---|---|
| Code reference | File, contract, function, and line range at the audited commit |
| Tool output | Raw detector output plus the triage decision and reason |
| PoC | Runnable test file, the exact command to run it, fork block if any, and its output |
| Quantification | Balances/amounts before and after in the PoC; who loses, who gains, how much |
| Preconditions | Every condition the exploit needs, each marked realistic / unlikely / privileged |
| Negative evidence | For classes ruled out, the check performed (grep, detector, test) and its result |

### Finding (write in this shape)

| Field | Content |
|---|---|
| Title | Flaw class + location, e.g. "Cross-function reentrancy in `Vault.withdraw` via unguarded `claimRewards`" |
| Severity | Rating plus impact and likelihood stated separately |
| Classification | SWC ID and/or CWE where one genuinely applies; EIP where a standard defines the behaviour |
| Description | What the code does, why it is wrong, in plain language |
| Impact | Concrete consequence, quantified where a PoC exists |
| Recommendation | Minimal correct fix, with the pattern named (CEI, guard, SafeERC20, EIP-712 domain, etc.) |
| Status tracking | Client response, fix commit, re-review result |

### Path (the route from entry to impact)

| Element | Content |
|---|---|
| Entry point | The exact external function an attacker calls first |
| Preconditions | Balances, roles, timing, or state the attacker needs |
| Step sequence | Numbered calls, including callbacks/re-entry, each tied to code lines |
| Extraction/exit | How value leaves or becomes permanently locked |
| Why defences fail | Which existing check or guard was expected to stop this and why it does not |

### Report-level requirements

| Item | Requirement |
|---|---|
| Scope statement | Commit hash, in-scope and out-of-scope lists, compiler/build profile |
| Methodology | Phases actually performed, tools and versions, fuzz/invariant campaign parameters |
| Limitations | What was not covered: time bounds, excluded code, trusted-role assumptions, economic assumptions |
| Known issues | Issues the client disclosed beforehand, listed separately from new findings |
| Residual risk | Centralisation, oracle, and upgrade-key trust assumptions stated plainly |

## Defence notes

| Principle | Application |
|---|---|
| Checks-Effects-Interactions everywhere | No exceptions for "trusted" callees; trusted contracts call untrusted contracts |
| Prefer pull over push payments | Removes failed-call DoS and most payment reentrancy in one move |
| Defence in depth for reentrancy | CEI plus a guard plus pull pattern; any one alone has a known bypass shape |
| Use reference implementations | OpenZeppelin `ReentrancyGuard`, `ECDSA`, `SafeERC20`, `AccessControl`, proxy suite — hand-rolled crypto and guards are findings waiting to happen |
| Make privileged power explicit and slow | Timelocks and multisigs on upgrade and parameter roles; two-step ownership transfer |
| Bound every parameter | Fees, rates, and collateral factors with on-chain min/max, not just access control |
| Design the pause | A pause that stops value movement but never traps user withdrawals permanently; test the pause path |
| Invariants as living tests | The Phase 6 property suite ships with the code and runs in CI, not only during the audit |
| Assume a flash-loan-funded attacker | For any single-transaction analysis, assume the attacker has effectively unlimited capital for that transaction (flash loans, standardised by EIP-3156 and offered by major lending protocols, make this realistic); a defence that relies on "the attack is too expensive within one transaction" is not a defence |
| Verify the build that is deployed | Compare deployed bytecode/source verification against the audited commit; an audit of code that is not what is deployed is void |

## Common mistakes

| Mistake | Why it fails |
|---|---|
| Treating Slither output as the audit | Detectors find pattern bugs; the expensive bugs are logic and composition (T10) |
| Reporting detector hits without triage | False positives destroy report credibility and bury real findings |
| Guarding one function and not its state-sharing siblings | Cross-function reentrancy walks through the unguarded sibling |
| Believing `transfer`/`send` stipends prevent reentrancy | Outdated since EIP-1884 repricing; see T1 |
| Checking overflow only in pre-0.8 code | `unchecked` blocks, assembly, and casts reintroduce it in modern code (T3) |
| Signing messages with `abi.encodePacked` over multiple dynamic fields | Hash collisions across different inputs (T5) |
| Keying signature-replay protection on the signature bytes | Malleability produces a second valid signature for the same message (SWC-117) |
| Caching an EIP-712 domain separator forever | A chain split changes `chainId`; stale separators re-enable cross-chain replay (EIP-2612 caveat) |
| Diffing an upgrade by eye instead of by storage layout | Reordered variables corrupt state silently; layout diffs are mechanical and mandatory |
| Writing invariants after manual review only | Invariants written first steer review; written last, they mirror the reviewer's blind spots |
| Fuzz handlers that revert on most inputs | The campaign "passes" while exploring almost nothing; check handler success rates |
| PoC that only shows a revert | A revert shows a path exists, not impact; quantify balances |
| Fork PoC without a pinned block | Non-reproducible; state drifts and the evidence rots |
| Auditing a fork of a known protocol without diffing against upstream | Most fork bugs live in the diff |
| Ignoring token quirks because "we only support standard tokens" | Support is defined by what the code accepts, not by the documentation (T9) |
| Marking centralisation "informational" by default | A single upgrade key is a Critical-grade trust assumption; report it at its real weight |

## Worked walkthrough

A complete local audit of one flaw class — single-function reentrancy
(SWC-107) — from intake to remediation proof, entirely on a local
Foundry project. No fork, no live network, no real funds: the
"victim" and "attacker" are test contracts holding test ether.

**Intake.** Scope is one file, `src/Vault.sol`, at a recorded commit.
The invariant written before review (Phase 2) is: *no account can
withdraw more ether than it deposited, in any call sequence.* Manual
review of the only value-moving function finds the call-before-effect
shape immediately:

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract Vault {
    mapping(address => uint256) public balances;

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    function withdraw(uint256 amount) external {
        require(balances[msg.sender] >= amount, "insufficient");
        // FLAW: external call hands control to msg.sender while
        // balances[msg.sender] still shows the pre-withdrawal value.
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "transfer failed");
        balances[msg.sender] -= amount;
    }
}
```

**Proof of concept.** The attacker contract deposits 1 ether, then
re-enters `withdraw` from its `receive()` hook while the vault still
holds funds. The test quantifies impact in balances, per Phase 7 —
not merely "it did not revert":

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {Test} from "forge-std/Test.sol";
import {Vault} from "../src/Vault.sol";

contract Attacker {
    Vault public vault;
    constructor(Vault _vault) { vault = _vault; }

    function attack() external payable {
        vault.deposit{value: msg.value}();
        vault.withdraw(msg.value);
    }

    receive() external payable {
        if (address(vault).balance >= 1 ether) {
            vault.withdraw(1 ether);
        }
    }
}

contract VaultReentrancyTest is Test {
    Vault vault;
    Attacker attacker;
    address victim = makeAddr("victim");

    function setUp() public {
        vault = new Vault();
        attacker = new Attacker(vault);
        vm.deal(victim, 5 ether);
        vm.prank(victim);
        vault.deposit{value: 5 ether}();
        vm.deal(address(this), 1 ether);
    }

    function test_reentrancyDrainsVault() public {
        attacker.attack{value: 1 ether}();
        // Deposited 1 ether; anything above that is stolen value.
        assertGt(address(attacker).balance, 1 ether);
        assertEq(address(vault).balance, 0);
    }
}
```

```bash
forge build
forge test --match-test test_reentrancyDrainsVault -vvvv
# Expected on the flawed code: PASS (the flaw is proven), with the
# trace showing repeated withdraw() frames nested inside receive().
```

**Triage cross-check.** Slither is run and its `reentrancy-eth`
detector hit is recorded as *confirmed by PoC*, not reported on the
detector's authority alone:

```bash
slither . --detect reentrancy-eth,reentrancy-no-eth
```

**Remediation.** Checks-Effects-Interactions: decrement the balance
before the external call, so a re-entered call sees the true state
and fails the balance check. A reentrancy guard is defence in depth,
not a substitute for correct ordering:

```solidity
    function withdraw(uint256 amount) external {
        require(balances[msg.sender] >= amount, "insufficient");
        balances[msg.sender] -= amount;              // effect first
        (bool ok, ) = msg.sender.call{value: amount}("");  // then interaction
        require(ok, "transfer failed");
    }
```

**Remediation proof.** The same test is re-run against the fixed
code. It must now fail its drain assertions — the attacker recovers
exactly its 1 ether and the victim's 5 ether remains — so the test
is inverted into a regression test asserting the invariant directly:

```solidity
    function test_fixedVaultPreservesInvariant() public {
        attacker.attack{value: 1 ether}();
        assertEq(address(attacker).balance, 1 ether);
        assertEq(address(vault).balance, 5 ether);
    }
```

```bash
forge test --match-test test_fixedVaultPreservesInvariant -vvvv
# Expected on the fixed code: PASS. The original drain test now
# FAILS, which is the remediation evidence; keep both in the report.
```

**Finding written up.** Title: "Single-function reentrancy in
`Vault.withdraw` (SWC-107)". Evidence: commit, line range, Slither
hit, PoC trace, balances before/after (vault 6 ether → 0; attacker
1 ether in, 6 ether out). Path: deposit → withdraw → `receive()`
re-entry → repeat until empty. Severity: Critical (direct loss,
unprivileged), with impact and likelihood stated separately.
Residual note: the fix is verified for this function; sibling
functions sharing `balances` must be checked for the cross-function
variant before the class is closed.

## Self-check

- [ ] Scope, commit hash, and authorisation are recorded before any active step.
- [ ] Every entry point was enumerated and classified for caller, value, state writes, and external calls.
- [ ] Every flaw-class table in Techniques was either exercised or explicitly ruled out with the check recorded.
- [ ] Every Slither detector hit has a triage decision with a reason.
- [ ] Invariants were written before deep manual review and converted into executable properties.
- [ ] Every High/Critical finding has a runnable PoC on a local fork or local deployment, with quantified impact.
- [ ] Every PoC was re-run against fixed code during re-review, or the report states that re-review has not happened.
- [ ] Upgradeable systems received a storage-layout diff and a fork-simulated upgrade.
- [ ] No transaction was broadcast to a live network and no live protocol was interacted with.
- [ ] Severity ratings state impact and likelihood separately.
- [ ] Limitations, excluded scope, and trust assumptions are stated in the report.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Standards and official documentation:

| Source | Used for |
|---|---|
| Solidity documentation, Security Considerations (docs.soliditylang.org) | Reentrancy definition, Checks-Effects-Interactions, fail-safe guidance |
| Solidity documentation, versioned release notes and known-bugs lists | SWC-102 outdated-compiler checks, EIP-6780-era semantics notes |
| EIP-1967: Proxy Storage Slots | Proxy/admin/beacon slot values in T7 |
| EIP-1822: Universal Upgradeable Proxy Standard | UUPS pattern in T7 |
| EIP-712: Typed Structured Data Hashing and Signing | Signature domain separation in T5 |
| EIP-2612: Permit Extension for EIP-20 Signed Approvals | Permit behaviour and fork-replay caveat in T5 |
| EIP-1271: Standard Signature Validation Method for Contracts | Contract-signer validation in T5 |
| EIP-3156: Flash Loans | Flash-loan interfaces and the funded-attacker assumption |
| EIP-1884: Operation Cost Increases | Outdated 2,300-stipend assumption in T1/T11 |
| EIP-1153: Transient Storage | Transient reentrancy guards in T11 |
| EIP-6780: SELFDESTRUCT Only in Same Transaction | T2/T8/T11 semantics |
| EIP-2535: Diamonds, Multi-Facet Proxy | Diamond pattern row in T7 |
| EIP-1167: Minimal Proxy Contract | Clone row in T7 |
| ERC-4626: Tokenized Vault Standard | Share-math and inflation surface in T3/T9 |

Registries and practitioner knowledge bases:

| Source | Used for |
|---|---|
| SWC Registry (Smart Contract Weakness Classification, swcregistry.io) | SWC-100 to SWC-136 anchors throughout. Note: the registry has not been actively maintained since about 2020; IDs remain the common vocabulary but newer classes (read-only reentrancy, ERC-4626 inflation) postdate it and are anchored to incident literature instead |
| CWE (MITRE) | CWE-190, CWE-191, CWE-347, CWE-362, CWE-400, CWE-703, CWE-862, CWE-863 cross-references |
| Consensys Diligence, Smart Contract Best Practices | CEI, pull payments, reentrancy guidance. Note: the guide itself now states it is no longer actively maintained and points readers to newer field guides — its core patterns remain canonical |
| Trail of Bits, Building Secure Contracts | Workflow, token integration checklist, property-documentation doctrine, upgradeability checks |
| Trail of Bits / Crytic, Slither, Echidna, Medusa documentation | Detector names, printer names, fuzzer behaviour in Tooling |
| OpenZeppelin Contracts and Upgrades documentation | Proxy patterns, `ReentrancyGuard`, `ECDSA`, `SafeERC20`, `_disableInitializers`, storage-gap and layout guidance |
| Foundry Book (getfoundry.sh) | Fuzz, invariant, fork testing semantics and cheatcodes in Tooling |
| ethereum.org, Guide to Smart Contract Security Tools | Comparative framing of static analysis vs fuzzing vs symbolic execution |

Incident record (each cross-checked against at least two credible reports):

| Incident | Primary reporting relied on |
|---|---|
| The DAO, June 2016 (~3.6M ETH; hard fork at block 1,920,000) | Contemporary Ethereum Foundation and community post-mortems; SEC DAO Report (2017) for the institutional record |
| Parity multisig library, July 2017 (~$30M drained) and November 2017 (~$280M frozen) | Parity's own incident disclosures and contemporary security-press coverage |
| BEC token overflow, April 2018 | Exchange and security-firm disclosures of the `batchTransfer` overflow |
| Cream Finance, August 2021 (~$18.8M, token-hook reentrancy) | Cream post-mortem and PeckShield analysis |
| Curve/Vyper, July 2023 (~$62-73M across pools; Vyper 0.2.15/0.2.16/0.3.0 lock defect) | Vyper's disclosure of the compiler defect, Curve's statements (including its correction of the early "read-only" label), LlamaRisk post-mortem |
| Euler Finance, March 2023 (missing health check on a collateral-reducing function) | Euler post-mortem, CertiK and BlockSec analyses — used here only for the T10 consistency lesson |

Contradictions and currency notes:

| Point | Resolution used in this skill |
|---|---|
| "Read-only reentrancy caused the Curve 2023 losses" vs "the Vyper lock malfunctioned" | Both classes are real, but July 2023 Curve losses were the compiler lock defect; Curve publicly corrected the read-only label. The skill teaches them as separate variants |
| "Solidity 0.8 solved arithmetic bugs" vs continued arithmetic findings | Resolved in T3: checked arithmetic is default, but `unchecked`, assembly, casts, and rounding keep the class alive |
| "`transfer` is the safe way to send ETH" vs current guidance | Outdated; EIP-1884 broke the stipend assumption and current Solidity guidance prefers `call` with CEI |
| SWC Registry as a live standard | It is a frozen registry (unmaintained since ~2020); used as vocabulary, supplemented by incident literature and the OWASP Smart Contract Top 10 for newer classes |

Cross-source synthesis applied in this skill: the Phase 2 invariant list is deliberately written before manual review (Trail of Bits doctrine) and then used three times — as the manual-review checklist for T10, as the Echidna/Foundry property suite in Phase 6, and as the regression suite for upgrade simulation in Phase 8. No single source prescribes that exact triple use; it is the combination of the building-secure-contracts workflow, the Foundry invariant-testing model, and standard upgrade-review practice.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| Solidity documentation — Security Considerations | https://docs.soliditylang.org/en/latest/security-considerations.html | Reentrancy, Checks-Effects-Interactions and fail-safe guidance |
| EIP-712: Typed structured data hashing and signing | https://eips.ethereum.org/EIPS/eip-712 | Domain separation fields audited in T5 |
| EIP-2612: Permit Extension for EIP-20 Signed Approvals | https://eips.ethereum.org/EIPS/eip-2612 | Permit semantics and fork-replay caveat |
| EIP-1967: Proxy Storage Slots | https://eips.ethereum.org/EIPS/eip-1967 | Implementation/admin/beacon slot values in T7 |
| EIP-1822: Universal Upgradeable Proxy Standard (UUPS) | https://eips.ethereum.org/EIPS/eip-1822 | UUPS upgrade location and proxiableUUID check |
| ERC-4626: Tokenized Vault Standard | https://eips.ethereum.org/EIPS/eip-4626 | Share/asset conversion surface for inflation and rounding review |
| SWC Registry | https://swcregistry.io/ | SWC-100–SWC-136 vocabulary; frozen registry, supplemented by incident literature |
| Trail of Bits — Building Secure Contracts | https://github.com/crytic/building-secure-contracts | Property-first workflow, token-integration and upgradeability checklists |
| Crytic — Slither | https://github.com/crytic/slither | Detector and printer names; triage every hit manually |
| Foundry Book | https://book.getfoundry.sh/ | forge/cast/anvil, fuzz, invariant and fork-test semantics and cheatcodes |
| OpenZeppelin Contracts documentation | https://docs.openzeppelin.com/contracts/ | Reference guards, SafeERC20, ECDSA, access control and proxy patterns |
| Crytic — Echidna | https://github.com/crytic/echidna | Property-based fuzzing model and counterexample discipline |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
