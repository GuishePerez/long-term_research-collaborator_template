---
name: checkpoint
description: Flush the current working state into ROADMAP.md and the roadmap/ archive and, when the context window is running low, prepare a handoff for the next context window. Use when asked to "checkpoint", "update the roadmap", "save state", before running /compact or /clear, at the end of a work block, or when context is nearly exhausted.
---

# Checkpoint

Move everything valuable out of the conversation and onto disk, so that nothing is lost when
this context window ends.

## Where things go

| | File | How to write it |
| --- | --- | --- |
| Current task, blocker, handoff | `ROADMAP.md` § `Now` | Rewritten in place |
| What comes next | `ROADMAP.md` § `Next` | Rewritten in place |
| Decisions, findings, dead ends | `roadmap/<section>/<today>.md` | Appended to today's file; create it if today has none |
| The archive index | `ROADMAP.md` § `Archive index` | **Generated** — never hand-edited |

`<section>` is `decisions`, `findings` or `dead-ends`. Every entry is a `### YYYY-MM-DD — <title>`
block; a second entry the same day gets `### YYYY-MM-DD (later) — <title>`. The title is what
lands in the index, so make it say what was found, not what was worked on.

## Steps

1. **Read `ROADMAP.md`.** It is short by design. Do not read the archive to "see what's there" —
   read the index, and open a dated file only if you are about to contradict or extend it.

2. **Rewrite `Now`** — current task, current blocker, in a few lines. Replace the old text.

3. **Rewrite `Next`** — the ordered short list of what comes next. Drop what is done, add what
   has appeared. Keep it to what is actually actionable.

4. **Append to `roadmap/decisions/<today>.md`** — every choice made in this session that a
   future session should not re-litigate, each with its reason. Skip choices already recorded.

5. **Append to `roadmap/findings/<today>.md`** — insights, verified facts, surprising data
   behaviour, bugs found, and their source (which query, table, document). Mark anything
   unverified as unverified. This is the highest-value part: be specific, include the table and
   column names, the numbers, the file paths.

6. **Append to `roadmap/dead-ends/<today>.md`** — anything tried that did not work, with enough
   detail that it is not retried: what was attempted, why it failed, and whether it is worth
   revisiting.

7. **Supersede what this session invalidated.** The archive is append-only in the sense that
   entries are never silently deleted — but a finding that a later run overturned must not sit
   there looking live. If this session contradicted an earlier entry, edit that entry in place
   to add a final line:

   ```markdown
   > **Superseded YYYY-MM-DD** by `roadmap/findings/YYYY-MM-DD.md` — <what replaced it, in one line>.
   ```

   This is the step that keeps the archive trustworthy, and it is the one that gets skipped.
   A stale finding no one marked is indistinguishable from a current one.

8. **Regenerate the index.** The index is derived from the archive, so it must be rebuilt after
   any append:

   ```bash
   uv run python scripts/maintain/build_roadmap_index.py apply
   ```

9. **Check the other documents.** If the project's shape changed, update `README.md`. If an
   experiment produced reportable results, they belong in a results document via the
   `results-doc` skill — not in the archive.

## Keep `ROADMAP.md` small

It is read at the start of every session. `Now` and `Next` together should stay well under ~150
lines; if `Now` has grown into a narrative, the narrative belongs in `roadmap/findings/` and
`Now` should say what is in flight and what is blocking it, nothing more.

If a single `roadmap/<section>/<date>.md` file passes ~400 lines, that is a signal the day's
entries want splitting by topic, not that the file should be read in full.

## When compaction is imminent

After the steps above, add at the end of `Now` a short **handoff** block for the next context
window:

```markdown
**Handoff (YYYY-MM-DD):** <what was in flight, mid-edit files, the exact next action, and
anything about the current state that is not obvious from the files on disk.>
```

Then tell the user the state is saved and it is safe to run `/compact` or `/clear`. If they run
`/compact`, suggest passing focus instructions for what to keep.

Point the next session at `ROADMAP.md`: after a compaction or a `/clear`, that file plus
`CLAUDE.md`, `README.md` and the `roadmap/` archive are the entire recoverable state — anything
not written down is gone. Write accordingly.
