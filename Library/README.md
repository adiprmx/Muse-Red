# The Library — Muse-Red for human readers

*Bahasa Indonesia: [README.id.md](README.id.md)*

This folder is the **teacher and library for everyone**.

> [!TIP]
> The other half of this repository, `Skills/`, is a workbench: 155
> operator references written for AI agents and working professionals,
> each one dense, gated, and complete. This folder is the opposite
> posture toward the same knowledge. It assumes nothing. It starts
> where a layperson actually stands — *"I typed an address and a page
> appeared"* — and walks up, rung by rung, until the reader genuinely
> understands the same ground the professionals work on. Simple words,
> never simplified ideas: the depth is all here, reached gradually.

It serves two audiences at once, and the tree is how. The trunk and
the lower rungs teach from zero. The deeper twigs and the furthest
leaves are written at full professional depth for readers who
already know the ground — no beginner scaffolding slows them there,
and no beginner is ever dropped into deep water unmarked. Every
chapter carries an honest level marker near its top:

- **Start here** — no background assumed at all.
- **Going deeper** — assumes the trunk foundations (chapters 01–03
  below); every new term is still explained at first use.
- **Furthest leaves** — full professional depth, for readers who
  already stand on the branch.

## One tree, two languages

Every leaf in this tree is a **pair**: `chapter.md` in English (the
repository's default) and `chapter.id.md` in Indonesian, side by
side in the same folder. The Indonesian version is a full rendering
of the same chapter — same structure, same depth, same code — never
a summary and never the lesser version. This file has its twin at
[README.id.md](README.id.md), and so does every branch and twig
index. A wave ships pairs, or it does not ship.

## How the tree is shaped

- **Trunk** — this folder's root. The front door (this file), the
  about chapter, and the foundations every reader starts from.
- **Branches** — one per major domain, mirroring the `Skills/`
  category map as the starting canopy. Each branch is a folder with
  its own index (`README.md`) that links up to the trunk and down
  to its twigs and leaves.
- **Twigs** — topic clusters inside a branch, as subfolders. Twigs
  split into sub-twigs wherever the subject genuinely splits again:
  the nesting is recursive and uncapped, as deep as the knowledge
  structure goes, and every level that holds more than a few leaves
  keeps its own small index linking up and down.
- **Leaves** — the chapters. Every leaf hangs from exactly one twig
  or branch, and links back up to its index and the trunk, so a
  reader can always climb back.

Cross-cutting wings stand beside the branches: **Concepts** (the
tree's dictionary shelf) and **History** (background and landmark
explainers with no `Skills/` counterpart). Guided tracks — ordered
routes through many branches — live in
[LEARNING-PATH.md](../LEARNING-PATH.md), because a track is a path
through the tree, not another shelf.

## The laws of the tree

1. **Furthest-leaf completeness.** Every branch is followed to its
   furthest natural leaf. No branch is truncated midway for
   convenience; no cluster is left as a single summary leaf when
   the subject genuinely splits further. The build-out plan below
   enumerates the full intended tree — every branch, twig and
   planned leaf cluster named — so "complete" is a checkable
   state, not a feeling. Waves check leaves off against it.
2. **Free expansion.** The tree is not caged by the current
   `Skills/` map. New branches sprout wherever the knowledge
   genuinely leads — new domains, hybrid branches that span
   categories, background wings with no skills counterpart. The
   map below is a living map: it is extended as the tree grows,
   and completeness is always measured against the current full
   map, never against a frozen first draft.
3. **Growth rule.** The tree grows by adding twigs and leaves to
   existing branches, or a new branch off the trunk — never by
   restructuring the trunk.
4. **Anti-pengorbanan (no sacrifice).** Serving laypeople never
   costs depth, accuracy or completeness anywhere in the tree.
   The teaching layer is an addition built on top of full
   substance, never a trade against it. If a chapter cannot be
   both gentle and complete at once, the fix is structure — split
   it into rungs, layer it, add a twig — never dilution. The same
   holds between languages: neither version of a pair is lesser.
5. **Truth rules.** Everything here obeys the repository's standing
   discipline: every technique and fact is real and sourceable,
   every code block is real working code (never example, dummy or
   decorative code), and nothing is invented for length. This
   library teaches and explains; by deliberate decision it ships
   **no labs and no practice targets** — readers practise on their
   own systems, under the authorization framing taught in trunk
   chapter 03.

## How to read

- **Brand new?** Climb the trunk in order: chapter 00 (what this
  library is), then 01, 02, 03. Keep the
  [Glossary](concepts/glossary.md) open beside you. Then pick the
  branch that matches your curiosity and follow its index down.
- **Already knowledgeable?** Skip the trunk, read the level
  markers, and go straight to the twig you need — or cross to the
  matching `Skills/` file for the full operator reference.
- **Following a goal?** [LEARNING-PATH.md](../LEARNING-PATH.md)
  lays out per-track routes (foundations → offensive → defensive
  → purple → reverse engineering) that alternate Library chapters
  with the skills they unlock.

## The tree

● = grown (a real chapter you can read now) · ○ = on the map
(planned; named here and in the build-out plan — no empty files)

```
Library/                                    ← the trunk
├── README.md                               ← this front door (+ README.id.md)
├── 00-about-this-library.md                ● what this library is, and how it is built
├── 01-foundations-how-the-web-works.md     ● Start here: the web, from zero
├── 02-foundations-networks-systems-and-identity.md
│                                           ● Start here: networks, systems, identity
├── 03-foundations-how-security-work-is-framed.md
│                                           ● Start here: authorization, scope, evidence, reporting
├── 04-foundations-how-code-runs.md         ○ planned: processes, memory, and code from zero
├── 05-foundations-reading-logs-and-packets.md
│                                           ○ planned: reading the two raw materials of the field
│
├── concepts/                               ← wing: the dictionary shelf
│   ├── glossary.md                         ● 124 terms, defined for humans
│   └── ○ encryption-explained · hashing-explained · trust-and-identity · the-language-of-risk
│
├── history/                                ○ wing (planned): background & landmarks
│   └── ○ how-the-professions-split · landmark-incidents-explained
│       · how-the-web-got-its-attack-surface · the-rise-of-the-soc
│
├── web/                    (24 skills)     ● branch grown
│   ├── injection/                          ● twig grown
│   │   └── sql-injection-walkthrough.md    ●
│   └── ○ browser-side · server-side · application-logic
├── api/                    (4 skills)      ○ branch
│   └── ○ discovery-and-design · auth-on-apis
├── auth/                   (5 skills)      ● branch grown
│   ├── tokens-and-sessions/                ● twig grown
│   │   └── jwt-walkthrough.md              ●
│   └── ○ federation · passwords-and-recovery
├── active-directory/       (4 skills)      ○ branch
│   └── ○ directory-foundations · abuse-paths
├── recon/                  (5 skills)      ● branch grown
│   ├── osint/                              ● twig grown
│   │   └── recon-workflow-walkthrough.md   ●
│   └── ○ dns-and-domains · personas
├── network/                (3 skills)      ○ branch
│   └── ○ local-network · edge-devices
├── wireless/               (11 skills)     ● branch grown
│   ├── radio-basics-explained.md           ● (branch-root leaf: the physics)
│   └── ○ wifi · short-range · wide-area-and-sdr
├── cloud/                  (5 skills)      ○ branch
│   └── ○ cloud-foundations · saas-suites
├── mobile/                 (2 skills)      ○ branch
│   └── ○ app-testing
├── iot/                    (6 skills)      ○ branch
│   └── ○ firmware · hardware · advanced-techniques
├── infrastructure/         (7 skills)      ○ branch
│   └── ○ initial-access-and-ops · command-and-control · evasion-and-opsec
├── exploit-dev/            (5 skills)      ● branch grown
│   ├── memory-corruption/                  ● twig grown
│   │   └── what-a-crash-really-is.md       ●
│   └── ○ mitigations
├── fuzzing/                (4 skills)      ○ branch
│   └── ○ fuzzing-craft · vulnerability-research
├── cryptography/           (2 skills)      ○ branch
│   └── ○ applied-crypto
├── privilege-escalation/   (2 skills)      ○ branch
│   └── ○ linux · windows
├── post-exploitation/      (3 skills)      ○ branch
│   └── ○ movement-and-persistence · exfiltration
├── database/               (1 skill)       ○ branch
│   └── ○ database-security
├── social-engineering/     (3 skills)      ○ branch
│   └── ○ phishing · voice-and-sms
├── supply-chain/           (3 skills)      ○ branch
│   └── ○ dependencies · pipelines
├── ai-security/            (2 skills)      ○ branch
│   └── ○ llm-security
├── ot-ics/                 (1 skill)       ○ branch
│   └── ○ industrial-systems
├── thick-client/           (3 skills)      ○ branch
│   └── ○ desktop-and-browser
├── reverse-engineering/    (15 skills)     ● branch grown
│   ├── first-steps/                        ● twig grown
│   │   └── reading-a-binary.md             ●
│   └── ○ tooling · platforms · specialist
├── malware/                (2 skills)      ○ branch
│   └── ○ analysis · detection-content
├── security-operations/    (5 skills)      ● branch grown
│   ├── alert-triage/                       ● twig grown
│   │   └── soc-alert-triage-walkthrough.md ●
│   └── ○ logs-and-monitoring · platforms-and-automation
├── forensics/              (3 skills)      ○ branch
│   └── ○ disk-and-memory · response
├── threat/                 (3 skills)      ○ branch
│   └── ○ intelligence · hunting-and-detection
├── code-audit/             (2 skills)      ○ branch
│   └── ○ review-craft
├── utility/                (3 skills)      ○ branch
│   └── ○ reporting-craft · rapid-assessment
├── blockchain/             (3 skills)      ○ branch
│   └── ○ smart-contracts · wallets
├── physical/               (2 skills)      ○ branch
│   └── ○ access-control · entry
├── automotive/             (2 skills)      ○ branch
│   └── ○ vehicle-systems
├── telecom/                (1 skill)       ○ branch
│   └── ○ mobile-networks
├── grc-privacy/            (4 skills)      ○ branch
│   └── ○ governance · privacy-and-programs
├── game/                   (1 skill)       ○ branch
│   └── ○ game-security
└── purple-team/            (4 skills)      ○ branch
    └── ○ emulation · operations
```

Every ● leaf above exists as an English + Indonesian pair. Every
○ name is a commitment recorded in the plan below — not a file,
and never an empty placeholder.

## The build-out plan

The full intended tree, branch by branch. Each enumerated chapter
implies its bilingual pair. Waves grow leaves against this list and
check them off; the list itself grows when the tree sprouts
somewhere new (law 2). Grown leaves are marked ●.

**Trunk.** ● 00-about · ● 01-web · ● 02-networks-systems-identity ·
● 03-framing · ○ 04-how-code-runs · ○ 05-reading-logs-and-packets

**Concepts wing.** ● glossary · ○ encryption-explained ·
○ hashing-explained · ○ trust-and-identity · ○ the-language-of-risk

**History wing.** ○ how-the-professions-split ·
○ landmark-incidents-explained · ○ how-the-web-got-its-attack-surface ·
○ the-rise-of-the-soc

**web** — injection: ● sql-injection-walkthrough ·
○ xss-explained · ○ nosql-and-ldap-injection-explained ·
○ ssti-and-xxe-explained · ○ prototype-pollution-explained ·
browser-side: ○ csrf-and-cors-explained ·
○ open-redirects-and-parameter-pollution · server-side:
○ ssrf-explained · ○ file-uploads-explained ·
○ deserialization-explained · ○ request-smuggling-and-race-conditions ·
application-logic: ○ idor-and-access-control-explained ·
○ business-logic-explained · ○ cache-attacks-explained ·
○ graphql-and-websockets-explained · ○ http3-and-quic-explained ·
○ waf-bypass-and-rce-chains

**api** — discovery-and-design: ○ how-apis-are-found ·
○ rest-explained · auth-on-apis: ○ api-keys-tokens-and-authorization ·
○ grpc-explained · ○ rate-limits-and-abuse

**auth** — tokens-and-sessions: ● jwt-walkthrough ·
○ session-and-cookie-explained · ○ oauth-and-oidc-explained ·
federation: ○ saml-and-sso-explained ·
○ identity-providers-explained · passwords-and-recovery:
○ passwords-and-mfa-explained · ○ account-recovery-explained

**active-directory** — directory-foundations:
○ how-active-directory-works · ○ kerberos-explained · abuse-paths:
○ ad-cs-explained · ○ windows-internals-tour

**recon** — osint: ● recon-workflow-walkthrough ·
○ osint-tooling-tour · ○ social-reconnaissance-explained ·
dns-and-domains: ○ dns-attacks-explained · personas:
○ persona-development-explained

**network** — local-network: ○ layer-2-and-3-explained ·
○ mitm-explained · edge-devices: ○ edge-device-exploitation-explained

**wireless** — branch root: ● radio-basics-explained · wifi:
○ wifi-security-explained · ○ wpa2-and-wpa3-explained ·
○ enterprise-wifi-and-evil-twins · ○ wps-explained · short-range:
○ bluetooth-and-ble-explained · ○ zigbee-zwave-and-mesh-explained ·
wide-area-and-sdr: ○ lorawan-explained · ○ sdr-first-steps ·
○ gps-and-gnss-spoofing-explained

**cloud** — cloud-foundations: ○ how-cloud-identity-works ·
○ containers-and-kubernetes-explained · saas-suites:
○ m365-explained · ○ google-workspace-explained

**mobile** — app-testing: ○ mobile-app-pentesting-explained ·
○ runtime-instrumentation-explained

**iot** — firmware: ○ firmware-pentesting-explained · hardware:
○ hardware-interfaces-explained · ○ embedded-protocols-explained ·
advanced-techniques: ○ fault-injection-explained · ○ rtos-explained

**infrastructure** — initial-access-and-ops:
○ initial-access-explained · ○ advanced-operations-tour ·
command-and-control: ○ c2-infrastructure-explained ·
evasion-and-opsec: ○ edr-evasion-explained · ○ opsec-explained ·
○ shellcode-and-keyloggers-explained

**exploit-dev** — memory-corruption: ● what-a-crash-really-is ·
○ basic-exploitation-explained · mitigations:
○ mitigations-explained · ○ from-crash-to-chain

**fuzzing** — fuzzing-craft: ○ fuzzing-explained ·
○ harness-engineering-explained · vulnerability-research:
○ bug-identification-explained · ○ vulnerability-classes-tour

**cryptography** — applied-crypto:
○ crypto-implementation-attacks-explained · ○ tls-explained

**privilege-escalation** — linux: ○ linux-privesc-explained ·
windows: ○ windows-privesc-explained

**post-exploitation** — movement-and-persistence:
○ lateral-movement-explained · ○ persistence-explained ·
exfiltration: ○ data-exfiltration-explained

**database** — database-security: ○ database-security-explained

**social-engineering** — phishing: ○ phishing-campaigns-explained ·
○ email-security-explained · voice-and-sms:
○ vishing-and-smishing-explained

**supply-chain** — dependencies: ○ supply-chain-attacks-explained ·
○ dependency-confusion-explained · pipelines:
○ cicd-attacks-explained

**ai-security** — llm-security: ○ llm-security-explained ·
○ ai-agent-abuse-explained

**ot-ics** — industrial-systems: ○ ot-ics-explained ·
○ industrial-protocols-tour

**thick-client** — desktop-and-browser: ○ thick-client-explained ·
○ desktop-apps-explained · ○ browser-extensions-explained

**reverse-engineering** — first-steps: ● reading-a-binary ·
○ the-re-workflow-explained · tooling: ○ ghidra-tour ·
○ ida-and-binary-ninja · ○ radare2-first-steps · platforms:
○ apk-reversing-explained · ○ dotnet-and-js-reversing ·
○ go-rust-and-macos-reversing · specialist:
○ anti-analysis-explained · ○ vm-and-dsl-reversing ·
○ protocol-reversing · ○ diffing-and-patch-analysis

**malware** — analysis: ○ malware-analysis-explained ·
detection-content: ○ detection-content-explained

**security-operations** — alert-triage:
● soc-alert-triage-walkthrough · ○ escalation-explained ·
logs-and-monitoring: ○ siem-and-log-analysis-explained ·
○ network-monitoring-explained · platforms-and-automation:
○ edr-xdr-explained · ○ soar-explained

**forensics** — disk-and-memory: ○ digital-forensics-explained ·
○ memory-forensics-explained · response:
○ incident-response-explained

**threat** — intelligence: ○ threat-intelligence-explained ·
hunting-and-detection: ○ threat-hunting-explained ·
○ detection-engineering-explained

**code-audit** — review-craft: ○ secure-code-review-explained ·
○ sast-explained

**utility** — reporting-craft: ○ security-reporting-explained ·
○ evidence-review-explained · rapid-assessment:
○ fast-checking-explained

**blockchain** — smart-contracts: ○ smart-contract-audit-explained ·
○ defi-attacks-explained · wallets: ○ wallet-signing-explained

**physical** — access-control: ○ badge-and-rfid-explained ·
entry: ○ physical-entry-explained

**automotive** — vehicle-systems: ○ can-bus-and-ecu-explained ·
○ keyfobs-and-telematics-explained

**telecom** — mobile-networks: ○ 5g-security-explained ·
○ sim-swap-explained

**grc-privacy** — governance: ○ risk-assessment-explained ·
○ threat-modeling-explained · privacy-and-programs:
○ privacy-engineering-explained · ○ appsec-programs-explained

**game** — game-security: ○ anticheat-explained

**purple-team** — emulation: ○ adversary-emulation-explained ·
○ breach-simulation-explained · operations:
○ purple-team-operations-explained ·
○ threat-informed-defense-explained

## How the Library connects to the rest of the repository

- **Skills/** is the workbench this tree teaches toward. Every
  branch here mirrors a `Skills/` category, and grown leaves link
  into their matching `SKILL.md` as the full reference.
- **LEARNING-PATH.md** is the route map: it sequences Library
  chapters and skills into tracks, so a reader always knows what
  to climb next.
- **The root SKILL.md** is the agents' router into `Skills/`; it
  does not route the Library — this file does.
- The validator and CI guard `Skills/`; the Library is guarded by
  the pairing rule and the laws above, checked at every release.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
