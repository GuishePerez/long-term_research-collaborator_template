"""Install the specialists' permission rules in the harness and every supervised repository.

WHAT

Writes into `<folder>/.claude/settings.local.json` (merged, never overwritten) for the harness and
each repository listed in `CLAUDE.md` § Supervised repositories:

- `ask` on every push and every git command that deletes or discards work (push, branch -d/-D,
  worktree remove, reset, clean, checkout --, restore, stash drop/clear). These hold in any
  permission mode, including auto, whose defaults otherwise allow pushes to the current repo.
- `allow`, unless `--ask-only`: routine git (fetch, switch, checkout, branch, worktree add/list,
  status, log, diff, show, rev-parse, add, commit) plus any `--extra` rule, e.g. the repository's
  test and lint commands. `ask` beats `allow`, so `git branch -D` still prompts.

Every git rule is written twice, for `git` and `/usr/bin/git`, with and without `-C <dir>`:
sessions sometimes call git by its full path, which a `Bash(git …)` rule does not match.

WHO RUNS IT

**The user, not a session.** A session cannot widen its own permissions (and should not try):
run it from a Claude prompt with `! python3 scripts/allow-routine.py`, or from a terminal.
Run it before the first `claude --bg` launch: a background session blocks on its first
unapproved command until someone attaches, and a prompt raised before a rule existed still
needs one manual approval. Idempotent; re-run after adding a repository.

A repository's `.claude/settings.local.json` must be git-ignored (globally or by the repository),
so the rules never reach a shared repository. If it is not, that repository is skipped.

HOW

    python3 scripts/allow-routine.py                     # harness + every repository
    python3 scripts/allow-routine.py --ask-only          # only the ask rules (acceptEdits setups)
    python3 scripts/allow-routine.py --extra "Bash(make test:*)" --extra "Bash(make lint:*)"
    python3 scripts/allow-routine.py --dry-run           # print what would change
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1]
GITS = ("git", "/usr/bin/git")

ASK_SUBCOMMANDS = (
    "push",
    "branch -d",
    "branch -D",
    "branch --delete",
    "worktree remove",
    "worktree prune",
    "reset",
    "clean",
    "checkout --",
    "checkout .",
    "restore",
    "stash drop",
    "stash clear",
)
ALLOW_SUBCOMMANDS = (
    "fetch",
    "switch",
    "checkout",
    "branch",
    "worktree add",
    "worktree list",
    "status",
    "log",
    "diff",
    "show",
    "rev-parse",
    "add",
    "commit",
)


def git_rules(subcommands: tuple[str, ...]) -> list[str]:
    rules = []
    for git in GITS:
        for sub in subcommands:
            rules += [f"Bash({git} {sub}:*)", f"Bash({git} -C * {sub}:*)"]
    return rules


def repositories() -> list[Path]:
    text = (HARNESS / "CLAUDE.md").read_text()
    m = re.search(r"<!-- repos:begin -->\n(.*?)<!-- repos:end -->", text, re.S)
    if not m:
        sys.exit("CLAUDE.md: no repos markers")
    paths = []
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[1].startswith("`/"):
            paths.append(Path(cells[1].strip("`")))
    return paths


def ignored(folder: Path) -> bool:
    """Is `.claude/settings.local.json` git-ignored in this folder's repository?"""
    inside = subprocess.run(
        ["git", "-C", str(folder), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
    )
    if inside.returncode != 0:
        return True  # not a git repository: nothing can commit it
    check = subprocess.run(
        ["git", "-C", str(folder), "check-ignore", "-q", ".claude/settings.local.json"]
    )
    return check.returncode == 0


def merge(folder: Path, ask: list[str], allow: list[str], dry_run: bool) -> str:
    path = folder / ".claude" / "settings.local.json"
    settings = json.loads(path.read_text()) if path.exists() else {}
    perms = settings.setdefault("permissions", {})
    added = 0
    for key, rules in (("ask", ask), ("allow", allow)):
        current = perms.setdefault(key, [])
        for rule in rules:
            if rule not in current:
                current.append(rule)
                added += 1
        if not current:
            del perms[key]
    if added and not dry_run:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(settings, indent=2) + "\n")
    return f"{'would add' if dry_run else 'added'} {added} rules" if added else "already up to date"


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--ask-only", action="store_true", help="install only the ask rules")
    parser.add_argument("--extra", action="append", default=[], help="an extra allow rule")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    ask = git_rules(ASK_SUBCOMMANDS)
    allow = [] if args.ask_only else git_rules(ALLOW_SUBCOMMANDS) + args.extra

    failed = False
    for folder in [HARNESS, *repositories()]:
        if not folder.is_dir():
            print(f"{folder}: missing, skipped")
            failed = True
        elif folder != HARNESS and not ignored(folder):
            print(
                f"{folder}: .claude/settings.local.json is NOT git-ignored, skipped. Add it to your "
                "global gitignore (git config --global core.excludesFile) and re-run."
            )
            failed = True
        else:
            print(f"{folder}: {merge(folder, ask, allow, args.dry_run)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
