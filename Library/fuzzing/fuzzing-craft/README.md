# Fuzzing Craft — twig index

*You are here: Library ▸ Fuzzing & Vulnerability Research ▸ Fuzzing Craft — up to the [Fuzzing branch](../README.md) · [Library front door](../../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> This twig is the craft of breaking programs on purpose, in a
> lab, before the world does it by accident: build a small doorway
> into one function, let a fuzzer pour mutated inputs through it
> by the million, and learn to read a crash as a clue rather than
> a trophy. One idea runs through every leaf here — the machine
> imagines inputs far faster than any human, and the human's job
> is to aim it and to judge what it finds.

```mermaid
graph TD
    F["Fuzzing Craft"]
    F --> E["● fuzzing-explained"]
    F --> H["○ harness-engineering-explained"]
```

## Grown leaves

- **[Fuzzing, Explained: Breaking Programs by Feeding Them Nonsense](fuzzing-explained.md)**
  — *Level: Going deeper.* The whole craft in one walk: dumb and
  smart fuzzing, coverage as the fuzzer's sense of smell, the
  harness, one real C target with a real bug you build and run
  yourself, corpora and mutation, and honest triage. Full
  reference: [offensive-fuzzing](../../../Arsenal/fuzzing/offensive-fuzzing/SKILL.md).

## Planned leaves (on the map, not yet grown)

- `harness-engineering-explained` — the doorway in depth: writing
  harnesses that are small, fast, deterministic, and honest about
  the code they reach.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
