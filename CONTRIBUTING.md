# Contributing to Muse-Red

> [!IMPORTANT]
> Every skill in this library follows one standard. A contribution that does not meet it will be sent back, however good the content is.

## The skill standard

1. **One file, complete.** A skill is a single self-contained `SKILL.md`. It must never instruct the reader (human or AI) to read another file first. References to external standards (OWASP, MITRE ATT&CK) are citations, not dependencies.
2. **Frontmatter.** `name` (kebab-case, matches the folder) and `description` (what it does + when to use it — this is the trigger, write it precisely).
3. **Authorization gate first.** Target, scope, and authorization are recorded before any active step.
4. **Structure (uniform, in this order):** Overview → When to use → Authorization & scope → Workflow (numbered phases) → Techniques (tables over prose walls) → Tooling → Evidence & reporting (Evidence -> Finding -> Path) → Self-check checklist.
5. **Depth.** Minimum 350 substantive lines for a single topic, with **no ceiling** — depth follows the topic's real technique surface, and flagship topics in this library exceed 1,000–2,000 lines. Techniques must be specific (named variants, conditions, edge cases), never generic filler. If a draft is thin, expand the technique coverage — do not pad. Every named technique must be real and sourceable; invented techniques, payloads, or statistics are rejected on sight.
6. **English.** All skills are written in English. Security terminology stays in its standard English form.
7. **Original writing.** Taxonomy may be inspired by other libraries; prose, examples, and structure of expression must be original to this project.

## Adding a skill

1. Add the entry to `tree.json` under `arsenal.categories` (slug, title, focus).
2. Create `Arsenal/<category>/<skill>/SKILL.md` following the standard.
3. Run `python3 tools/validate-skills.py` — it must pass clean.
4. Run `python3 tools/regen-index.py` to refresh `tree.json` (statuses, paths, Library pairs) and update the master index tables in `SKILL.md`.
5. Update `CHANGELOG.md` under `[Unreleased]`.
