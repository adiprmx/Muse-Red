---
name: defi-protocol-attacks
description: Analyse DeFi protocol attack surfaces — oracle manipulation, flash-loan-funded exploits, MEV, governance takeover, AMM invariant abuse and bridge failures — as audit and defence work grounded in real incidents, tested only on local forks; use when reviewing a DeFi protocol's economic security.
---

# DeFi Protocol Attacks

Attack-surface analysis of decentralised finance protocols, framed as audit and defence: how real protocols actually lost money, the invariants each attack broke, and how to test for the same shapes on local forks before deployment.

## Overview

**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd> — defi-protocol-attacks

| Item | Detail |
|---|---|
| Primary target | DeFi protocols: lending markets, AMMs/DEXs, vaults, stablecoins, governance systems, bridges |
| Primary method | Incident-grounded analysis: reconstruct real attacks, extract the broken invariant, test the audited protocol for the same shape |
| Primary output | Economic-security findings with fork-based proof of concept, quantified impact, and defence specification |
| Core assumption | The attacker is capital-unconstrained within a single transaction (flash loans), patient across blocks, and reads all public code and mempool data |
| Classification anchors | Broken invariant first; incident name and date second; generic labels ("oracle attack") last and never alone |
| Testing boundary | Local forks and testnets only; never interaction with a live protocol |
| Historical spine | bZx (Feb 2020), Harvest (Oct 2020), Cream (2021), Beanstalk (Apr 2022), Mango (Oct 2022), Euler (Mar 2023), the 2022 bridge losses (Ronin, Wormhole, Nomad, Harmony) |

Why this skill exists separately from single-contract audit: most nine-figure DeFi losses were not single-line coding bugs. They were compositions — individually plausible functions, oracles, and incentives that together let an attacker move value out. Euler Finance (March 2023, about $197M) was exploited entirely through public functions used in an unintended sequence; no function reverted and no access control failed. Mango Markets (October 2022, about $114M) involved no code bug at all by the protocol's own account: the oracle reported prices correctly from markets too thin to trust.

> **The principle:** Auditing DeFi therefore means auditing economic invariants and trust assumptions, not only code correctness.

### The four questions every analysis answers

| # | Question |
|---|---|
| 1 | What does the protocol believe about the outside world (prices, liquidity, voter stake, cross-chain messages), and who can make that belief false, at what cost? |
| 2 | Which invariant, if broken for one transaction or one block, converts directly into extractable value? |
| 3 | What capital, position, or role does the attack need, and can a flash loan or a public mempool supply it? |
| 4 | After the attack transaction, what does the protocol's own accounting say happened — does any internal check notice? |

### Loss accounting discipline

Incident figures in this skill follow a strict convention, because published numbers routinely conflate three different quantities:

| Quantity | Meaning | Example |
|---|---|---|
| Protocol loss | Total value removed or destroyed at the protocol level | Beanstalk, April 2022: about $182M in protocol value lost |
| Attacker profit | What the attacker actually kept after repaying loans and price collapse | Beanstalk: about $76M converted to ETH |
| Recovered/returned | Funds later returned, negotiated back, or seized | Euler: substantially all recoverable funds returned by April 2023 after on-chain negotiation |

Where sources disagree on a figure, this skill gives the range and says why (usually token-price valuation timing), rather than picking a number silently. Ronin is the standard example: reported as roughly $540M-$625M depending on when the stolen ETH/USDC is valued; the mechanism (5 of 9 validator keys) is not in dispute.

### Attacker capability model

| Capability | Realistic? | Basis |
|---|---|---|
| Borrow tens to hundreds of millions for one transaction, repaying in the same transaction | Yes | Flash loans (Aave, Balancer, Uniswap flash swaps, MakerDAO flash mint, EIP-3156 standardised interface); bZx's attacker used a 10,000 ETH dYdX flash loan in February 2020 |
| See every pending public transaction and act before it | Yes | Public mempool; MEV searcher infrastructure is industrialised |
| Control transaction ordering within a block they build/propose | Yes, for builders/proposers | Proposer-builder separation via MEV-Boost; the April 2023 rogue-validator incident showed a proposer unbundling and sandwiching MEV bots for about $25M |
| Move a thin market's spot price by multiples | Yes | Mango: MNGO oracle price rose more than 13x in about 30 minutes (CFTC complaint figures) |
| Sustain a manipulated price across many blocks | Expensive and usually unnecessary | Most attacks need the false belief to survive only until the protocol acts on it |
| Compromise off-chain keys if they are badly held | Yes | Ronin (social engineering), Harmony Horizon bridge (2-of-4 multisig keys, June 2022, about $100M) |
| Break standard cryptography (ECDSA, keccak) | No | No incident in this skill's corpus required it; signature failures were verification-logic failures (Wormhole) |

## When to use

| Trigger | Use this skill? |
|---|---|
| Economic-security review of a lending, DEX, vault, stablecoin, or bridge protocol before launch | Yes |
| Review of a protocol change touching oracles, collateral factors, liquidation, governance, or bridge verification | Yes |
| Reconstructing a public incident to check whether a client's protocol has the same shape | Yes |
| Designing oracle, liquidation, governance, or bridge defences and needing the failure catalogue | Yes |
| Building fork PoCs of historical attack shapes against a client's own code | Yes — local fork only |
| Post-incident analysis for a client whose protocol was attacked | Yes — with the client's authorisation recorded |
| Executing any of these patterns against a live protocol | Never — see Authorization & scope |
| Single-contract code review with no economic surface | Use a contract-audit workflow instead; this skill assumes composability and markets |
| Solana/Move/Aptos protocol review | Partially — the invariant thinking transfers (Mango was Solana), but tooling and some primitives here are EVM-specific; say so in the report |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Complete all rows before any active step:

| Gate item | Record before starting |
|---|---|
| Target | Protocol, repositories, commit hashes, deployed addresses, chains in scope |
| Scope | Which mechanisms are in scope: oracle, lending, AMM, governance, bridge, liquidation, token |
| Permission | Protocol owner's engagement, or a public bug-bounty scope covering the target and the testing method |
| Environment | Local fork pinned to a stated block, or testnet. Fork state is evidence; nothing is broadcast |
| Historical material | Public post-mortems and on-chain records of past incidents are research material; reproducing an attack shape is done only against the client's code or a local copy of historical code on a local fork |
| Stop condition | If analysis reveals an apparently live, exploitable flaw in a production protocol, stop and notify the owner/bounty programme through its stated channel; do not demonstrate on mainnet |

Hard rules:

| Rule | Reason |
|---|---|
| Never execute an attack pattern against a live protocol, even "to check" | A check that moves value is an exploit; a check that does not move value proves nothing the fork cannot |
| Never use real funds beyond testnet/fork simulation | Fork impersonation and `deal()` exist precisely so real funds are unnecessary |
| Historical incident reconstruction uses public data only | Post-mortems, court filings, and on-chain records are public; private keys, leaked material, and non-public exploit code are not research inputs |
| Treat live governance systems as out of bounds for experimentation | Submitting test proposals or votes to a live DAO is an interaction with a live protocol |
| Report attacker-profit and protocol-loss figures with their sources | Unattributed loss numbers are how wrong figures become canonical |

## Workflow

```mermaid
flowchart LR
    A["1 · Protocol decomposition"] --> B["2 · Invariant extraction"] --> C["3 · Attack-surface sweep"] --> D["4 · Historical shape matching"] --> E["5 · Fork proof of concept"] --> F["6 · Defence specification and residual risk"]
```

### Phase 1 — Protocol decomposition

| Step | Action | Output |
|---|---|---|
| 1.1 | Map the protocol's mechanisms: where value enters, where it is priced, where it can leave | Mechanism map |
| 1.2 | List every external belief the protocol holds: prices, rates, votes, cross-chain messages, keeper reports | Belief inventory |
| 1.3 | For each belief, record its source, its update cadence, and who can influence it | Belief-source table (feeds Phase 3) |
| 1.4 | List every privileged role and every governance-controlled parameter | Control matrix |
| 1.5 | Record TVL distribution across pools/markets — attack value concentrates where liquidity does | Exposure map |

### Phase 2 — Invariant extraction

| Step | Action | Output |
|---|---|---|
| 2.1 | Write the solvency invariant: claims on the protocol never exceed assets plus explicitly-designed bad-debt handling | Invariant list |
| 2.2 | Write the pricing invariant: no internal price can deviate from realisable market value by more than a stated bound, for any single transaction | Invariant list |
| 2.3 | Write the governance invariant: voting power at execution reflects stake held before the proposal, never stake acquired in the execution transaction or borrowed | Invariant list |
| 2.4 | Write the bridge invariant: assets released on the destination never exceed assets verifiably locked/burned on the source | Invariant list |
| 2.5 | Write per-mechanism invariants (AMM invariant behaviour, liquidation solvency, vault share conservation) | Invariant list |

### Phase 3 — Attack-surface sweep

Work Techniques T1-T8 in order. For each surface, either produce a candidate attack path or record the defence that closes it, with evidence. "We did not look" is not an outcome.

### Phase 4 — Historical shape matching

| Step | Action |
|---|---|
| 4.1 | For each incident in the T9 case tables whose mechanism class matches an in-scope mechanism, map the incident's steps onto the client's design |
| 4.2 | Note every step where the client's design differs, and whether the difference actually breaks the attack chain or merely renames it |
| 4.3 | Carry forward every chain that survives mapping as a Phase 5 test target |

### Phase 5 — Fork proof of concept

| Step | Action |
|---|---|
| 5.1 | Build the attack on a local fork at a pinned block, using the client's deployed code (or local deployment of the audited commit) |
| 5.2 | Fund the attacker realistically: flash loan from a fork-live lender, or `deal()` capped at a stated, market-plausible amount — and record which |
| 5.3 | Execute the full chain in one transaction where the historical shape was atomic; multi-block shapes are staged with `vm.roll`/`vm.warp` |
| 5.4 | Assert profit quantitatively: attacker balance delta minus flash-loan fees and gas, and protocol loss, both printed |
| 5.5 | Re-run against the defended code and show the chain breaks, and at which step |

### Phase 6 — Defence specification and residual risk

| Step | Action |
|---|---|
| 6.1 | For each confirmed path, specify the defence at the layer that actually closes it (oracle source, invariant check, governance timing, verification logic) |
| 6.2 | Cost the defence: gas, latency, capital efficiency, user friction — defences that protocols will not adopt are documented as residual risk, not as fixes |
| 6.3 | State what remains attackable and by whom (e.g., "a patient attacker with $X across N blocks") — quantified residual risk is a deliverable, not an admission of failure |

## Techniques

### T1. Price-oracle manipulation

An oracle attack makes the protocol act on a price the attacker chose. The defence question is never "is the oracle decentralised?" but "what does it cost to move this number, for how long, and what value can be extracted while it is moved?"

Oracle source taxonomy:

| Source type | Manipulation shape | Historical anchor | Defence shape |
|---|---|---|---|
| Single DEX spot price | Flash-loan-funded swap moves the pool; protocol reads the moved price in the same transaction | bZx second attack, 18 Feb 2020: sUSD price pumped on Uniswap/Kyber, then used as bZx's borrowing oracle | Never consume spot prices from a pool the reader's counterparty can move atomically |
| DEX TWAP (Uniswap V2 cumulative price; V3 TWAP via `observe`) | Sustained manipulation across the TWAP window; cost grows with window length and pool liquidity | Generalised form of the spot attack; cost model is the defence | Window long enough that manipulation cost exceeds extractable value; liquidity-aware |
| Vault/share price (`pricePerShare`, ERC-4626 `convertToAssets`) | Donation inflates total assets without minting shares; share price jumps atomically | Cream, 27 Oct 2021: about $130M; attacker donated to the yUSD vault to roughly double its share price, then borrowed against inflated crYUSD collateral | Internal accounting, donation-resistant share math, independent price cross-check |
| Self-referential price (protocol prices its own token from its own market) | Attacker trades on the protocol's own venue to reprice collateral and unrealised PnL | Mango, 11 Oct 2022: MNGO perpetual priced from thin spot venues including the protocol's own ecosystem; unrealised profit became borrowable collateral | Haircuts scaled to market depth; no borrowing against unrealised PnL of an illiquid self-priced asset |
| Centralised-exchange / aggregator feed (Chainlink and peers) | Feed-level attacks are rare; the realistic failures are staleness, wrong decimals, missing bounds, and L2 sequencer downtime | Compound, 26 Nov 2020: DAI price reported from a single exchange source (Coinbase Pro) spiked to about $1.30, triggering roughly $89M in liquidations — a feed-plumbing failure, not a contract bug | Check `updatedAt` staleness, enforce sanity bounds/min-max, use the L2 sequencer-uptime feed where applicable, aggregate multiple sources |
| LP-token pricing | Pricing an LP token from pool reserves ratio lets reserve manipulation reprice the LP token | Cream-era "wrappable token" pricing; Cream suspended such collateral after October 2021 | Price LP tokens from underlying prices and invariant math (fair-reserve pricing), not raw reserve ratios |
| Rate/exchange-rate oracles (staking derivatives, interest indices) | Donation or reserve manipulation moves an exchange rate used as a price | Same family as vault share price | Prefer protocol-reported rates with bounds; cross-check against market price |
| Fixed/hard-coded price | Price never updates; arbitrage and bad debt accumulate when the real price moves | Multiple minor incidents; class is design-level | Treat as a finding whenever the asset's real price can move materially |

Oracle review procedure:

| Step | Action |
|---|---|
| 1 | For every price the protocol consumes, record: source, update trigger, staleness bound, decimal scaling, and the exact code path that reads it |
| 2 | Compute manipulation cost: liquidity of the source market vs value extractable at the moved price (Phase 1 exposure map) |
| 3 | Check for atomicity: can the price be moved and consumed in the same transaction? If yes, a flash loan funds the move |
| 4 | Check bounds: does the consumer reject prices outside a sanity band, pause on deviation, or compare two independent sources? |
| 5 | Check staleness handling on every feed read; check behaviour when the feed has not updated (weekends do not exist on-chain, but feed outages do) |
| 6 | Fork-test: move the source price with a flash-loan-funded swap and attempt the protocol action that consumes it |

Contradiction in the literature, resolved: Cream October 2021 is filed by DefiLlama and most post-mortems as "oracle manipulation," but researcher Mudit Gupta argued Cream's pricing was *correct* throughout — the yUSD vault genuinely was worth more per share after the donation — and classified it as market manipulation. Both framings identify the same defect: the protocol accepted an atomically manufacturable share price as collateral value. This skill classifies by broken invariant (T-phase), not by the label a post-mortem chose.

### T2. Flash-loan-funded attack patterns (analysis framework)

A flash loan is an uncollateralised loan that must be repaid within the same transaction or the whole transaction reverts (standardised interface: EIP-3156; major sources: Aave flash loans, Balancer flash loans, Uniswap V2/V3 flash swaps, MakerDAO flash mint for DAI). Flash loans are not a vulnerability. They are a capital primitive that converts "an attacker would need $100M" from a defence into a non-defence. Every pattern below is analysed as: capital step -> belief-corruption step -> extraction step -> repayment step.

| Pattern | Capital step | Belief corrupted | Extraction | Canonical incident |
|---|---|---|---|---|
| Oracle pump-and-borrow | Flash-borrow asset A | DEX spot price of collateral | Borrow maximum against inflated collateral, abandon position | bZx, Feb 2020 (both attacks) |
| Share-price donation | Flash-borrow underlying | Vault `pricePerShare` | Borrow against inflated share collateral | Cream, Oct 2021 |
| Governance capture | Flash-borrow governance-eligible assets | Vote share at execution time | Pass and execute a proposal transferring protocol funds | Beanstalk, Apr 2022 |
| Self-liquidation arbitrage | Flash-borrow to build a leveraged position | Account health after a function that reduces collateral without a health check | Liquidate own position at a discount from a second account | Euler, Mar 2023 |
| Arbitrage/liquidation racing (benign-to-neutral) | Flash-borrow to arbitrage or liquidate | None — price alignment | Keep the spread | Everyday MEV; included so analysts do not misclassify normal flash-loan use as an attack |
| Curve-pool imbalance manipulation | Flash-borrow stablecoins | A stable pool's internal exchange rate via repeated swap/deposit imbalance | Extract the rate discrepancy from a dependent protocol | Harvest Finance, 26 Oct 2020: about $24M extracted via flash-loaned USDT/USDC swaps on Curve's Y pool manipulating the share price Harvest used |
| Multi-protocol composition | Flash-borrow once | A chain of beliefs across protocols in one transaction | Final protocol in the chain pays out | bZx first attack chained dYdX, Compound, Kyber, Uniswap, and bZx in one transaction — composability itself is the surface |

Flash-loan analysis procedure for any audited function:

| Step | Question |
|---|---|
| 1 | If the caller had unlimited capital for exactly one transaction, what does this function let them do? |
| 2 | Does any price, rate, share value, vote weight, or health factor read inside this call depend on state the same caller can set earlier in the transaction? |
| 3 | Does the protocol charge for the belief it consumes (TWAP delay, snapshot delay, health check after every state reduction)? |
| 4 | Does repayment logic in any callback validate initiator, lender, asset, and amount (EIP-3156 `onFlashLoan` discipline)? |
| 5 | What is the attacker's net after flash-loan fees (typically basis points) and gas? If positive on a fork PoC, the path is confirmed, not theoretical |

Outdated defence warning: "the attack requires too much capital" and "the attack must happen in one block, so it is impractical" are both pre-2020 reasoning. Flash loans removed the first; multi-block variants (Cream's attack spanned preparation across addresses) weaken the second. The surviving defences are delays (snapshots, TWAPs, timelocks), bounds, and invariant checks — mechanisms that make the corrupted belief unusable even when it is cheap to create.

### T3. MEV surfaces (maximal extractable value)

MEV is value extractable by including, excluding, or reordering transactions within a block, beyond block reward and priority fees (ethereum.org definition). For a protocol analyst, MEV is a design input: any profitable ordering response to a pending transaction will be found and automated.

| MEV shape | Mechanism | Who is harmed | Protocol-level defence |
|---|---|---|---|
| Front-running | Searcher copies or anticipates a pending transaction and executes first with higher priority | The pending transaction's sender | Commit-reveal for sensitive reveals; private transaction submission; batch designs |
| Sandwich attack | Buy before a large victim swap, let it execute at the worst price inside its slippage tolerance, sell after | The swapper; profit bounded by the victim's slippage setting and pool convexity (constant-product price impact) | Tight default slippage, private routing (Flashbots Protect-style RPCs), batch auctions (CoW Protocol model), MEV rebates |
| Back-running / atomic arbitrage | Searcher executes immediately after a price-moving transaction to realign prices | Generally benign; keeps prices consistent | None needed; do not design assuming it will not happen |
| Liquidation racing | Liquidators compete (priority gas auctions / builder bids) to liquidate underwater positions first | Protocol if liquidation incentives are miscalibrated; borrowers if cascades overshoot | Partial liquidations, Dutch-auction liquidation, backstop liquidity, sane close factors |
| Just-in-time (JIT) liquidity | Searcher adds concentrated liquidity (Uniswap V3) around a large swap for one block and removes it after | LPs (fee dilution); swappers roughly neutral | Protocol-owned liquidity design; fee tiers; awareness in LP-facing docs |
| Long-tail / cross-domain MEV | Ordering power across rollups/bridges and delayed sequencing | Users of the slower domain | Sequencer design; encrypted mempools; this is an open research area — report as residual risk, not solved |
| Proposer/builder abuse | A block proposer unbundles private bundles and sandwiches the searchers themselves | Searchers; trust in relays | Relay patches followed the April 2023 incident (about $25M taken from MEV bots by a rogue validator); protocol users should treat PBS infrastructure as a trust assumption |
| Oracle-update MEV | Acting on a known impending oracle update (front-running liquidations or trades around the update) | Borrowers and traders | Update cadence design; deviation thresholds; liquidation grace mechanics |

MEV review procedure for a protocol:

| Step | Action |
|---|---|
| 1 | List every user transaction type whose pending visibility creates a profitable response (swaps, liquidations, claims, settlements, oracle updates) |
| 2 | For each, identify who captures the value today and whether the protocol's parameters (slippage defaults, liquidation bonus, auction design) set the size of the prize |
| 3 | Check whether the protocol offers or documents a private-submission path for sensitive flows |
| 4 | Treat any in-protocol auction (liquidations, dutch auctions, rebases) as an MEV market and analyse its bidding dynamics |
| 5 | Record irreducible MEV as residual risk with an estimated magnitude, not as a fixable finding |

Terminology note: MEV originally stood for "miner extractable value"; post-Merge it is "maximal extractable value" because extraction is by searchers, builders, and proposers, not miners. Sources using the old expansion are pre-Merge or quoting pre-Merge work — a dating signal when assessing a source's currency.

### T4. Governance attacks

Governance is an attack surface wherever token-weighted voting can move funds, change parameters, or upgrade code. The core invariant: execution-time voting power must reflect stake that existed before the proposal and cannot be manufactured inside the attack.

| Attack shape | Mechanism | Incident / anchor | Defence |
|---|---|---|---|
| Flash-loaned voting power | Borrow governance-eligible assets, vote, execute, repay — all atomically or within the voting window | Beanstalk, 17 Apr 2022: flash loans of roughly $1B in stablecoins from Aave were converted to BEAN LP positions, giving about two-thirds of Stalk voting power; the `emergencyCommit` path executed a proposal transferring protocol funds; protocol loss about $182M, attacker profit about $76M | Voting power snapshotted at proposal creation (or earlier); execution delay longer than any loan; vote-escrow/locking that cannot be satisfied by borrowed assets |
| Vote buying / bribery | Open markets for votes (the "Curve wars" bribe ecosystem is the benign-visible form) | Design-level; bribe platforms are public | Quorum and timelock design; treat as an economic assumption to document, not a bug to patch |
| Low-quorum capture | Small turnout lets a modest holder pass proposals | Recurring minor incidents across small DAOs | Quorum floors, timelocks, guardian veto for treasury-moving proposals |
| Proposal payload deception | Benign-looking proposal text with a malicious execution payload (e.g., a decoy proposal beside the real one) | Beanstalk used a decoy proposal (a donation proposal) alongside the malicious BIP-18 | Payload review tooling; simulation of execution effects before voting closes; human-readable call decoding |
| Timelock bypass | Emergency paths, admin keys, or a second execution route that skips the delay | Design review item in every governance audit | Enumerate every path that can execute governance effects; all must pass the same delay |
| Governance token distribution capture | Insider/VC concentration makes "decentralised" voting a single party | Design review | Report concentration as a trust assumption with on-chain evidence |
| Treasury-only quorum games | Voting with treasury or protocol-owned tokens | Design review | Exclude protocol-controlled tokens from quorum and voting |

Governance review procedure:

| Step | Action |
|---|---|
| 1 | Trace a proposal end-to-end in code: creation requirements, voting-power snapshot block, quorum, delay, execution path, cancellation path |
| 2 | Identify the exact block whose balances determine voting power; test on a fork whether flash-acquired assets count |
| 3 | Enumerate emergency and admin paths that can achieve the same effects without a vote |
| 4 | Simulate the malicious-proposal execution on a fork and inspect state changes, not proposal text |
| 5 | Check whether newly introduced assets/positions are governance-eligible immediately (Beanstalk's flaw centred on newly introduced Curve LP silos whose voting value a flash loan could manufacture) |

### T5. Liquidity and AMM invariant abuse

An AMM's invariant is its solvency rule. Attacks in this family do not break the math; they make the protocol (or a protocol that trusts the AMM) act on a state the invariant permits but economics forbids.

Core invariant shapes:

| AMM design | Invariant | Abuse angle |
|---|---|---|
| Constant product (Uniswap V2 style) | `x * y = k` | Spot price is a reserve ratio — trivially movable in one transaction (see T1); `sync`/`skim` discrepancies between actual and recorded reserves |
| Concentrated liquidity (Uniswap V3) | Liquidity within tick ranges; price moves tick by tick | Thin ranges = extreme local price moves; JIT liquidity (T3); TWAP from `observe` depends on range liquidity |
| StableSwap (Curve) | Amplified invariant between constant-sum and constant-product | Imbalance attacks: deposit/withdraw asymmetry and rate manipulation propagate to every protocol pricing LP tokens or pool exchange rates from the pool (Harvest, T2) |
| Weighted pools (Balancer) | Weighted geometric mean invariant | Spot price from balances is manipulable; Balancer's own guidance treats spot price as unsafe as an oracle without protections |
| Order-book / hybrid DEX | Matching-engine rules | Self-trading and wash positions to reprice a self-referential market (Mango's two accounts traded with each other) |

Specific abuse patterns:

| Pattern | Mechanism | Defence / check |
|---|---|---|
| Reserve-ratio price consumption | A lending or vault protocol reads AMM reserves as a price | T1 defences; this is the single most repeated root cause in the incident corpus |
| Donation to a pool/vault | Direct transfer changes balances without minting claims, moving reserve-derived prices and share prices | Internal accounting independent of raw balances; donation-resistant pricing |
| First-depositor (inflation) attack on vaults | First depositor mints 1 wei of shares, donates a large amount, subsequent depositors' shares round to zero or near-zero | Virtual shares/assets offset (OpenZeppelin ERC-4626 pattern), dead shares, minimum initial deposit |
| Rounding-direction abuse | Repeated deposit/withdraw cycles harvest rounding that consistently favours the user | Rounding must always favour the protocol; fuzz round-trip cycles and assert no net gain |
| Fee-accrual skim | Fees or rewards accrue to a manipulable snapshot | Accrual checkpoints independent of instantaneous balances |
| Liquidity-removal price cascade | Attacker removes liquidity to thin a market, then manipulates the now-cheap price against a consumer protocol | Consumer-side liquidity checks; deviation bounds |
| Imbalanced deposit/withdraw (Curve-style) | Single-sided operations at manipulated imbalance extract the pool's balancing incentive | Slippage bounds; review bonus/penalty parameters under adversarial imbalance |
| Empty/near-empty market bootstrapping | New markets with trivial liquidity are priced as if deep | Liquidity minimums before a market can serve as collateral or price source |

AMM review procedure:

| Step | Action |
|---|---|
| 1 | Write the invariant and the exact state variables it is computed from; identify which are raw balances (donation-sensitive) vs internal accounting |
| 2 | List every external consumer of this AMM's price, rate, or LP value — the blast radius lives in the consumers |
| 3 | Fork-test donation, imbalance, and round-trip cycles against the invariant suite |
| 4 | For concentrated liquidity, test behaviour at range edges and in empty ranges |
| 5 | Verify swap/deposit/withdraw rounding directions by fuzzing cycles and asserting the pool never loses value to a round trip |

### T6. Lending-market abuse beyond oracle price

| Pattern | Mechanism | Incident / anchor | Defence |
|---|---|---|---|
| Missing health check on a collateral-reducing path | A function lowers collateral or raises debt without the post-action liquidity check its sibling functions perform | Euler, 13 Mar 2023: `donateToReserves` (added in a 2022 upgrade) reduced the donor's eToken collateral without `checkLiquidity`; attacker built a leveraged position, donated, self-liquidated at the liquidation discount from a second account; about $197M across pools, Aave flash loan of 30M DAI in the DAI-market attack transaction | Invariant test: enumerate every function that can reduce collateral or increase debt and assert the health check runs on all of them — including functions added by later upgrades |
| Borrow-against-unrealised-PnL | Mark-to-market profit on an open position counts as borrowable collateral | Mango, Oct 2022 | Haircuts; exclude unrealised PnL on illiquid positions from borrowing power |
| Liquidation-discount self-dealing | Attacker is both borrower and liquidator, capturing the discount designed for third parties | Euler (same mechanism as above) | Assume self-liquidation in every liquidation design; the discount must never exceed what keeps the protocol whole |
| Bad-debt socialisation exploit | Attacker engineers a position whose bad debt exceeds its value, leaving the protocol holding the loss | Mango end-state; generic lending risk | Isolation mode / siloed markets for illiquid collateral (Aave-style), supply and borrow caps per market |
| Interest-index manipulation | Donation or reserve manipulation moves the utilisation/rate index that all positions share | Design-level; index functions get the T5 donation treatment | Internal accounting for indices |
| Dust-position / liquidation griefing | Many tiny underwater positions cost more to liquidate than they return | Design-level | Minimum borrow sizes; liquidation incentive floors |
| Collateral-factor governance rush | Governance raises a collateral factor or lists a manipulable asset; extraction follows before monitoring reacts | Design-level; listing process is the control | Listing risk framework: liquidity thresholds, caps ramped over time, isolation first |
| Cross-market contagion | One manipulable collateral market drains all shared liquidity | Cream Oct 2021 end-state: borrowing was against total shared pool liquidity | Per-market borrow caps; isolation for exotic collateral |

Euler lesson generalised: the dangerous change was a *small function added later* that bypassed a system-wide invariant. Defence synthesis: keep a machine-checked list of "functions that weaken an account" and test the health invariant against all of them after every upgrade — audits of the original system do not cover functions that did not exist yet. Euler had been audited by multiple firms; the vulnerable function arrived in an upgrade after several of those audits.

### T7. Bridge risk patterns

Bridges concentrate value behind a verification claim: "an event happened on chain A, so release assets on chain B." Every catastrophic bridge loss is a failure of that claim's verification, its key management, or its implementation — never of the concept of moving value.

Bridge design families and their failure modes:

| Family | Verification model | Catastrophic failure mode | Anchor incident |
|---|---|---|---|
| External validator set / multisig | Off-chain validators sign releases; threshold of keys | Key compromise reaching threshold; one organisation effectively controlling the threshold | Ronin, 23 Mar 2022: 5 of 9 validator keys (4 Sky Mavis + 1 Axie DAO key whose temporary signing delegation had never been revoked); 173,600 ETH and 25.5M USDC; about $540M-$625M by valuation timing; attributed by the FBI to North Korea's Lazarus Group; undetected for 6 days |
| Guardian signature verification (on-chain) | Contract verifies a guardian set's signatures over a payload | Verification logic flaw lets a forged payload pass | Wormhole, 2 Feb 2022: Solana-side `verify_signatures` flaw let the attacker present a spoofed guardian set; 120,000 wETH minted unbacked on Solana, about $320M-$326M; Jump Crypto recapitalised the bridge |
| Optimistic / Merkle-proof relay | Messages accepted after a challenge window if their proof matches a trusted root | Trusted root or initialisation corrupted so arbitrary messages verify | Nomad, 1 Aug 2022: an upgrade initialised the Replica contract's trusted root to `0x00`, and the prove logic treated the zero root as confirming messages; any past message could be replayed with an altered recipient; about $190M drained by the original exploiter plus hundreds of copycats copying the transaction |
| Light-client verification | On-chain light client verifies source-chain consensus | Implementation complexity; few production losses at Ronin scale in this corpus | Generally the strongest model and the most engineering-heavy; audit the client implementation and update path |
| Lock-and-mint with privileged minter | A minter role releases wrapped assets | Minter key/role compromise | Harmony Horizon bridge, 24 June 2022: 2-of-4 multisig compromised, about $100M |

Bridge audit checklist:

| Check | Failure it addresses |
|---|---|
| Count effective key control, not nominal validators: who can actually produce a threshold? | Ronin: nominal 9 validators, effective control concentrated in one organisation plus an unrevoked delegation |
| Audit every temporary/delegated signing right and its revocation | Ronin's fifth key existed because a temporary arrangement was never revoked |
| Verify signature-verification code paths end-to-end, including how the signer set itself is loaded | Wormhole: the flaw was in the verification plumbing (a system program's account data trusted where the guardian set should have been loaded), not in ECDSA |
| Diff every upgrade's initialisation values against the previous state | Nomad: one zero value in an upgrade initialisation disabled all message verification |
| Test that a message cannot be processed twice, and cannot be processed with any field altered | Nomad copycat phase was literal transaction replay with a swapped recipient |
| Withdrawal monitoring and rate limits: would a full drain be noticed in minutes, and can it be paused? | Ronin went undetected for 6 days; a user report, not monitoring, surfaced it |
| Pause/kill-switch authority and its own key security | The response path is itself privileged surface |
| Destination-side mint caps per epoch | Bounds the loss from any single verification failure |
| Proof-of-reserves reconciliation: locked on source vs supply on destination, checked continuously | Detects unbacked minting (Wormhole shape) as an accounting fact |

Bridge-specific analysis rule: analyse the bridge as three systems — source-chain contracts, off-chain actors (validators, relayers, watchers), destination-chain contracts — and require the invariant "released <= verifiably locked" to hold even if any single one of the three is fully malicious, or document precisely which combination breaks it.

### T8. Stablecoin and peg-mechanism abuse

| Pattern | Mechanism | Anchor / note | Defence |
|---|---|---|---|
| Collateral-price spiral | Stablecoin collateral priced by a manipulable oracle; depeg feedback loop | Generic; oracle defences in T1 apply with peg-specific severity | Conservative collateral, circuit breakers on minting |
| Mint against self-priced collateral | Protocol accepts its own governance token as minting collateral at a market price the minter can move | Mango-adjacent shape; design-level | Exclude self-token collateral or haircut it to near zero |
| Redemption run dynamics | First redeemers exit at par, later ones absorb the loss — an ordering/MEV problem (T3) | Design-level | Redemption queues, gates documented as trust assumptions |
| Rebase/supply manipulation via donation | Share-based stable vaults inherit T5 donation shapes | T5 patterns | Internal accounting |
| Governance-set collateral parameters | T4 shapes applied to collateral lists | Beanstalk governance was the extraction path for a stablecoin protocol | T4 defences |

### T9. Incident case tables (the evidence base)

Oracle and flash-loan era:

| Date | Incident | Reported loss | Broken invariant | One-line mechanism |
|---|---|---|---|---|
| 15 Feb 2020 | bZx (attack 1) | About $350K (1,193 ETH attacker profit reported) | Slippage/equity check must fire for every leveraged position | 10,000 ETH dYdX flash loan funded a 5x short that pumped the WBTC price through Kyber/Uniswap; a collateral check that skipped overcollateralised positions let the trade execute at the distorted price |
| 18 Feb 2020 | bZx (attack 2) | About $635K (2,381 ETH reported) | Borrowed amount must reflect real collateral value | Flash-loaned ETH pumped sUSD on Uniswap/Kyber; bZx read that spot price as its oracle and over-lent |
| 26 Oct 2020 | Harvest Finance | About $24M | A vault's share price must not be settable by a same-block pool imbalance | Flash-loaned stablecoins swapped on Curve's Y pool to move the rate Harvest used, deposits/withdrawals harvested the discrepancy, repeated for multiple cycles |
| 26 Nov 2020 | Compound (DAI feed) | About $89M liquidated (not stolen) | A price feed must reflect a broad market, not one venue's print | DAI traded up to about $1.30 on the single exchange feeding Compound's oracle; over-liquidation followed — a feed-plumbing lesson, catalogued here as an oracle-design incident, not a theft |
| 21 May 2021 | PancakeBunny (BNB Chain) | About $45M | Reward minting must not price from a manipulable spot pair | Flash-loan-funded manipulation of the BNB/USDT pair price used in the reward calculation minted excessive BUNNY |
| 30 Aug 2021 | Cream Finance | About $18.8M | Token transfers must not hand control mid-accounting | Reentrancy through AMP token transfer hooks (cross-listed from contract-audit corpus as the composability bridge case) |
| 27 Oct 2021 | Cream Finance | About $130M | Collateral value must not be atomically manufacturable by donation | Two-address construction: MakerDAO flash mint and Aave flash loan built a large crYUSD position; an approximately $8M direct donation to the yUSD vault roughly doubled its `pricePerShare`; attacker borrowed all available Cream liquidity against the inflated value |
| 11 Oct 2022 | Mango Markets | About $114M taken; about $67M later returned under a DAO-approved settlement; attacker kept about $47M | Borrowing power must not derive from a price the borrower can move, nor from unrealised PnL on such a price | Two accounts took opposite sides of MNGO perpetuals; spot buying on the oracle's venues (FTX, AscendEX, Serum per court filings) pushed the oracle price up more than 13x in about 30 minutes; the long side's paper profit became collateral to borrow the platform's deposits |
| 13 Mar 2023 | Euler Finance | About $197M; substantially all recoverable funds returned April 2023 after negotiation | Every collateral-reducing function must run the health check | See T6: leveraged mint, `donateToReserves` without `checkLiquidity`, self-liquidation at up to the 20% liquidation discount, repeated across DAI/USDC/WBTC/stETH pools |

Governance era:

| Date | Incident | Reported loss | Broken invariant | One-line mechanism |
|---|---|---|---|---|
| 17 Apr 2022 | Beanstalk Farms | About $182M protocol loss; about $76M attacker profit | Voting power at execution must predate the proposal and must not be loan-manufacturable | Attacker proposed BIP-18 (with a decoy proposal), then flash-borrowed roughly $1B (Aave: DAI/USDC/USDT plus BEAN and LUSD), converted to BEAN Curve LP positions, deposited for about two-thirds of Stalk, and used `emergencyCommit` to execute the fund-transferring proposal immediately |

Bridge era (all 2022 — the year bridges were the dominant loss category):

| Date | Incident | Reported loss | Broken invariant | One-line mechanism |
|---|---|---|---|---|
| 2 Feb 2022 | Wormhole | About $320M-$326M; Jump Crypto covered the shortfall | Wrapped supply must equal locked collateral, and guardian signatures must actually be verified | Spoofed guardian signature set passed Solana-side verification; 120,000 wETH minted unbacked |
| 23 Mar 2022 | Ronin | About $540M-$625M (valuation timing) | Release threshold must require genuinely independent signers | 5 of 9 keys via social engineering plus an unrevoked temporary delegation; 173,600 ETH + 25.5M USDC; detected 6 days later by a user report |
| 24 Jun 2022 | Harmony Horizon | About $100M | Same threshold invariant, weaker parameters | 2-of-4 multisig keys compromised |
| 1 Aug 2022 | Nomad | About $190M | Only messages proven against the true trusted root may execute | Upgrade initialised the trusted root to zero; prove logic accepted messages against it; exploit was copyable by editing one field of a public transaction, and hundreds did |

Compiler/toolchain era (cross-listed because DeFi bore the loss):

| Date | Incident | Reported loss | Broken invariant | One-line mechanism |
|---|---|---|---|---|
| 30 Jul 2023 | Curve pools and integrators (JPEG'd, Alchemix, Metronome among affected) | Roughly $62M-$73M across pools by post-mortem tallies | A reentrancy lock present in source must exist in compiled bytecode | Vyper 0.2.15/0.2.16/0.3.0 emitted a malfunctioning reentrancy lock; ETH-handling pool functions could be re-entered. Early reports mislabelled this "read-only reentrancy"; Curve corrected the label — the read-only variant is a real but different class |

Legal-outcome note (Mango): Avraham Eisenberg was convicted in 2024 on commodities fraud/manipulation and wire fraud counts; in May 2025 the trial judge vacated the commodities convictions on venue grounds and acquitted on the wire-fraud count, reasoning in part that Mango's terms imposed no borrowing restrictions he could have falsely represented against; prosecutors appealed. Analysts should cite the incident for its mechanism, and treat "code is law" as a contested legal position, not a settled defence — the mechanism analysis in this skill does not depend on the legal outcome.

### T10. Liquidation-system abuse

| Pattern | Mechanism | Defence |
|---|---|---|
| Liquidation cascade amplification | Falling prices trigger liquidations whose sales push prices further; oracle reads the cascade | Liquidation throttling, partial liquidation, auction formats that do not dump into thin books |
| Liquidator-only profit extraction | Liquidation bonus set so high that liquidators profit from manufacturing borderline positions (via oracle nudges) | Bonus calibration against real liquidation costs; T1 oracle defences |
| Self-liquidation discount capture | See T6 Euler row | Assume borrower == liquidator in design |
| Frozen liquidation path | Liquidation depends on an oracle update or keeper that can be delayed/griefed | Permissionless liquidation triggers; multiple update paths |
| Bad-debt timing | Positions cross into bad debt faster than liquidation can execute in volatile markets | Conservative collateral factors for volatile/illiquid collateral; insurance/reserve fund design stated explicitly |

### T11. Composability and cross-protocol contagion

| Pattern | Mechanism | Review action |
|---|---|---|
| Trusted integrator becomes the attack path | Protocol A's flaw is exercised through protocol B's legitimate feature (bZx chained five protocols) | Analyse each integration from the counterparty's capability set, not from its brand |
| Shared collateral across protocols | One asset's manipulation propagates to every protocol accepting it (Cream's crYUSD value derived from Yearn's vault) | Map the full derivation chain of every collateral's price to its root source |
| Wrapper/derivative stacking | LP tokens inside vault shares inside lending collateral — each layer adds a price derivation | Price every layer from root sources; count the layers in the report |
| Dependency upgrade risk | An integrated protocol upgrades and changes semantics under the integration | Pin assumptions; monitor dependency upgrade events; re-run shape-matching (Phase 4) on dependency changes |
| Correlated collateral | "Diversified" collateral that is all claims on the same underlying | Treat as single-asset exposure |

### T12. Worked reconstruction — Euler Finance, 13 March 2023 (DAI market)

Reconstructed from the Euler post-mortem, CertiK/BlockSec analyses, and independent Foundry replays of the public attack transaction. This is the model format for Phase 5 reconstructions.

| Step | Action (all public functions, one transaction) | Invariant state |
|---|---|---|
| 1 | Flash-borrow 30M DAI from Aave | Attacker holds borrowed capital; nothing broken yet |
| 2 | Deposit DAI into Euler, receiving eDAI; use Euler's leveraged mint to build a roughly 10x levered position (eDAI collateral against dDAI debt) across two controlled accounts' design | Position is levered but solvent |
| 3 | Repay part of the debt with a portion of the position | Position still solvent |
| 4 | Call `donateToReserves` with a large eDAI amount: collateral falls, debt unchanged, and — unlike `withdraw` and `mint` — the function does not call `checkLiquidity` | **Solvency invariant broken here**: the account is now deeply undercollateralised by its own action, and no check fires |
| 5 | From a second attacker contract, liquidate the underwater account; Euler's liquidation discount grows as health falls, up to 20% | The protocol pays the "liquidator" a discount funded by the pool |
| 6 | Withdraw the seized collateral; the pool is short | Protocol loss crystallises (38.9M DAI in this market) |
| 7 | Repay the Aave flash loan; keep the remainder | Attacker profit locked in |
| 8 | Repeat across USDC, WBTC, and stETH pools (six attack transactions total) | Total about $197M at attack-time prices |

Analyst notes on this reconstruction:

| Note | Detail |
|---|---|
| Where the audit failed | The function was added by a 2022 upgrade (Euler's EIP-14 change set) after several audits of the original system; later reviews did not flag the missing check. Diff-scoped re-audit of upgrades is the control |
| Why tooling missed it | No detector knows "every collateral-reducing function must end with a health check" unless someone writes that property; this is a Phase 2 invariant that was never made executable |
| The one-line fix | Adding the liquidity check to `donateToReserves` makes step 4 revert; independent replays confirm the attack chain dies at that step |
| Generalised test | Enumerate all functions that reduce collateral or raise debt (including governance-added ones) and fuzz each for health-check coverage |

### T13. Worked reconstruction — Beanstalk Farms, 16-17 April 2022

Reconstructed from the Beanstalk post-mortem, the Omniscia analysis, CertiK's revisit, and Elliptic's reporting.

| Step | Action | Invariant state |
|---|---|---|
| 1 (16 Apr) | Attacker swaps 73 ETH for about 212,858 BEAN and deposits into the Silo, gaining the minimum Stalk needed to propose | Normal user behaviour |
| 2 (16 Apr) | Two proposals submitted: BIP-17 (a decoy, framed as a donation) and BIP-18 (the malicious payload transferring Silo assets to the attacker) | Payload risk exists but has no voting power behind it |
| 3 (17 Apr) | Wait out the proposal period (about 24 hours) | Timelock on *proposal age* exists — but not on *stake age* |
| 4 (17 Apr) | Flash-borrow roughly $1B: 350M DAI, 500M USDC, 150M USDT (Aave), plus BEAN and LUSD | Capital step complete |
| 5 | Convert borrowed stablecoins through Curve into BEAN3CRV-f and BEANLUSD-f LP positions — the two *newly introduced* Silo assets whose Bean-Denominated Value calculation was not flash-loan resistant (the older Uniswap LP valuation was) | Voting-eligible stake is being manufactured |
| 6 | Deposit the LP positions into the Silo: attacker now holds roughly two-thirds of Stalk | **Governance invariant broken here**: execution-time voting power was acquired inside the attack |
| 7 | Call `emergencyCommit` on BIP-18: the supermajority path executes immediately, transferring protocol Silo assets to the attacker's contract | Extraction step |
| 8 | Unwind positions, repay flash loans, convert proceeds to ETH (about 24,830 ETH, roughly $76M) and route through Tornado Cash; about $250K USDC was sent to a Ukrainian relief address | Protocol loss about $182M; BEAN price collapsed from about $1 to about $0.10 |

Analyst notes on this reconstruction:

| Note | Detail |
|---|---|
| The decisive design detail | Not "flash loans exist" but the combination: newly added LP assets with a non-resistant valuation + stake counted at execution time + an emergency path that executes a supermajority proposal immediately |
| What would have broken the chain | Voting power snapshotted at proposal creation (step 6 stake arrives too late), or stake-age requirements, or no immediate-execution path for fund-moving proposals — any one of the three |
| Audit method this implies | For every governance system, list *every asset that can become voting power* and test each one's acquisition cost inside one transaction; new governance-eligible assets are a re-audit trigger |

### T14. Per-surface sweep checklist (Phase 3 record format)

Oracle sweep record:

| # | Check | Result format |
|---|---|---|
| O1 | Every consumed price has source, cadence, staleness bound, and decimals recorded | Table complete / gaps listed |
| O2 | No spot reserve ratio is consumed as a price anywhere | Pass / locations listed |
| O3 | Manipulation cost vs extractable value computed per price | Numbers per market |
| O4 | Staleness and zero/negative answer handling verified per feed | Pass / locations listed |
| O5 | Deviation bounds or circuit breakers present and tested on fork | Pass / absent (finding) |
| O6 | LP and vault-share prices derived donation-resistently | Pass / Cream shape present |

Lending sweep record:

| # | Check | Result format |
|---|---|---|
| L1 | Every collateral-reducing / debt-increasing function enumerated, health check verified on each | List with per-function verdict |
| L2 | Self-liquidation assumed and priced | Pass / Euler shape present |
| L3 | Unrealised PnL excluded or haircut in borrowing power | Pass / Mango shape present |
| L4 | Per-market caps and isolation for illiquid collateral present | Pass / absent |
| L5 | Liquidation path is permissionless and cannot be frozen by a single keeper/oracle failure | Pass / dependency listed |

Governance sweep record:

| # | Check | Result format |
|---|---|---|
| G1 | Voting-power snapshot block identified and tested with flash-acquired stake on fork | Block number + test result |
| G2 | Every governance-eligible asset listed with one-transaction acquisition cost | Table complete |
| G3 | All execution paths (including emergency) pass the same delay | Pass / bypass paths listed |
| G4 | Proposal payloads simulated and decoded before execution in the client's process | Process evidence |
| G5 | Quorum and turnout assumptions stated with current holder concentration | Numbers recorded |

Bridge sweep record:

| # | Check | Result format |
|---|---|---|
| B1 | Effective signer control counted (organisations, not addresses) | Count + concentration note |
| B2 | Temporary delegations and their revocations verified on-chain | List with status |
| B3 | Verification code path tested with forged, replayed, and field-altered messages on fork | Test results |
| B4 | Upgrade initialisation values diffed against prior state | Diff recorded |
| B5 | Locked-vs-minted reconciliation exists and its alerting latency is known | Cadence recorded |
| B6 | Per-epoch release caps and a rehearsed pause path exist | Pass / absent |

MEV sweep record:

| # | Check | Result format |
|---|---|---|
| M1 | Every user flow with a profitable ordering response listed | List complete |
| M2 | Default slippage and liquidation bonus values reviewed as MEV prize sizing | Values + assessment |
| M3 | Private-submission path available/documented for sensitive flows | Pass / absent |
| M4 | Residual MEV estimated and disclosed | Estimate recorded |

### T15. Multi-block and patient-attacker variants

Blocking the atomic form of an attack does not close the surface. For every confirmed atomic path, re-run the analysis against these slower shapes:

| Variant | How it differs | Defence implication |
|---|---|---|
| TWAP-window grinding | Attacker holds a manipulated price across many blocks at real capital cost, profiting from a consumer that trusts the average | Compare sustained-manipulation cost (capital x duration x price risk) against extractable value; lengthen windows for high-value consumers |
| Governance stake ageing | Attacker acquires real stake and simply waits out snapshot and timelock periods | Timelocks delay, they do not prevent; quorum, payload review, and guardian pause are the real controls against a patient majority |
| Slow donation drift | Small repeated donations move a share price gradually, staying under deviation alarms | Rate-of-change bounds per epoch, not only per-transaction bounds |
| Oracle front-running over days | Attacker positions ahead of predictable feed behaviour (weekend liquidity, scheduled rebalances) | Treat predictable protocol events as MEV (T3) with a calendar, not only a mempool |
| Liquidity withdrawal before the strike | Attacker first thins the source market (their own LP removal), then manipulates the now-cheaper price | Consumer-side minimum-liquidity checks evaluated at consumption time |
| Copycat amplification | A working exploit visible on-chain is re-run by unrelated actors within the hour | Nomad is the extreme case; incident response speed and pause readiness are part of the defence surface, and fork PoCs should assume the first successful transaction is public knowledge instantly |

### T16. Red-flag quick index (triage in minutes, confirm in Phases 3-5)

| Observation in code or design docs | Points at |
|---|---|
| `getReserves` / reserve ratios feeding a price, rate, or collateral value | T1 spot-oracle shape (bZx) |
| `pricePerShare`, `convertToAssets`, or `balanceOf(vault)` feeding collateral value | T1/T5 donation shape (Cream) |
| A function that reduces collateral or raises debt without the health check its siblings call | T6 (Euler) |
| Unrealised PnL or mark-to-market position value inside borrowing power | T6 (Mango) |
| Voting power read at execution time; `emergencyCommit`-style instant execution | T4 (Beanstalk) |
| A newly listed collateral or governance-eligible asset with no caps or ageing | T4/T6 listing risk |
| Bridge messages verified against a stored root or signer set that an upgrade can rewrite | T7 (Nomad/Wormhole) |
| Validator/multisig threshold where one organisation's keys approach the threshold | T7 (Ronin/Harmony) |
| Liquidation bonus materially above real liquidation cost, self-liquidation not modelled | T10 (Euler shape) |
| Slippage defaults wide enough to fund a sandwich on the protocol's own swap paths | T3 |
| Share minting with no virtual offset and a permissionless donation path into the vault | T5 first-depositor/donation shapes |
| Any sentence in design docs of the form "an attacker would need too much capital" | T2 — re-run the analysis with flash-loan funding assumed |

### T17. Intent, solver, and RFQ systems

An intent system inverts the usual trade: the user signs a desired
outcome (an order) instead of a transaction, and a solver/filler
executes it, often fronting its own inventory on a destination chain
and claiming repayment from escrow on the origin chain. ERC-7683
standardises the cross-chain form of this pattern — gasless orders
signed off-chain and opened by a filler, on-chain orders opened by
the user, an origin settler exposing `resolve`/`open` (and their
`For` variants), and a destination settler exposing `fill`. The
standard fixes the envelope, not the economics: `orderData` is opaque
bytes whose meaning (auction decay, exclusivity, fees, partial-fill
rules) is defined by each implementation, and settlement/repayment
proofs are likewise implementation-defined. Audit the implementation,
not the envelope.

The broken-invariant candidates are different from AMM/lending:

| Surface | Failure shape | What to test on a fork |
|---|---|---|
| Resolution mismatch | `resolve()` reports `maxSpent`/`minReceived` bounds that the opaque `orderData` does not actually enforce at fill time; a filler (or a compromised resolver) fills outside the signed bounds | Decode `orderData` independently, recompute the resolved bounds, and attempt fills one wei beyond each bound; every one must revert |
| Deadline and clock skew | `openDeadline`/`fillDeadline` are wall-clock timestamps compared on two chains with different block times and sequencer clocks; an order fillable "in time" on one chain is expired on the other | Warp each fork independently across both deadlines; check the refund path, not only the fill path, at each boundary |
| Refund/fill race | After `fillDeadline`, the user can reclaim escrow while a fill is in flight or unproven; both sides get paid (double-spend of the order) or neither does | Race a late fill proof against a refund in both orders; exactly one must succeed, and the loser must lose nothing beyond gas |
| Partial-fill accounting | Orders that allow partial fills track filled amounts per filler; rounding or a second fill against the same `orderId` over-fills the order and over-claims escrow | Fill in dust increments from two filler accounts; assert cumulative filled never exceeds the signed amount and cumulative claimed never exceeds escrow |
| Exclusivity-window griefing | A designated exclusive filler can sit on an order until its window lapses, extracting the decay (Dutch-auction price improvement) or letting the order die | Model the decay curve: who captures price improvement between signing and fill, and is a non-filling exclusive filler penalised or merely waited out? |
| Replay across domains | The signed order omits chain ID, settlement contract, or a nonce, so it replays on another chain, another settler deployment, or after a refund | Replay the identical signature on a second fork/settler and after refund; both must fail (T5 discipline applied to orders) |
| Solver inventory and reorg risk | The filler pays out on the destination before origin escrow is final; a destination reorg or an origin-side refund leaves the filler unrepaid — rational fillers then widen spreads or stop filling thin routes | State the finality assumption per route in the report; quantify filler exposure as fill size x (finality window), and check whether small routes are economically fillable at all |
| Quote/RFQ staleness | Off-chain RFQ quotes are signed with an expiry but filled against moved markets; the market maker is picked off, or the user receives the stale side | Compare quote expiry against realistic inclusion latency; a quote that is only safe if filled instantly is a finding |

Quantification discipline for intent findings:

1. Express impact per order and per unit time: a bounds bug that
   leaks 0.1% per fill is a slow bleed, not a drain, and severity
   follows the fill rate the route actually sustains.
2. Separate user loss, filler loss, and protocol loss (the loss
   accounting table in Overview applies unchanged); intent bugs
   frequently move value between user and filler with the protocol
   untouched, which changes who must be made whole.
3. Record which party can trigger the path. A filler-only path is
   bounded by filler set size and reputation; a anyone-can-fill path
   is bounded only by capital.
4. For cross-chain orders, name the proof that releases escrow
   (optimistic assertion, light-client proof, multisig attestation,
   canonical bridge message) and audit that proof with the T7 bridge
   checklist — an intent system is a bridge with a market maker in
   front of it, and inherits bridge risk at settlement time.

### T18. Restaking, shared security, and L2 sequencer dependence

Two newer compositions concentrate risk in ways per-protocol review
misses, because the loss arrives through a dependency's failure
rather than the audited protocol's own code.

Restaking / shared security (one stake securing several services,
each with slashing rights):

| Pattern | Mechanism | Review action |
|---|---|---|
| Correlated slashing | The same operator set secures many services; one operator fault (or one compromised key) is slashable by all of them at once, so total slash can exceed the stake backing any single service | Build the operator x service matrix; compute worst-case simultaneous slash per operator against its bonded stake, not per service in isolation |
| Slashing-condition opacity | A service's slashable faults are defined off-chain or by a veto/committee process; stake is at risk for conditions the staker cannot verify in code | List every slashing trigger, who can initiate it, the veto window, and whether the fault is objectively provable on-chain; unprovable triggers are governance risk, priced as such |
| Withdrawal-queue bank run | Unbonding takes days; adverse news makes everyone queue at once, the liquid restaking token depegs, and protocols accepting it as collateral inherit the depeg (T11 contagion) | Stress the collateral haircut against a queue-full depeg, not the spot peg; check whether liquidation of that collateral is even executable during the queue |
| Operator concentration | Nominal operator count is high but stake concentrates in a few operators or one cloud/region; effective decentralisation is the Ronin lesson (T7) in staking form | Count stake-weighted control, shared infrastructure, and shared key management, exactly as for bridge signers |
| Reward-funded security illusion | Services pay rewards exceeding the value they secure, or secure value vastly exceeding slashable stake; either direction breaks the security budget | Compare slashable stake securing a service against the value extractable by corrupting it, per service and in aggregate |

L2 sequencer dependence (the protocol is correct, the chain under it
is a single operator for ordering and liveness):

| Pattern | Mechanism | Review action |
|---|---|---|
| Sequencer downtime | No transactions are ordered; liquidations, oracle updates, and intent fills stall while L1 prices move; positions cross into bad debt unliquidated | Check for a sequencer-uptime feed check and grace period before liquidations resume (Chainlink L2 pattern), and test the stall-and-resume sequence on a fork |
| Soft vs hard finality | A sequencer confirmation is a promise, not L1 finality; bridges, fillers, and keepers acting on soft confirmations carry reorg/equivocation risk | State which finality each integration waits for; price the gap as counterparty exposure to the sequencer |
| Forced inclusion and exit latency | Censorship resistance depends on the L1 forced-inclusion path and its delay; canonical withdrawals take the challenge period (days on optimistic rollups) | Measure both delays from the rollup's own contracts/docs; any defence that assumes same-day exit through the canonical bridge is wrong by construction |
| Ordering monopoly | The sequencer sees and orders all flow: MEV (T3) with a single, identified extractor, plus the ability to delay a liquidation or oracle update selectively | Treat sequencer MEV and selective delay as residual risk with a named party; check whether sensitive flows have any ordering protection at all |
| Upgrade-key concentration | Rollup proxy/upgrade keys held by a small multisig can rewrite bridge or sequencer contracts; the protocol's own audit says nothing about this | Record who can upgrade the chain contracts the protocol depends on, with what delay; report it beside the protocol's own admin surface (T14-style) |

For both compositions the report must name the dependency, the
failure that propagates, and the quantified exposure — "depends on
restaking/L2" without numbers is the label-only finding this skill
forbids.


## Tooling

> [!TIP]
> Realistic Muse tooling: a terminal with Foundry and Slither plus public data sources. Every command below is documented behaviour of the named tool.

| Tool | Use in this skill |
|---|---|
| Foundry `forge` | Fork tests of attack shapes: `forge test --match-contract <PoC> -vvvv`; invariant suites for solvency/pricing invariants under `[invariant]` config |
| Foundry `cast` | Read live protocol state for fork setup and incident reconstruction: `cast call`, `cast storage`, `cast block` against an RPC; all reads, no writes |
| Foundry `anvil` | Local fork node (`anvil --fork-url <rpc> --fork-block-number <n>`) for interactive reconstruction of historical states |
| Slither | Contract-level flaw sweep feeding the economic analysis (detectors per the contract-audit surface); economic flaws themselves are found by Phases 2-4, not by detectors |
| Echidna / Medusa | Property fuzzing of protocol invariants under adversarial call sequences, including multi-actor properties |
| Block explorers (Etherscan and peers) | Incident reconstruction: attack transactions, contract source, historical state — public read-only evidence |
| Public analytics (DefiLlama hacks database, Rekt News leaderboard) | Incident discovery and first-pass figures, always cross-checked against a primary post-mortem before citation |
| Chainlink documentation and feed registries | Feed addresses, heartbeat/deviation parameters, L2 sequencer-uptime feed semantics for T1 reviews |
| Uniswap V2/V3 documentation | TWAP mechanics (`observe`, cumulative prices), flash swap semantics, concentrated-liquidity behaviour for T1/T5 |

### Fork PoC construction standards

| Standard | Requirement |
|---|---|
| Pinned block | Every PoC states its fork block; historical reconstructions use a block immediately before the historical attack transaction |
| Realistic funding | Flash loans taken from fork-live lenders where the shape is atomic; `deal()` only with an explicit, market-plausible cap and a note in the report |
| Actor separation | Borrower and liquidator, proposer and voter, are separate addresses wherever the historical shape used them |
| Profit assertion | The test prints attacker net profit and protocol loss; a PoC that merely "does not revert" is not evidence |
| Defence re-run | The same PoC is executed against the defended build and must fail at an identified step |
| No broadcast | Fork tests run against a local fork (`vm.createSelectFork`) or local anvil fork; nothing is sent to a live network |

### Invariant suite starter set for lending/AMM protocols

| Invariant | Catches |
|---|---|
| Total claims (deposits + accrued interest) <= total assets + explicit bad-debt allowance | T6 solvency breaks, Euler shape |
| No single transaction can increase an account's borrowing power without a corresponding real asset increase | T1/T2 oracle and donation shapes |
| Share price can only move within a bounded rate per block absent a real yield event | Cream donation shape |
| Round-trip (deposit -> withdraw, swap -> swap-back) never profits the caller beyond fees explicitly designed | T5 rounding and imbalance shapes |
| Governance execution cannot occur in the same transaction as the acquisition of its voting power | Beanstalk shape |
| Destination-chain wrapped supply == source-chain locked balance (checked on fork pairs where feasible) | Wormhole shape |

## Evidence & reporting

Structure every analysis as Evidence -> Finding -> Path.

### Evidence

| Evidence type | Requirement |
|---|---|
| Incident grounding | For each historical shape cited: incident name, date, primary post-mortem or court/regulatory source, and the loss convention used (protocol loss vs attacker profit vs recovered) |
| Mechanism map | The audited protocol's belief inventory and derivation chains, with code references |
| Fork PoC | Runnable test, pinned block, funding method, printed profit/loss, and the defence re-run result |
| Invariant results | The property suite, campaign parameters (runs, depth), and any counterexample sequences |
| Negative results | Surfaces swept with no path found, and the specific defence that closes each |

### Finding

| Field | Content |
|---|---|
| Title | Broken invariant + mechanism, e.g. "Collateral value is atomically manufacturable by donation (Cream shape)" |
| Historical precedent | The matching incident(s) with dates and figures under the loss convention |
| Preconditions | Capital, timing, roles, market conditions — each marked flash-loan-obtainable / patient-capital / privileged |
| Impact | Quantified from the PoC: extractable value vs TVL exposed |
| Defence specification | The control that breaks the chain, the layer it belongs to, and its adoption cost |
| Residual risk | What remains possible after the defence, quantified where possible |

### Path

| Element | Content |
|---|---|
| Capital step | How the attacker funds the position (flash loan source, or stated own capital) |
| Belief-corruption step | The exact price/vote/message/rate that becomes false, and the transaction that makes it false |
| Consumption step | The protocol function that acts on the false belief |
| Extraction step | How value leaves the protocol |
| Unwind step | Loan repayment, position abandonment, or exit — and what the protocol's books show afterwards |

## Defence notes

Defence-in-depth by surface — no single row is sufficient alone:

| Surface | Layered defences |
|---|---|
| Oracle | Independent multi-source aggregation (Chainlink-class feeds) + sanity bounds + staleness checks + deviation circuit-breakers + TWAP for DEX-derived prices + liquidity-aware collateral haircuts |
| Flash-loan exposure | Snapshot delays (governance, reward checkpoints) + post-state invariant checks on every value path + per-transaction/per-block caps on sensitive operations |
| Lending | Health check after every collateral-reducing or debt-increasing operation (no exceptions for later-added functions) + per-market supply/borrow caps + isolation mode for illiquid collateral + conservative liquidation design assuming self-liquidation |
| Governance | Vote snapshot before proposal + execution timelock longer than any borrowing horizon + quorum floors + payload simulation before execution + guardian veto limited to pausing, not redirecting, funds |
| AMM consumers | Never consume spot reserve ratios as prices; price LP tokens from underlying fair value; treat donations as adversarial by default (internal accounting) |
| Bridges | Maximise effective (not nominal) signer independence + revoke temporary delegations + per-epoch mint/release caps + continuous locked-vs-minted reconciliation + monitoring that detects a drain in minutes + a rehearsed pause path |
| MEV | Private submission options for sensitive flows + sane slippage defaults + auction-based liquidations + explicit residual-MEV disclosure to users |
| Operations | Monitoring on oracle deviations, invariant breaches, governance payloads, and bridge reconciliation; an incident playbook written before it is needed (Ronin's 6-day detection gap is the anti-pattern) |

Economic honesty rule for defence work: a defence that makes the product unusable (infinite delays, zero caps) is not a defence, it is a shutdown. Every defence specification must state its cost and let the protocol choose its residual risk knowingly.

## Common mistakes

| Mistake | Why it fails |
|---|---|
| Calling flash loans "the vulnerability" | They are capital, not cause; banning them in analysis hides the real broken invariant, and attackers with real capital remain |
| Labelling everything "oracle manipulation" | Cream's own analysts disputed the label while agreeing on the defect; classify by broken invariant or the defence will target the wrong layer |
| Quoting one loss figure without its convention | Beanstalk "$182M" and "$76M" are both correct — protocol loss vs attacker profit; mixing them corrupts every comparison |
| Assuming an audited protocol is covered for later upgrades | Euler's vulnerable function arrived in an upgrade after several audits; diffs and new functions need their own invariant sweep |
| Trusting a price because its source is "decentralised" | A DEX spot price is decentralised and atomically manipulable; the questions are cost, duration, and extractable value |
| Counting nominal bridge validators instead of effective control | Ronin had 9 validators and effectively one organisation at threshold |
| Treating MEV as someone else's problem | Protocol parameters (slippage defaults, liquidation bonuses, auction design) set the MEV prize; users pay it |
| Testing governance with honest voters only | The governance invariant is about manufactured voting power; test with flash-acquired stake on a fork |
| Fork PoCs funded by unlimited `deal()` with no note | Proves a shape, not an economics; state the funding assumption or use a real fork flash loan |
| Ignoring multi-block and patient variants after blocking the atomic one | Cream's preparation spanned addresses and steps; blocking the one-transaction form is necessary, not sufficient |
| Copying incident figures from aggregator leaderboards without a primary source | Aggregators conflate loss conventions and occasionally misdate or misattribute; cross-check before citing |
| Declaring a bridge safe because its cryptography is sound | Wormhole's cryptography was fine; the verification plumbing was not. Ronin's contracts behaved exactly as specified; the keys were the failure |

## Worked walkthrough

Authorized lab example: a local model of the Cream-shape defect —
a vault whose share price is derived from its raw token balance, so
a first depositor plus a direct donation can capture the next
depositor's funds through rounding. Everything
runs locally against tester-owned mock contracts or, as here, an
exact integer model of the same accounting; nothing touches a live
protocol.

> [!CAUTION]
> Fork and model work only. If the same shape is found in a live
> protocol during an audit, stop and notify through the owner's or
> bounty programme's stated channel; do not demonstrate on mainnet.

The model below is deliberately small so every number can be
checked by hand, and it uses the first-depositor (inflation) shape
from T5 because its arithmetic is exact. The attacker is the first
depositor: 1 wei in, 1 share out. A donation of 10,000 units then
raises the raw balance backing that single share to 10,001, so the
next depositor's 9,999 units mint
`9999 * 1 // 10001 = 0` shares by integer rounding — the deposit is
taken and no claim is issued. The attacker redeems the one share
for the whole balance, 20,000, against a true outlay of 10,001.
The defended variant uses the virtual shares/assets offset
(OpenZeppelin ERC-4626 pattern): the same sequence mints the victim
a fair claim and the attacker's redemption no longer captures the
victim's deposit.

```python
#!/usr/bin/env python3
"""First-depositor inflation model: raw balance vs virtual offset."""

class Vault:
    def __init__(self, virtual_offset: int = 0):
        self.balance = 0
        self.shares = 0
        self.offset = virtual_offset  # virtual shares AND assets

    def deposit(self, amount: int) -> int:
        # ERC-4626-style conversion with a virtual offset defence.
        if self.shares == 0 and self.offset == 0:
            minted = amount  # empty vault: 1 share per unit
        else:
            minted = (amount * (self.shares + self.offset)
                      // (self.balance + self.offset))
        self.balance += amount
        self.shares += minted
        return minted

    def donate(self, amount: int) -> None:
        self.balance += amount  # no shares minted

    def redeem(self, shares: int) -> int:
        payout = (shares * (self.balance + self.offset)
                  // (self.shares + self.offset))
        self.balance -= payout
        self.shares -= shares
        return payout


def run(offset: int) -> tuple[int, int]:
    vault = Vault(virtual_offset=offset)
    attacker_shares = vault.deposit(1)
    vault.donate(10_000)
    victim_shares = vault.deposit(9_999)
    payout = vault.redeem(attacker_shares)
    profit = payout - 10_001
    label = "defended" if offset else "vulnerable"
    print(f"{label}: victim_shares={victim_shares} "
          f"attacker_payout={payout} profit={profit}")
    return victim_shares, profit


victim, profit = run(offset=0)
assert victim == 0 and profit == 9_999
victim, profit = run(offset=10**6)
assert victim > 0 and profit <= 0
print("invariant check passed: a deposit must mint a fair claim")
```

On a fork, the same sequence is expressed as a Foundry test
against the audited contracts at a pinned block, with the profit
assertion printed rather than implied:

```bash
# Local fork only; RPC is read for state, nothing is broadcast.
forge test --match-contract InflationShapePoC -vvvv \
  --fork-url "$LAB_RPC_URL" --fork-block-number "$PINNED_BLOCK"
```

| Step | Model | Fork PoC equivalent |
|---|---|---|
| Stake | `deposit(1)` | Attacker is first depositor, holds the only share |
| Belief corruption | `donate(10_000)` | Direct transfer inflates raw-balance share price |
| Consumption | Victim `deposit(9_999)` mints 0 | Next depositor's funds enter with no claim issued |
| Extraction | `redeem` pays out 20,000 | Attacker redeems the single share for the whole balance |
| Defence re-run | Virtual offset, victim mints fairly | Same test against patched build must fail to profit |

The finding is written against the invariant — every deposit must
mint a claim worth what was deposited, and no donation may move
the share price against later depositors — with the model or fork
output as evidence. The same raw-balance pricing defect underlies
the Cream collateral case (October 2021) at lending scale, so the
sweep continues from the vault into every consumer of its share
price; residual risk after a virtual offset is stated in terms of
the offset size versus the largest plausible first deposit.

## Self-check

- [ ] Authorisation, target, scope, and environment (local fork/testnet only) are recorded before any active step.
- [ ] The belief inventory covers every price, rate, vote, and cross-chain message the protocol trusts.
- [ ] Every invariant in Phase 2 is written down and mapped to at least one test or sweep result.
- [ ] Every T1-T8 surface was swept, with either a candidate path or the closing defence recorded as evidence.
- [ ] Historical shapes were matched step-by-step, not by label similarity.
- [ ] Every confirmed path has a fork PoC with pinned block, realistic funding, and quantified profit/loss.
- [ ] Every PoC was re-run against the defended build.
- [ ] Loss figures state their convention (protocol loss / attacker profit / recovered) and their source.
- [ ] No transaction was broadcast to any live network; no live governance system was interacted with.
- [ ] Residual risk is stated quantitatively where possible, including patient/multi-block variants.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Primary incident sources and post-mortems:

| Incident | Sources relied on |
|---|---|
| bZx, February 2020 | bZx post-mortem; PeckShield analyses of both attacks; CoinDesk's contemporary explainer (19 Feb 2020); Qin et al. academic analysis of flash-loan attacks |
| Harvest Finance, October 2020 | Harvest post-mortem and contemporary security-firm analyses |
| Compound DAI feed, November 2020 | Compound community post-mortem discussion; contemporary reporting on the Coinbase Pro DAI print and resulting liquidations |
| PancakeBunny, May 2021 | PeckShield and contemporary incident analyses |
| Cream Finance, October 2021 | Cream post-mortem; Immunefi hack analysis (Oct 2021); PeckShield; Mudit Gupta's analysis (source of the oracle-vs-market-manipulation distinction); DefiLlama incident record |
| Wormhole, February 2022 | Wormhole/Jump Crypto statements; CertiK and other firms' verification-flaw analyses |
| Ronin, March 2022 | Sky Mavis/Ronin post-mortem (validator key compromise, unrevoked Axie DAO delegation); FBI attribution to Lazarus Group; Elliptic and Chainalysis reporting |
| Beanstalk, April 2022 | Beanstalk post-mortem; Omniscia audit-team analysis; CertiK revisit; Elliptic analysis; PeckShield |
| Harmony Horizon, June 2022 | Harmony statements and contemporary reporting on the 2-of-4 multisig compromise |
| Nomad, August 2022 | Nomad post-mortem; samczsun's technical write-up of the zero trusted root; Quantstamp analysis |
| Mango Markets, October 2022 | Mango post-mortem; CFTC complaint; SEC complaint; SDNY indictment and the May 2025 SDNY decision vacating/acquitting (venue and wire-fraud reasoning) |
| Euler Finance, March 2023 | Euler post-mortem and recovery/redemption reports; CertiK incident analysis; BlockSec analysis; independent Foundry replays of the DAI-market attack |
| Curve/Vyper, July 2023 | Vyper's compiler-defect disclosure (versions 0.2.15, 0.2.16, 0.3.0); Curve statements including the correction of the "read-only" label; LlamaRisk post-mortem |
| Rogue validator MEV incident, April 2023 | Flashbots/mev-boost relay post-mortem discussion; samczsun's analysis; PeckShield figures (about $25M) |

Standards, protocol documentation, and research:

| Source | Used for |
|---|---|
| EIP-3156: Flash Loans | Flash-loan interface and callback discipline |
| ethereum.org: Maximal Extractable Value; Flashbots documentation | MEV definition, PBS/MEV-Boost architecture, private-submission defences |
| Chainlink documentation | Price-feed heartbeat/deviation model, L2 sequencer-uptime feeds |
| Uniswap V2 and V3 documentation and whitepapers | Constant-product invariant, TWAP/`observe`, flash swaps, concentrated liquidity |
| Curve documentation | StableSwap invariant behaviour |
| Balancer documentation | Weighted-pool invariant and spot-price oracle warnings |
| Aave documentation | Flash loans, isolation mode, supply/borrow caps as defence patterns |
| OpenZeppelin ERC-4626 implementation notes | Virtual shares/assets offset against inflation attacks |
| Daian et al., "Flash Boys 2.0" (IEEE S&P 2020) | Foundational MEV/front-running formalisation |
| Qin, Zhou et al., flash-loan attack analyses (2020-2021) | Attack-pattern taxonomy for T2 |
| Robinson & Konstantopoulos, "Ethereum is a Dark Forest" (2020) | Mempool visibility and generalised front-running as an environmental fact |

Source-credibility ranking applied throughout: (1) protocol post-mortems and on-chain records; (2) court and regulator filings (CFTC/SEC/SDNY for Mango); (3) established security firms' technical analyses (PeckShield, CertiK, BlockSec, Immunefi, Trail of Bits ecosystem writing); (4) quality trade press (CoinDesk, The Block, BleepingComputer) for timelines and figures; (5) aggregators (DefiLlama, Rekt) used only for discovery and cross-checking, never as sole support.

Contradictions resolved explicitly:

| Point | Resolution |
|---|---|
| Cream Oct 2021: "oracle manipulation" vs "market manipulation, pricing was correct" | Both labels appear in credible sources (DefiLlama/post-mortems vs Gupta). Resolved by classifying on the broken invariant: collateral value was atomically manufacturable; the label dispute is recorded in T1 |
| Ronin loss: $540M vs $625M | Valuation timing of the same stolen assets (173,600 ETH + 25.5M USDC); mechanism undisputed. Range cited |
| Beanstalk: $182M vs $76M | Different quantities, both correct: protocol loss vs attacker profit. Convention stated wherever cited |
| Euler: "flash loan attack" vs "logic bug" | The flash loan was funding; the root cause was the missing health check in `donateToReserves`. Classified under T6 with the loan as the capital step |
| Mango loss: $110M vs $114M vs $116M | The Block reported about $114M; CFTC said over $110M; SEC about $116M. This skill uses "about $114M" and notes the spread exists |
| Curve July 2023: "read-only reentrancy" vs compiler lock defect | Curve corrected its own initial label; the loss mechanism was the Vyper lock malfunction. Read-only reentrancy remains a real, separate class |
| Compound Nov 2020 counted among "hacks" | It was a liquidation cascade from a single-source feed print, with no attacker theft established; catalogued as an oracle-design incident, explicitly not a theft |

Cross-source syntheses applied in this skill: (1) The Phase 2 invariant list is assembled by generalising one invariant per incident family (solvency from Euler, pricing from bZx/Cream/Mango, governance timing from Beanstalk, bridge conservation from Wormhole/Ronin/Nomad) into a single pre-sweep checklist — no single source states the combined list. (2) The T2 four-step pattern frame (capital -> belief corruption -> extraction -> repayment) is a synthesis of the PeckShield/CertiK per-incident walkthroughs and the Qin et al. taxonomy, applied uniformly so incidents become comparable. (3) The defence table pairs each surface with controls drawn from the *post-incident changes the protocols themselves adopted* (Cream suspending wrappable collateral, Aave-style isolation and caps, Beanstalk-class snapshot/timelock redesigns, Nomad-class initialisation diffing) rather than from generic best-practice lists.
Primary sources with URLs (verified for this revision):

| Source | URL | What it anchors |
|---|---|---|
| ERC-3156, Flash Loans | https://eips.ethereum.org/EIPS/eip-3156 | Flash-loan lender/borrower interfaces and callback discipline |
| Chainlink, Data Feeds API Reference | https://docs.chain.link/data-feeds/api-reference | `latestRoundData`, `updatedAt` staleness, decimals handling |
| Uniswap v3 documentation | https://docs.uniswap.org/contracts/v3/reference/core/libraries/TickBitmap | Concentrated-liquidity and oracle architecture entry points |
| ethereum.org, Maximal Extractable Value | https://ethereum.org/en/developers/docs/mev/ | MEV definition and ordering-value framing |
| OpenZeppelin Contracts, ERC-4626 | https://docs.openzeppelin.com/contracts/5.x/erc4626 | Virtual shares/assets offset against inflation attacks |
| Foundry documentation | https://book.getfoundry.sh/ | Fork testing, invariant campaigns, pinned-block PoCs |
| Daian et al., "Flash Boys 2.0" | https://arxiv.org/abs/1904.05234 | Foundational front-running/MEV formalisation |
| Aave documentation, Flash Loans | https://aave.com/docs/developers/flash-loans | Production flash-loan interface and fee behaviour |
| Balancer documentation | https://docs.balancer.fi/ | Weighted pools and spot-price oracle warnings |
| Curve documentation | https://docs.curve.fi/ | StableSwap invariant behaviour |

Incident figures remain governed by the loss-accounting convention
in the Overview: protocol loss, attacker profit, and recovered
funds are three different numbers, and each cited figure names its
source class from the credibility ranking above.


---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
