# Contributing to Muse-Red

Every skill in this library follows one standard. A contribution that does not meet it will be sent back, however good the content is.

## The skill standard

1. **One file, complete.** A skill is a single self-contained `SKILL.md`. It must never instruct the reader (human or AI) to read another file first. References to external standards (OWASP, MITRE ATT&CK) are citations, not dependencies.
2. **Frontmatter.** `name` (kebab-case, matches the folder) and `description` (what it does + when to use it — this is the trigger, write it precisely).
3. **Authorization gate first.** Target, scope, and authorization are recorded before any active step.
4. **Structure (uniform, in this order):** Overview → When to use → Authorization & scope → Workflow (numbered phases) → Techniques (tables over prose walls) → Tooling → Evidence & reporting (Evidence -> Finding -> Path) → Self-check checklist.
5. **Depth.** 350–800 substantive lines for a single topic. Techniques must be specific (named variants, conditions, edge cases), never generic filler. If a draft is thin, expand the technique coverage — do not pad.
6. **English.** All skills are written in English. Security terminology stays in its standard English form.
7. **Original writing.** Taxonomy may be inspired by other libraries; prose, examples, and structure of expression must be original to this project.

## Adding a skill

1. Add the entry to `catalogue.json` (slug, title, focus, status).
2. Create `Skills/<category>/<skill>/SKILL.md` following the standard.
3. Run `python3 tools/validate-skills.py` — it must pass clean.
4. Run `python3 tools/regen-index.py` to refresh `muse-skills.json` and the master index tables.
5. Update `STATE.md` batch log and `CHANGELOG.md`.
