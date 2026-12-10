# Active Directory & Windows — branch index

*You are here: Library ▸ Active Directory & Windows — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> Almost every office network in the world keeps one book: who
> works here, which machines are ours, and who may touch what.
> This branch teaches how that book is built — and how its pages
> get misread. It is the human companion to the 4 skills under
> `Arsenal/active-directory/`; climb the trunk first (foundations
> chapter 02 covers identity from zero).

```mermaid
graph TD
    A["Active Directory and Windows"]
    A --> D["● Directory Foundations - grown"]
    D --> H["● how-active-directory-works"]
    D --> K["○ kerberos-explained"]
    A --> B["○ Abuse Paths - planned"]
    B --> C["○ ad-cs-explained"]
    B --> W["○ windows-internals-tour"]
```

The full operator reference for this branch lives in
[Arsenal/active-directory](../../Arsenal/active-directory).

## Twigs

- **[Directory Foundations](directory-foundations/README.md)** — *grown.*
  The directory itself: objects, domains, forests, and the
  librarians who keep them.
- **Abuse Paths** — *planned.* How ordinary rights chain into
  control: `ad-cs-explained`, `windows-internals-tour`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
