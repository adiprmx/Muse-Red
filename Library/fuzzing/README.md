# Fuzzing & Vulnerability Research — branch index

*You are here: Library ▸ Fuzzing & Vulnerability Research — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Programs break on the inputs nobody imagined. This branch teaches
> how to imagine those inputs by the million, automatically — how
> fuzzers feed programs mutated nonsense, watch where the program
> goes, and keep whatever makes it stumble — and how the stumbles
> are then read, honestly, as bugs. It is the human companion to
> the 4 skills under `Arsenal/fuzzing/`; climb the trunk first
> (foundations chapter 04 covers how code runs, processes, and
> memory).

```mermaid
graph TD
    A["Fuzzing and Vulnerability Research"]
    A --> C["● Fuzzing Craft - grown"]
    C --> C1["● fuzzing-explained"]
    C --> C2["○ harness-engineering-explained"]
    A --> V["○ Vulnerability Research - planned"]
    V --> V1["○ bug-identification-explained"]
    V --> V2["○ vulnerability-classes-tour"]
```

The full operator reference for this branch lives in
[Arsenal/fuzzing](../../Arsenal/fuzzing).

## Twigs

- **[Fuzzing Craft](fuzzing-craft/README.md)** — *grown.* The
  craft itself: feeding programs nonsense on purpose, guiding the
  search by coverage, building the harness, and triaging what
  falls out.
- **Vulnerability Research** — *planned.* Reading the harvest:
  telling one bug from another, and touring the classes they fall
  into: `bug-identification-explained`,
  `vulnerability-classes-tour`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
