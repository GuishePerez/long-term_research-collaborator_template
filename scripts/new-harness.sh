#!/usr/bin/env bash
# new-harness.sh — create a coordinator harness from this template for one or more repositories.
#
# WHAT
#   Copies the template's tracked files to "$HARNESS_ROOT/<name>", empties the roadmap, writes one
#   row per repository into CLAUDE.md § Supervised repositories, runs `git init` with a first commit,
#   and prints the kickoff messages for the coordinator and one specialist per repository.
#
#   The script never summarises a repository's instructions: it records which file holds them
#   (CLAUDE.md, AGENTS.md, or CLAUDE.md pointing at AGENTS.md) and leaves the summary cell marked
#   "pending". A session reads that file and writes the summary. It never writes into a repository.
#
# HOW
#   scripts/new-harness.sh [--dest-root DIR] [--launch] <name> <repo-path> [<repo-path>...]
#
#   Destination root: --dest-root, else $HARNESS_ROOT, else ~/research-harnesses.
#   The destination may exist only if it is empty.
#
#   The kickoff messages are also saved in the harness as designs/kickoffs/<session>.md.
#
#   --launch then runs the harness's scripts/launch-specialists.sh, which starts one background
#   specialist per repository (claude --bg --name <repo>-spec --add-dir <harness>
#   --permission-mode acceptEdits, or auto with SPECIALIST_MODE=auto). It only succeeds if the
#   destination folder and every repository were trusted interactively beforehand (start `claude`
#   there once) and the user has run scripts/allow-routine.py; otherwise it says so, and the user
#   does those steps and runs scripts/launch-specialists.sh later.

set -euo pipefail

usage() {
  sed -n '2,/^$/p' "$0" | sed 's/^# \{0,1\}//'
  exit "${1:-0}"
}

TEMPLATE="$(cd "$(dirname "$0")/.." && pwd)"
DEST_ROOT="${HARNESS_ROOT:-$HOME/research-harnesses}"
LAUNCH=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dest-root) DEST_ROOT="$2"; shift 2 ;;
    --launch) LAUNCH=1; shift ;;
    -h|--help) usage 0 ;;
    --) shift; break ;;
    -*) echo "unknown option: $1" >&2; usage 2 ;;
    *) break ;;
  esac
done

[[ $# -ge 2 ]] || usage 2
NAME="$1"; shift
[[ "$NAME" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]] || { echo "invalid name: $NAME" >&2; exit 2; }

# --- repositories -------------------------------------------------------------------------------
REPO_PATHS=(); REPO_NAMES=(); REPO_FILES=()
for raw in "$@"; do
  [[ -d "$raw" ]] || { echo "not a directory: $raw" >&2; exit 2; }
  path="$(cd "$raw" && pwd -P)"
  repo="$(basename "$path")"
  for seen in "${REPO_NAMES[@]+"${REPO_NAMES[@]}"}"; do
    [[ "$seen" != "$repo" ]] || { echo "two repositories named $repo" >&2; exit 2; }
  done
  # Which file holds the repository's instructions.
  if [[ -L "$path/CLAUDE.md" ]]; then
    file="CLAUDE.md → $(basename "$(readlink "$path/CLAUDE.md")") (symlink)"
  elif [[ -f "$path/CLAUDE.md" ]] && grep -qE '^@\.?/?AGENTS\.md[[:space:]]*$' "$path/CLAUDE.md"; then
    file="CLAUDE.md → AGENTS.md (import)"
  elif [[ -f "$path/CLAUDE.md" && -f "$path/AGENTS.md" ]] \
       && [[ $(wc -l <"$path/CLAUDE.md") -le 15 ]] && grep -q 'AGENTS\.md' "$path/CLAUDE.md"; then
    file="CLAUDE.md → AGENTS.md (pointer)"
  elif [[ -f "$path/CLAUDE.md" ]]; then
    file="CLAUDE.md"
  elif [[ -f "$path/AGENTS.md" ]]; then
    file="AGENTS.md"
  else
    file="none found"
  fi
  REPO_PATHS+=("$path"); REPO_NAMES+=("$repo"); REPO_FILES+=("$file")
done

# --- destination --------------------------------------------------------------------------------
DEST="$DEST_ROOT/$NAME"
if [[ -e "$DEST" ]]; then
  if [[ -n "$(find "$DEST" -mindepth 1 -maxdepth 1 ! -name .DS_Store -print -quit)" ]]; then
    echo "refusing: $DEST exists and is not empty" >&2; exit 1
  fi
else
  mkdir -p "$DEST"
fi
DEST="$(cd "$DEST" && pwd -P)"

if [[ -n "$(git -C "$TEMPLATE" status --porcelain)" ]]; then
  echo "note: the template has uncommitted changes; copying the working tree as it is" >&2
fi
TEMPLATE_REV="$(git -C "$TEMPLATE" rev-parse --short HEAD)"

# Tracked files only (no .git, no local settings, no data), minus this script.
git -C "$TEMPLATE" ls-files -z \
  | grep -zv '^scripts/new-harness\.sh$' \
  | rsync -a --from0 --files-from=- "$TEMPLATE/" "$DEST/"

# --- empty the roadmap --------------------------------------------------------------------------
find "$DEST/roadmap/decisions" "$DEST/roadmap/findings" "$DEST/roadmap/dead-ends" "$DEST/results" \
  -type f -name '*.md' -delete

# --- fill in names and the repository table -----------------------------------------------------
python3 - "$DEST" "$NAME" "${#REPO_NAMES[@]}" \
  "${REPO_NAMES[@]}" "${REPO_PATHS[@]}" "${REPO_FILES[@]}" <<'PY'
import re, sys
from pathlib import Path

dest, name, n = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
rest = sys.argv[4:]
names, paths, files = rest[:n], rest[n:2 * n], rest[2 * n:3 * n]

for doc in ("CLAUDE.md", "ROADMAP.md"):
    p = dest / doc
    p.write_text(p.read_text().replace("<project name>", name))

def fill(text: str, tag: str, lines: list[str]) -> str:
    pattern = re.compile(rf"(<!-- {tag}:begin -->\n).*?(<!-- {tag}:end -->)", re.S)
    if not pattern.search(text):
        sys.exit(f"CLAUDE.md: no {tag} markers")
    return pattern.sub(lambda m: m.group(1) + "".join(l + "\n" for l in lines) + m.group(2), text)

claude = dest / "CLAUDE.md"
text = claude.read_text()
rows = [
    f"| {r} | `{p}` | **{f}**: _summary pending — written by a session after reading that file_ | `{r}-spec` |"
    for r, p, f in zip(names, paths, files)
]
text = fill(text, "repos", rows)
text = fill(text, "worktrees", [f"- `{r}`: not recorded yet" for r in names])
claude.write_text(text)
PY

python3 "$DEST/scripts/maintain/build_roadmap_index.py" apply >/dev/null

# --- kickoff messages ---------------------------------------------------------------------------
COORD="$NAME-coord"
SPECS=""
for i in "${!REPO_NAMES[@]}"; do
  SPECS+="${SPECS:+, }${REPO_NAMES[$i]}-spec"
done

mkdir -p "$DEST/designs/kickoffs"
cat > "$DEST/designs/kickoffs/$COORD.md" <<EOF
You are $COORD, the coordinator of the $NAME harness at $DEST. Read CLAUDE.md and ROADMAP.md first.
Specialists (one per repository, report to you with SendMessage): $SPECS.

Task, in order:
1. For each repository in CLAUDE.md § Supervised repositories, read its instructions file and replace
   the "summary pending" cell with one line on what that file governs. Read; do not edit the repository.
2. With the user: the project's opening paragraph and Conventions in CLAUDE.md, and a first Now / Next
   (at most 5) / Blocked on in ROADMAP.md.
3. Write each specialist's first assignment as a message, once the user has said what it is.

Rules: you own ROADMAP.md and roadmap/; never write harness notes into a repository; review every plan and
every draft before it is acted on or posted; pushes and posts only on the user's go typed in the session
that does it; stage by explicit path.
Needs the user: the project goal, the first Next items, which specialist starts first.
Launching specialists: scripts/launch-specialists.sh starts them in the background (ask the user first;
the user picks the mode and runs scripts/allow-routine.py before the first launch).
EOF

echo "Harness created: $DEST  (template $TEMPLATE_REV, ${#REPO_NAMES[@]} repositories)"
echo
echo "================ coordinator — start it with:"
echo "cd \"$DEST\" && claude --name $COORD"
echo "---------------- paste as its first prompt:"
cat "$DEST/designs/kickoffs/$COORD.md"

for i in "${!REPO_NAMES[@]}"; do
  repo="${REPO_NAMES[$i]}"; path="${REPO_PATHS[$i]}"; file="${REPO_FILES[$i]}"
  kickoff="$(cat <<EOF
You are $repo-spec, the specialist for $repo in the $NAME harness. Coordinator: $COORD (SendMessage).
You work in $path and follow its instructions ($file) for all work there.
The harness is $DEST. Read first: its CLAUDE.md § "This folder is a harness above the code" and
§ "Sessions"; its .claude/skills/checkpoint/SKILL.md § "Specialist checkpoint"; then this repository's
instructions.

You own $DEST/designs/$repo-spec/ and your own branches and worktrees in this repository. Never edit the
harness's ROADMAP.md or roadmap/, nor another session's folder; never write harness notes into this
repository.

Task: reconnaissance only, until the coordinator assigns work. Report to $COORD, first line
self-contained: current branch, HEAD commit, count of uncommitted files, worktrees, and one paragraph on
what this repository's instructions govern and require. If $COORD is not listed by ListAgents yet, write
the report to $DEST/designs/$repo-spec/recon.md instead and wait.

Rules: plans and drafts go to the coordinator before you act on or post them; pushes, merges and posts
only on the user's go typed in this session; stage by explicit path; if a permission is refused, ask the
user, do not route around it.
EOF
)"
  printf '%s\n' "$kickoff" > "$DEST/designs/kickoffs/$repo-spec.md"
  echo
  echo "================ specialist $repo-spec — start it with:"
  echo "cd \"$path\" && claude --name $repo-spec --add-dir \"$DEST\" --permission-mode acceptEdits"
  echo "  (or in the background: scripts/launch-specialists.sh $repo, from the harness)"
  echo "---------------- paste as its first prompt:"
  echo "$kickoff"
done

# --- git ----------------------------------------------------------------------------------------
git -C "$DEST" init -q
git -C "$DEST" add -A
git -C "$DEST" commit -q -m "Harness $NAME from template $TEMPLATE_REV"


if [[ $LAUNCH -eq 1 ]]; then
  echo
  echo "================ launching specialists"
  "$DEST/scripts/launch-specialists.sh" || {
    echo "Some specialists did not launch. Trust each folder named above (start \`claude\` there once)"
    echo "and run: python3 $DEST/scripts/allow-routine.py (the user, not a session),"
    echo "then from $DEST run: scripts/launch-specialists.sh"
    exit 1
  }
fi
