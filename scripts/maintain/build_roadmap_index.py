"""Regenerate the archive index in `ROADMAP.md` from the files in `roadmap/`.

WHAT

`ROADMAP.md` is meant to stay short enough to read at the start of every session: just `Now`,
`Next`, and an index of the archive — one line per entry. The archive itself (append-only
decisions, findings and dead ends, one file per date, under `roadmap/<section>/<date>.md`) is
where the detail actually lives, and it is meant to grow without bound. This script builds the
index section from the `### ` headings already present in those archive files, so `ROADMAP.md`
never has to be hand-edited to reflect what's in the archive, and the index can never drift
from what is actually on disk.

Everything above the `## Archive index` heading in `ROADMAP.md` — the file's header, `Now` and
`Next` — is left untouched. This script never reads, writes or reorders the archive files
themselves; it only regenerates the index block from their headings.

HOW

    uv run python scripts/maintain/build_roadmap_index.py check    # is the index stale? (exit 1 if so)
    uv run python scripts/maintain/build_roadmap_index.py apply    # rewrite the index in place
    uv run python scripts/maintain/build_roadmap_index.py counts   # working-state length and the Next cap

Each archive file's entries are `### YYYY-MM-DD[ (qualifier)][ — title]` headings; the title
(with the date and any qualifier stripped) is what lands in the index, in file order.

WHEN

Run `apply` any time an entry is appended to `roadmap/<section>/<date>.md` — normally as the
last step of the `checkpoint` skill, right after writing today's dated file(s). Run `check` in
CI, or before a commit, to catch an archive edit that never got its index regenerated: it exits
non-zero when `ROADMAP.md`'s current index does not match what the archive files would produce.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
ROADMAP = PACKAGE_ROOT / "ROADMAP.md"
ARCHIVE_ROOT = PACKAGE_ROOT / "roadmap"
INDEX_HEADING = "## Archive index"

# Display name -> directory under roadmap/. Order is the order they appear in the index.
SECTIONS = (
    ("Decisions", "decisions"),
    ("Findings", "findings"),
    ("Dead ends", "dead-ends"),
)

# A heading is "### YYYY-MM-DD[ (qualifier)][ — title]". Strip the date and any parenthesised
# qualifier such as "(later)"; the entries are listed in file order, which already conveys it.
_TITLE_NOISE = re.compile(r"^\s*(\([^)]*\))?\s*(—\s*)?")


def _entries(path: Path) -> list[str]:
    """The titles of the `### ` blocks in one archive file, in file order."""
    titles = []
    for line in path.read_text().split("\n"):
        if not line.startswith("### "):
            continue
        heading = line[4:]
        if not re.match(r"^\d{4}-\d{2}-\d{2}", heading):
            sys.exit(f"{path}: heading without a leading ISO date: {heading!r}")
        titles.append(_TITLE_NOISE.sub("", heading[10:]).strip() or "(no title)")
    return titles


def build_index() -> tuple[list[str], int]:
    """The index block, and the number of entries it covers."""
    lines, total = [INDEX_HEADING, ""], 0
    for name, slug in SECTIONS:
        directory = ARCHIVE_ROOT / slug
        if not directory.is_dir():
            sys.exit(f"missing archive directory: {directory}")
        lines += [f"### {name} — `roadmap/{slug}/`", ""]
        for dated in sorted(directory.glob("*.md")):
            titles = _entries(dated)
            if not titles:
                continue
            lines.append(f"**`{dated.name}`**")
            lines += [f"- {t}" for t in titles]
            lines.append("")
            total += len(titles)
    lines += [
        "---",
        "",
        f"_{total} archived entries. This index is generated — do not hand-edit it. Append to_",
        "_`roadmap/<section>/<date>.md`, then re-run `scripts/maintain/build_roadmap_index.py apply`._",
    ]
    return lines, total


def render() -> tuple[str, int]:
    """The full `ROADMAP.md` with a freshly generated index, plus the entry count."""
    current = ROADMAP.read_text().split("\n")
    if INDEX_HEADING not in current:
        sys.exit(
            f"{ROADMAP}: no '{INDEX_HEADING}' heading — refusing to guess where it goes"
        )
    preserved = current[: current.index(INDEX_HEADING)]
    while preserved and not preserved[-1].strip():
        preserved.pop()
    index, total = build_index()
    return "\n".join(preserved + [""] + index).rstrip("\n") + "\n", total


def _counts(total: int) -> str:
    """The budget figures the `checkpoint` skill checks: working-state length and the Next cap."""
    lines = ROADMAP.read_text().split("\n")

    def section(name: str) -> list[str]:
        start = next((i for i, l in enumerate(lines) if l.strip() == f"## {name}"), None)
        if start is None:
            return []
        end = next(
            (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
            len(lines),
        )
        return lines[start + 1 : end]

    working = len(lines[: lines.index(INDEX_HEADING)]) if INDEX_HEADING in lines else len(lines)
    next_items = sum(1 for l in section("Next") if re.match(r"^\*\*[0-9]+\. ", l))
    return (
        f"archived entries: {total}\n"
        f"working state (lines above the index): {working}  (keep under ~150)\n"
        f"Next items: {next_items}  (cap 5)"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "apply", "counts"))
    mode = parser.parse_args().mode

    rendered, total = render()
    if mode == "counts":
        print(_counts(total))
        return
    if rendered == ROADMAP.read_text():
        print(f"index is up to date ({total} entries)")
        return
    if mode == "check":
        print(
            f"index is STALE — run: uv run python {Path(__file__).relative_to(PACKAGE_ROOT)} apply"
        )
        sys.exit(1)
    ROADMAP.write_text(rendered)
    print(
        f"index rewritten ({total} entries, ROADMAP.md now {len(rendered.splitlines())} lines)"
    )


if __name__ == "__main__":
    main()
