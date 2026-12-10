# Testing

Evidence of the checks this library actually runs, with the results from the
most recent full run (2026-12-10, against the complete 155-skill Arsenal
and the 124-file Library, v1.0.13 two-wing layout).
> [!NOTE]
> Re-run them yourself with the commands shown — nothing here requires private infrastructure.

## 1. Skill-standard validation (runs in CI)

```bash
python3 tools/validate-skills.py
```

Checks every written skill in `Arsenal/` for: frontmatter with a matching
`name` and a `description` of at least 80 characters, the authorization
gate, all required sections (When to use, Authorization, Workflow, Tooling,
Evidence, Self-check), the 350-line minimum depth, self-containment (no
pointers to local reference files), and English-only text. The planned-skill
list comes from `tree.json`, the single index of both wings.

Latest result:

```text
written skills checked: 155
planned, not yet written: 0
all written skills pass the standard
```

The same check runs on every push and pull request via
`.github/workflows/validate.yml`, together with an index-drift check
(`tools/regen-index.py` must leave `tree.json` unchanged).

## 2. Install test (clean directory)

```bash
./install.sh --target /tmp/muse-red-test/full --with-library
./install.sh --target /tmp/muse-red-test/webonly --category web
./install.sh --list                                     # categories with counts
./install.sh --target /tmp/x --category nope            # correctly rejected
python3 tools/validate-skills.py /tmp/muse-red-test/full
```

Latest result: full install landed 156 `SKILL.md` files (155 skills + the
master router), `tree.json`, and all 124 Library files; the `web` category
install landed 25 (24 skills + router); `--list` printed all 36 categories
with per-category counts (read from `tree.json`); an unknown category was
rejected with an error and the category list. The validator run against the
installed copy passed 155/155. A simulated pre-1.0.13 clone (old agent-wing
layout) also installs cleanly, preserving its layout in the target.

## 3. Whole-repo link integrity

Every internal Markdown link in the repository — README pair, master
router, learning-path pair, the whole Library tree, and Arsenal
cross-references — was resolved against the file system:
**958 links, 0 missing targets.**

## 4. Library pairing

Every Library leaf is an English + Indonesian pair. Mechanically verified:
**62/62 pairs**, with identical alert/diagram/diff counts per pair and
byte-identical code blocks between twins.

## 5. Release-day verification (2026-12-08)

Before the v1.0.0 public flip, the release tree was cloned fresh, installed
with `install.sh --target` into a clean directory, and validated there:
**128 files installed (127 skills + master router), validator 127/127 pass**
on the installed copy. The head-to-head benchmark was re-checked the same
day: the incumbent is unchanged since 2026-11-17 (79 skills, 23 categories),
so the audit verdict in force at release is current.

## What is not claimed

No live-agent run log is published yet: trigger behaviour in a fresh Muse
session is exercised by the install paths above and the frontmatter standard,
but this repository does not ship recorded agent sessions. That gap is known
and tracked; it is not papered over with sample transcripts.
