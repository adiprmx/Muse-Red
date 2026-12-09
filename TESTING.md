# Testing

Evidence of the checks this library actually runs, with the results from the
most recent full run (2026-12-08, against the complete 127-skill catalogue).
> [!NOTE]
> Re-run them yourself with the commands shown — nothing here requires private infrastructure.

## 1. Skill-standard validation (runs in CI)

```bash
python3 tools/validate-skills.py
```

Checks every written skill for: frontmatter with a matching `name` and a
`description` of at least 80 characters, the authorization gate, all required
sections (When to use, Authorization, Workflow, Tooling, Evidence, Self-check),
the 350-line minimum depth, self-containment (no pointers to local reference
files), and English-only text.

Latest result:

```text
written skills checked: 127
planned, not yet written: 0
all written skills pass the standard
```

The same check runs on every push and pull request via
`.github/workflows/validate.yml`, together with an index-drift check
(`tools/regen-index.py` must leave `muse-skills.json` unchanged).

## 2. Install test (clean directory)

```bash
./install.sh --target /tmp/muse-red-test/full          # full install
./install.sh --target /tmp/muse-red-test/webonly --category web
./install.sh --list                                     # categories with counts
./install.sh --target /tmp/x --category nope            # correctly rejected
```

Latest result: full install landed 128 `SKILL.md` files (127 skills + the
master router); the `web` category install landed 17 (16 skills + router);
`--list` printed all 35 categories with per-category counts; an unknown
category was rejected with an error and the category list. The validator was
then run against the installed copy (with `tools/` and `catalogue.json`
copied alongside) and passed 127/127 — the installed tree is identical in
quality to the source tree.

## 3. Master-router link integrity

Every skill link in the root `SKILL.md` index was resolved against the file
system: **127 links, 0 missing targets.**

## 4. Release-day verification (2026-12-08)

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
