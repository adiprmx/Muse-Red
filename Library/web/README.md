# Web Application — branch index

*You are here: Library ▸ Web Application — back to the [Library front door](../README.md)*

*Bahasa Indonesia: [README.id.md](README.id.md)*

> [!NOTE]
> The web branch is the human companion to the largest shelf in the
> skills library: 24 skills under `Arsenal/web/`. It teaches the same
> ground as teaching, not as operator reference — start on the trunk
> (foundations chapters 01–03 at the Library root), then climb here.

```mermaid
graph TD
    W["Web Application"]
    W --> I["● Injection - grown"]
    I --> S["● sql-injection-walkthrough"]
    W --> B["○ Browser-side - planned, csrf-and-cors-explained, open-redirects-and-parameter-pollution"]
    W --> V["○ Server-side - planned, ssrf-explained, file-uploads-explained, deserialization-explained, request-smuggling-and-race-conditions"]
    W --> A["○ Application logic - planned, idor-and-access-control-explained, business-logic-explained, cache-attacks-explained, graphql-and-websockets-explained, http3-and-quic-explained, waf-bypass-and-rce-chains"]
```

The full operator reference for this branch lives in
[Arsenal/web](../../Arsenal/web).

## Twigs

- **[Injection](injection/README.md)** — *grown.* Where user input is
  treated as code or query text by a system that should have known
  better.
- **Browser-side** — *planned.* Attacks that run in, or abuse, the
  reader's own browser: `csrf-and-cors-explained`,
  `open-redirects-and-parameter-pollution`.
- **Server-side** — *planned.* Attacks on the machinery behind the
  page: `ssrf-explained`, `file-uploads-explained`,
  `deserialization-explained`, `request-smuggling-and-race-conditions`.
- **Application logic** — *planned.* Attacks on what the application
  meant, not how it was built: `idor-and-access-control-explained`,
  `business-logic-explained`, `cache-attacks-explained`,
  `graphql-and-websockets-explained`, `http3-and-quic-explained`,
  `waf-bypass-and-rce-chains`.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
