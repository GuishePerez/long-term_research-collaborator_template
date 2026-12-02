#!/usr/bin/env bash
# launch-specialists.sh — start this harness's specialist sessions in the background.
#
# WHAT
#   For each repository in CLAUDE.md § Supervised repositories (or only those named), runs
#     cd <repo> && claude --bg --name <repo>-spec --add-dir <harness> \
#       --permission-mode <mode> "$(cat designs/kickoffs/<repo>-spec.md)"
#   Skips a session whose name is already running. Never launches in bypassPermissions.
#
#   <mode> is the user's choice, --mode or $SPECIALIST_MODE (default acceptEdits):
#     acceptEdits  edits go through; other commands prompt unless allowed by scripts/allow-routine.py
#     auto         the classifier decides; refused unless the push/delete ask rules are installed
#   Either way the rules from scripts/allow-routine.py must be in place first: a repository
#   with neither the push ask rule nor the opt-in feature-push deny rules is not launched.
#
# BEFORE THE FIRST LAUNCH (one-time, by the user, interactively)
#   - Trust each folder: start `claude` once in the harness and in each repository and accept the
#     trust prompt. A background session cannot answer it; the launch then fails with "not trusted".
#     Trust does not carry down into a folder that is its own git repository.
#   - macOS may ask once to let the background service access the folder (e.g. ~/Documents).
#
# HOW
#   scripts/launch-specialists.sh [--mode acceptEdits|auto] [<repo>...]
#   The claude binary: $CLAUDE_BIN, else ~/.local/bin/claude, else `claude` on PATH. A shell
#   wrapper named `claude` (some terminal apps install one) can turn subcommands such as `attach`
#   or `agents` into a prompt for a new session; call the binary by path to avoid it.

set -euo pipefail

HARNESS="$(cd "$(dirname "$0")/.." && pwd -P)"
MODE="${SPECIALIST_MODE:-acceptEdits}"
if [[ "${1:-}" == "--mode" ]]; then MODE="${2:-}"; shift 2; fi
case "$MODE" in
  acceptEdits|auto) ;;
  *) echo "--mode must be acceptEdits or auto (never bypassPermissions)" >&2; exit 2 ;;
esac

if [[ -z "${CLAUDE_BIN:-}" ]]; then
  if [[ -x "$HOME/.local/bin/claude" ]]; then CLAUDE_BIN="$HOME/.local/bin/claude"
  else CLAUDE_BIN="$(command -v claude || true)"; fi
fi
[[ -n "$CLAUDE_BIN" ]] || { echo "no claude binary found (set CLAUDE_BIN)" >&2; exit 2; }
"$CLAUDE_BIN" --help 2>/dev/null | grep -q -- '--bg' \
  || { echo "$CLAUDE_BIN has no --bg; update Claude Code" >&2; exit 2; }

# name<TAB>path<TAB>session, one line per row of the supervised-repositories table.
ROWS="$(python3 - "$HARNESS/CLAUDE.md" <<'PY'
import re, sys
text = open(sys.argv[1]).read()
m = re.search(r"<!-- repos:begin -->\n(.*?)<!-- repos:end -->", text, re.S)
if not m:
    sys.exit("CLAUDE.md: no repos markers")
for line in m.group(1).splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) >= 4 and cells[1].startswith("`/"):
        print(cells[0], cells[1].strip("`"), cells[-1].strip("`"), sep="\t")
PY
)"
[[ -n "$ROWS" ]] || { echo "no repositories with an absolute path in CLAUDE.md" >&2; exit 2; }

RUNNING="$("$CLAUDE_BIN" agents --json 2>/dev/null \
  | python3 -c 'import json,sys; print("\n".join(a.get("name","") for a in json.load(sys.stdin)))' || true)"

FAILED=0
while IFS=$'\t' read -r repo path session; do
  if [[ $# -gt 0 ]] && [[ ! " $* " == *" $repo "* ]]; then continue; fi
  kickoff_file="$HARNESS/designs/kickoffs/$session.md"
  if grep -qx -- "$session" <<<"$RUNNING"; then
    echo "$session: already running, skipped"; continue
  fi
  if [[ ! -f "$kickoff_file" ]]; then
    echo "$session: no kickoff at $kickoff_file, skipped" >&2; FAILED=1; continue
  fi
  settings="$path/.claude/settings.local.json"
  if ! { grep -qF '"Bash(git push:*)"' "$settings" && grep -qF '"Bash(/usr/bin/git push:*)"' "$settings"; } 2>/dev/null \
     && ! { grep -qF '"Bash(git push *--force*)"' "$settings" && grep -qF '"Bash(/usr/bin/git push *--force*)"' "$settings"; } 2>/dev/null; then
    echo "$session: NOT LAUNCHED — no push rules (ask, or opt-in deny) in $settings."
    echo "  The user runs (not a session): ! python3 $HARNESS/scripts/allow-routine.py"
    FAILED=1; continue
  fi
  if out="$(cd "$path" && "$CLAUDE_BIN" --bg --name "$session" --add-dir "$HARNESS" \
              --permission-mode "$MODE" "$(cat "$kickoff_file")" </dev/null 2>&1)" \
     && ! grep -qi 'not trusted' <<<"$out"; then
    echo "$session: $(grep -m1 backgrounded <<<"$out" || echo "$out")"
  else
    FAILED=1
    echo "$session: NOT LAUNCHED"
    echo "$out" | sed 's/^/  /'
  fi
done <<<"$ROWS"

echo "Check: $CLAUDE_BIN agents    Open one: $CLAUDE_BIN attach <name>"
exit $FAILED
