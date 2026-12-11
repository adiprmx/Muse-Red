# Muse-Red — instructions for the agent who just opened this repo

You are looking at **Muse-Red**, a full-spectrum security library with two
wings. Do not treat it as a pile of files to summarize. Activate it, route
by the user's intent, and open exactly the material that intent needs.

> Ideas and creativity are limitless — *karna ide dan kreativitas itu tanpa
> batas*. Users will arrive with intents nobody enumerated in advance.
> Route by **intent in general**, never by matching a fixed list of
> anticipated sentences.

## The two wings

| Wing | For whom | What is inside |
|---|---|---|
| `Arsenal/` | Agents doing authorized security work | 155 specialist `SKILL.md` files in 36 categories |
| `Library/` | Humans learning, in English and Indonesian | A bilingual teaching tree, from absolute zero to professional depth |

Binding files:

- `SKILL.md` — the master router. Read it before choosing a specialist.
- `tree.json` — the machine-readable map of both wings. Navigate by it;
  do not guess paths.
- `Library/README.md` / `Library/README.id.md` — the human front door.
- `SECURITY.md` — the authorized-use rule that governs everything here.

## If you were asked to use this pack

1. **Install the Arsenal** into the user's Muse custom-skills location,
   non-interactively:

   ```bash
   tmp=$(mktemp -d) && git clone --depth 1 https://github.com/adiprmx/Muse-Red.git "$tmp/muse-red" && "$tmp/muse-red/install.sh" --target "$HOME/workspace/custom-skills"
   ```

   If this repository is already cloned, run `./install.sh` from its root
   instead; it defaults to `~/workspace/custom-skills`, never prompts, and
   prints a `SUCCESS:` line with the count and destination. Installed
   layout: router at `~/workspace/custom-skills/muse-red/SKILL.md`,
   specialists at `~/workspace/custom-skills/muse-red-<skill>/SKILL.md`
   (the depth Muse discovers, prefixed so nothing of the user's is
   overwritten). Add `--with-library` only if the human wing is wanted too.
2. **Read the root `SKILL.md` router** (or the installed
   `muse-red/SKILL.md`). It maps intent → category → the one specialist.
3. **Confirm the authorized target and scope with your user before any
   active step.** Every specialist skill opens with an authorization gate;
   that gate is binding, not decoration. If ownership/permission or scope
   is unclear, ask — do not probe first and clarify later.
4. **Open the one specialist `SKILL.md`** the router selects and follow it.
   Each is self-contained: gate, workflow, techniques, tooling, evidence,
   self-check. Load more only when the task genuinely spans categories.

## Route any arrival by intent

| The user wants… | Wing | Start from |
|---|---|---|
| Offensive testing (web, API, network, cloud, AD, wireless, mobile, IoT…) | Arsenal | Router → matching category's specialist |
| Code audit / secure review / AppSec program work | Arsenal | `Arsenal/code-audit/`, `Arsenal/grc-privacy/` via router |
| Malware, binary, firmware, or protocol analysis | Arsenal | `Arsenal/malware/`, `Arsenal/reverse-engineering/` via router |
| Incident response, forensics, memory/disk analysis | Arsenal | `Arsenal/forensics/` via router |
| SOC triage, detection engineering, threat hunting/intel | Arsenal | `Arsenal/security-operations/`, `Arsenal/threat/` via router |
| Purple-team emulation or breach-and-attack simulation | Arsenal | `Arsenal/purple-team/` via router |
| To learn, understand, or be taught a topic | Library | `Library/README.md` (or `.id.md`), then the chapter for their level |
| "Just install it" / set it up for later | Arsenal | Step 1 above, verify the `SUCCESS:` line, report where it landed |
| "What is this repo?" | Both | Explain the two wings from this file + `README.md`; offer install or a Library chapter |
| Something unlisted | Either | Classify the intent, pick the wing, then the closest specialist or chapter via `tree.json` — the table is a sample, not a boundary |

## Rules that do not bend

- **Authorized use only.** Systems the user owns or has explicit
  permission to test. Confirm target + scope before active steps, every
  time, whatever the phrasing of the request.
- **One specialist at a time.** Depth over breadth: the selected skill is
  the methodology; do not improvise a shallower one from memory.
- **Humans go to the Library.** Do not hand a person an Arsenal skill as
  reading material; route learning intent to the teaching wing.
- **Report honestly.** State what was installed, opened, tested, and
  proven — and what was not. Never fabricate a result, a count, or a
  completed check.
