"""Install the specialists' permission rules in the harness and every supervised repository.

WHAT

Writes into `<folder>/.claude/settings.local.json` (merged, never overwritten) for the harness and
each repository listed in `CLAUDE.md` § Supervised repositories:

- `ask` on every push and every git command that deletes or discards work (push, branch -d/-D,
  worktree remove, reset, clean, checkout --, restore, stash drop/clear). These hold in any
  permission mode, including auto, whose defaults otherwise allow pushes to the current repo.
- Opt-in, `--allow-feature-pushes`: pushes of `feat/*`, `fix/*` and `docs/*` branches (or the
  `--push-prefix` values) run without the Yes/No prompt; pushes to protected branches (`--protected`,
  default master and main) and force pushes are denied outright. The push `ask` rule is removed in
  that folder, because `ask` beats `allow` (precedence deny > ask > allow). The user's typed go
  before a push then rests on the instructions alone. Default: off, every push prompts.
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
    python3 scripts/allow-routine.py --allow-feature-pushes          # opt-in, see above
    python3 scripts/allow-routine.py --allow-feature-pushes --only ~/code/repo-a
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


def feature_push_rules(prefixes: list[str], protected: list[str]) -> tuple[list[str], list[str]]:
    """Allow pushes of feature branches; deny protected branches and force pushes.

    Deny patterns are anchored at the start of the command: a loose `git push * master *` would
    also match a push whose option text (e.g. a description) merely contains the word.
    """
    allow, deny = [], []
    for git in GITS:
        for prefix in prefixes:
            for head in ("push origin", "push -u origin", "push --set-upstream origin"):
                allow.append(f"Bash({git} {head} {prefix}/*)")
        for branch in protected:
            for head in ("push origin", "push -u origin", "push --set-upstream origin"):
                for target in (branch, f"HEAD:{branch}"):
                    # Exact name, alone or followed by options; `main*` would also hit `maintenance`.
                    deny += [f"Bash({git} {head} {target})", f"Bash({git} {head} {target} *)"]
        deny += [
            f"Bash({git} push *--force*)",
            f"Bash({git} push -f*)",
            f"Bash({git} push * -f *)",
            f"Bash({git} push * -f)",
            f"Bash({git} push origin +*)",
        ]
    return allow, deny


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


def merge(
    folder: Path,
    ask: list[str],
    allow: list[str],
    deny: list[str],
    drop_ask: list[str],
    dry_run: bool,
) -> str:
    path = folder / ".claude" / "settings.local.json"
    settings = json.loads(path.read_text()) if path.exists() else {}
    perms = settings.setdefault("permissions", {})
    added = removed = 0
    for key, rules in (("ask", ask), ("allow", allow), ("deny", deny)):
        current = perms.setdefault(key, [])
        for rule in rules:
            if rule not in current:
                current.append(rule)
                added += 1
    if drop_ask:
        before = len(perms["ask"])
        perms["ask"] = [r for r in perms["ask"] if r not in drop_ask]
        removed = before - len(perms["ask"])
    for key in ("ask", "allow", "deny"):
        if not perms[key]:
            del perms[key]
    if (added or removed) and not dry_run:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(settings, indent=2) + "\n")
    if not (added or removed):
        return "already up to date"
    verb = "would add" if dry_run else "added"
    return f"{verb} {added} rules" + (f", {'would remove' if dry_run else 'removed'} {removed}" if removed else "")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--ask-only", action="store_true", help="install only the ask rules")
    parser.add_argument("--extra", action="append", default=[], help="an extra allow rule")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--allow-feature-pushes",
        action="store_true",
        help="opt-in: feature-branch pushes without a prompt; protected branches and force denied",
    )
    parser.add_argument(
        "--push-prefix", action="append", help="branch prefixes for --allow-feature-pushes"
    )
    parser.add_argument(
        "--protected", action="append", help="protected branches (default: master, main)"
    )
    parser.add_argument(
        "--only", action="append", type=Path, help="limit to these folders (harness or repositories)"
    )
    args = parser.parse_args()

    ask = git_rules(ASK_SUBCOMMANDS)
    allow = [] if args.ask_only else git_rules(ALLOW_SUBCOMMANDS) + args.extra
    deny: list[str] = []
    drop_ask: list[str] = []
    if args.allow_feature_pushes:
        push_allow, deny = feature_push_rules(
            args.push_prefix or ["feat", "fix", "docs"], args.protected or ["master", "main"]
        )
        allow += push_allow
        drop_ask = git_rules(("push",))
        ask = [r for r in ask if r not in drop_ask]

    failed = False
    folders = [HARNESS, *repositories()]
    if args.only:
        wanted = {f.expanduser().resolve() for f in args.only}
        folders = [f for f in folders if f.resolve() in wanted]
        if not folders:
            sys.exit("--only matched no folder in CLAUDE.md § Supervised repositories")
    for folder in folders:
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
            print(f"{folder}: {merge(folder, ask, allow, deny, drop_ask, args.dry_run)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
