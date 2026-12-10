# Reverse Engineering — branch index

*You are here: Library ▸ Reverse Engineering — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Reverse engineering is reading what a program does when nobody
> will hand you the source code — the second-largest shelf in the
> skills library (15 skills under `Arsenal/reverse-engineering/`).
> This branch teaches the reading: slowly at the first-steps twig,
> at full professional depth at the furthest leaves.

```mermaid
graph TD
    R["Reverse Engineering"]
    R --> F["● First Steps - grown"]
    F --> B["● reading-a-binary"]
    R --> T["○ Tooling - planned, ghidra-tour, ida-and-binary-ninja, radare2-first-steps"]
    R --> P["○ Platforms - planned, apk-reversing-explained, dotnet-and-js-reversing, go-rust-and-macos-reversing"]
    R --> S["○ Specialist - planned, anti-analysis-explained, vm-and-dsl-reversing, protocol-reversing, diffing-and-patch-analysis"]
```

The full operator reference for this branch lives in
[Arsenal/reverse-engineering](../../Arsenal/reverse-engineering).

## Twigs

- **[First Steps](first-steps/README.md)** — *grown.* How an analyst
  meets an unknown binary and starts asking it questions.
- **Tooling** — *planned.* The workbenches: `ghidra-tour`,
  `ida-and-binary-ninja`, `radare2-first-steps`.
- **Platforms** — *planned.* Each ecosystem's binaries have their
  own accent: `apk-reversing-explained`, `dotnet-and-js-reversing`,
  `go-rust-and-macos-reversing`.
- **Specialist** — *planned.* The deep water:
  `anti-analysis-explained`, `vm-and-dsl-reversing`,
  `protocol-reversing`, `diffing-and-patch-analysis`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
