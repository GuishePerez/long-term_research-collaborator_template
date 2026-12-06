# designs/

Working material that is neither the roadmap nor a finished result.

| Path | Owner | Holds |
| --- | --- | --- |
| `designs/<session>/` | That specialist session only | Plans sent for review, drafts, `handover_<date>.md`, optional `kickoff_<date>.md` |
| `designs/<topic>/` | The coordinator | Design notes for a cross-repository topic |
| `designs/kickoffs/<session>.md` | The coordinator | The current kickoff for each session; `scripts/launch-specialists.sh` sends it |
| `designs/ops-inventory.md` | The coordinator | Optional operations inventory (template in `_templates/`) |
| `designs/_templates/` | — | `handover.md`, `ops-inventory.md`, `build-rules.md`, `coding-standards.md`, `kickoff-build.md`; copy, do not edit in place |

`<session>` is the session's name, e.g. `<repo>-spec`. A new handover never overwrites an old one:
it is a new dated file whose first line says which one it supersedes.
