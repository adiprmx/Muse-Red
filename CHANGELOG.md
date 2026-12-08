# Changelog

All notable changes to `muse-red` are documented here. Versions follow
Semantic Versioning. First public release: **v1.0.0, 2026-12-08**.

## [Unreleased]

Nothing yet.

## [1.0.1] — 2026-12-08

### Added — Security Operations (SOC)

- New category, **Security Operations (SOC)** (`Skills/security-operations/`),
  with three skills: `soc-alert-triage`, `siem-log-analysis`, and
  `network-security-monitoring`. v1.0.0 shipped 87 offensive skills against
  8 blue-team ones; this patch starts closing that gap on the operations
  side — the queue where alerts are triaged, and the logs everything else
  is built on.
- Library totals now **130 skills across 36 categories**, validator 130/130.

## [1.0.0] — 2026-12-08

First public release. Everything below landed on day one.

### Added — the library (2026-12-08)

- Catalogue of **127 skills across 35 categories** (`catalogue.json`), each a
  single self-contained `SKILL.md` written to one uniform standard:
  authorization gate first, numbered workflow, technique tables, Evidence ->
  Finding -> Path reporting, closing self-check, minimum 350 substantive
  lines with no ceiling (29 files exceed 1,000 lines; library total 104,404
  lines).
- Master router `SKILL.md` at the repository root: one file mapping and
  routing the whole library, with an authorization gate that applies to every
  skill.
- Full team spectrum: red (offensive + reverse engineering), blue
  (forensics, threat hunting, detection engineering, code audit), purple
  (purple-team operations, adversary emulation testing), yellow (secure code
  review), white (GRC, privacy).
- Full hat spectrum framing: black-hat technique surface taught strictly for
  white-hat purposes, with explicit gray-hat / responsible-disclosure
  methodology in the Utility & Reporting category.
- Audiences in priority order: Muse first (native install paths and
  triggers), other AI agents (portable plain-Markdown skills), and human
  learners (`LEARNING-PATH.md` ordered routes, a difficulty `Level:` line in
  every skill, worked walkthroughs and Sources & references in flagship
  skills).
- `NOTICE.md` authorship and priority record, and an authorship footer in
  every skill file.
- Tooling: `tools/validate-skills.py` (the library standard as an executable
  check), `tools/regen-index.py` (generates `muse-skills.json`), an
  `install.sh` with interactive target prompt, `--category`, `--list` with
  counts, `--dry-run`, and `--help`, and a GitHub Actions workflow
  (`.github/workflows/validate.yml`) running validation and index-drift
  checks on every push and pull request.
- `TESTING.md` with the real validation, install, and link-integrity results.

### Changed

- License: the project uses its own **Muse-Red License (MRL) v1.0** —
  attribution required, the Muse-Red name is not licensed, derivative packs
  stay under the same license, authorized use only.
- The anti-lose audit added three skills the first catalogue lacked
  (`keylogger-development`, `social-reconnaissance`, `windows-internals`)
  and deepened 30 existing skills on measured head-to-head gaps.
