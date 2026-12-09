# Security Policy

## Authorized use only

> [!CAUTION]
> Muse-Red is a methodology library for **authorized** security work: engagements on systems you own, systems you have explicit written permission to test, bug-bounty programs within their published scope, security research in controlled environments, and CTFs.
>
> Using these skills against targets without authorization is misuse and is not supported by this project.

## Every skill carries an authorization gate

Each `SKILL.md` in this library starts by requiring the operator to record target, scope, and authorization before any active testing. Skills are written to produce proof-of-concept evidence, not destructive payloads, and to stop at the scope boundary.

## Reporting a problem with this library

If a skill contains an error that could cause harm when followed as written (wrong target defaults, unsafe commands presented without scope warnings, a credential or real target leaked into an example), report it privately rather than opening a public issue:

- Use GitHub's private vulnerability reporting on this repository, or contact the owner through the profile on this account.
- Include the affected file(s) and commit hash, a description of the issue and its impact, and reproduction steps if applicable.

The owner aims to acknowledge reports within 72 hours and to resolve confirmed issues within 14 days. Please allow that window before any public disclosure of a library defect.
