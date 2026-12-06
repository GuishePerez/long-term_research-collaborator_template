---
name: checkpoint
description: Flush the current working state into ROADMAP.md and the roadmap/ archive (coordinator) or into a handover note under designs/<session>/ (specialist) and, when the context window is running low or the session is handing over, end with a pasteable kickoff message for the next session. Use when asked to "checkpoint", "update the roadmap", "save state", "hand over", before running /compact or /clear, at the end of a work block, or when context is nearly exhausted.
---

# Checkpoint

Move everything valuable out of the conversation and onto disk, so that nothing is lost when
this context window ends.

**Which session are you?** (`CLAUDE.md` § Sessions.) The **coordinator** runs every step below.
A **specialist** never edits `ROADMAP.md` or `roadmap/`: it runs only
[§ Specialist checkpoint](#specialist-checkpoint), then sends the coordinator a report so the
coordinator can record what matters. A single-session project is its own coordinator.

## Where things go

| | File | How to write it |
| --- | --- | --- |
| Current task, running sessions, handoff | `ROADMAP.md` § `Now` | Rewritten in place |
| Committed work, **at most 5 items** | `ROADMAP.md` § `Next` | Rewritten in place, renumbered 1..5 |
| Waiting on a person | `ROADMAP.md` § `Blocked on` | Rewritten in place; exempt from the cap |
| A side finding not being chased | `roadmap/backlog.md` § `Deferred` | Appended, dated; **never** deleted |
| Decisions, findings, dead ends | `roadmap/<section>/<today>.md` | Appended to today's file; create it if today has none |
| The archive index | `ROADMAP.md` § `Archive index` | **Generated** — never hand-edited |
| A specialist's state | `designs/<session>/handover_<date>.md` | Written by that specialist only |

`<section>` is `decisions`, `findings` or `dead-ends`. Every entry is a `### YYYY-MM-DD — <title>`
block; a second entry the same day gets `### YYYY-MM-DD (later) — <title>`. The title is what
lands in the index, so make it say what was found, not what was worked on.

## Steps (coordinator)

1. **Read `ROADMAP.md`.** It is short by design. Do not read the archive to "see what's there" —
   read the index, and open a dated file only if you are about to contradict or extend it.

2. **Collect the specialists' state.** Read the latest report each specialist sent, and its newest
   `designs/<session>/handover_*.md` if one was written since the last checkpoint. Record what they
   found in the archive (steps 7–9) — a specialist's finding that only lives in a message is lost.
   If the project has an external reporter channel (`CLAUDE.md`), check it here too.

3. **Rewrite `Now`** — current task, which sessions are running and on what, current blocker, in a
   few lines. Replace the old text.

4. **Rewrite `Next`, and hold it to 5 items.** `Next` is what this project is *committed to* —
   finish what is started before starting something new. Number the items `**1.**` to `**5.**`;
   never use letter suffixes (`1b`, `1c`), which are how an append disguises itself as an edit.

   Close out every item that is no longer committed work, and **every item leaves by a named
   route** — never by deletion:

   | the item is | where it goes |
   | --- | --- |
   | done | `roadmap/backlog.md` § `Done`, one line; what it found goes to `roadmap/findings/<today>.md` |
   | waiting on a person or another team | `Blocked on`, with who owes what |
   | worth keeping but not being chased | `roadmap/backlog.md` § `Deferred`, dated |
   | decided against | `roadmap/backlog.md` § `Decided against`, with the reason and who decided |

   **Deleting an item is a defect, not a tidy-up.** An item dropped in a cleanup exists in no file
   afterwards, and the next session cannot know it was ever considered. That is what `backlog.md`
   is for.

   **If the cap is full and something new has appeared, it does not go in `Next`.** Put it in the
   backlog and move on. The one exception is when the new thing makes a current item pointless —
   then retire that item by its route above, and say so in `Now`.

5. **Rewrite `Blocked on`** — anything waiting on the user or another person or team. One line on
   who owes what. A session neither starts nor closes these; it chases the answer or leaves them.
   They do not count against the cap, so they cannot be used to dodge it: an item only belongs here
   if a person other than a session here has to act.

6. **Batch the discard questions for the user — do not raise them mid-task.** If the backlog holds
   something that looks dead, or `Next` is full and the priority order looks wrong, ask here, at the
   checkpoint, as one short list. Never interrupt work in progress to adjudicate a side finding.

7. **Append to `roadmap/decisions/<today>.md`** — every choice made since the last checkpoint that a
   future session should not re-litigate, each with its reason and who made it (`user`,
   `coordinator`). Skip choices already recorded.

8. **Append to `roadmap/findings/<today>.md`** — insights, verified facts, surprising data
   behaviour, bugs found, and their source (which query, table, document, commit). Mark anything
   unverified as unverified. This is the highest-value part: be specific, include the names, the
   numbers, the file paths, the commit hashes.

9. **Append to `roadmap/dead-ends/<today>.md`** — anything tried that did not work, with enough
   detail that it is not retried: what was attempted, why it failed, and whether it is worth
   revisiting.

10. **Supersede what this session invalidated.** The archive is append-only in the sense that
    entries are never silently deleted — but a finding that a later run overturned must not sit
    there looking live. If this session contradicted an earlier entry, edit that entry in place
    to add a final line:

    ```markdown
    > **Superseded YYYY-MM-DD** by `roadmap/findings/YYYY-MM-DD.md` — <what replaced it, in one line>.
    ```

    This is the step that keeps the archive trustworthy, and it is the one that gets skipped.
    A stale finding no one marked is indistinguishable from a current one.

11. **Regenerate the index.** The index is derived from the archive, so it must be rebuilt after
    any append:

    ```bash
    uv run python scripts/maintain/build_roadmap_index.py apply
    ```

12. **Check the other documents.** If the project's shape changed, update `README.md` (and the
    supervised-repos table in `CLAUDE.md`). If an experiment produced reportable results, they
    belong in a results document via the `results-doc` skill — not in the archive. If the
    operations inventory is in use (`designs/ops-inventory.md`), append any new kind of task, catch
    or failure seen since the last checkpoint.

13. **Commit the harness** if it is a git repository (local, no remote unless the user set one):
    stage by explicit path, then `git commit -m "checkpoint YYYY-MM-DD: <topic>"`.

## Keep `ROADMAP.md` small

It is read at the start of every session, in full — every line in it is a line every future
session pays for. `Now`, `Next` and `Blocked on` together stay well under **~150 lines**; if `Now`
has grown into a narrative, the narrative belongs in `roadmap/findings/` and `Now` should say what
is in flight and what is blocking it, nothing more.

**Check the budget, do not estimate it:**

```bash
uv run python scripts/maintain/build_roadmap_index.py counts
```

The section that breaks the budget is usually `Next`, not `Now`: nominally rewritten, actually
appended to. The cap in step 4 is the fix; `counts` is how you know it held.

If a single `roadmap/<section>/<date>.md` file passes ~400 lines, that is a signal the day's
entries want splitting by topic, not that the file should be read in full.

## Specialist checkpoint

A specialist owns `designs/<session>/` and its branches in its repository — nothing else in the
harness. At the end of a work block, or when its context runs low:

1. **Write `designs/<session>/handover_<date>.md`** (template:
   `designs/_templates/handover.md`). It says what merged or was pushed, what is open (branch,
   worktree, commit, pushed or not), what waits on whom, the recipes and traps that cost time, and
   the exact next action. If it supersedes an earlier handover, say so in its first line and keep
   the older one.
2. **Commit nothing in the harness.** The coordinator commits the harness.
3. **Report to the coordinator** with `SendMessage` (protocol in `CLAUDE.md`): the handover's path,
   the commits and branches it names, and the counts that changed.
4. If the session is handing over to a fresh one, print the kickoff message below.

## When compaction is imminent

After the steps above, add at the end of `Now` (coordinator) or of the handover note (specialist)
a short **handoff** block for the next context window:

```markdown
**Handoff (YYYY-MM-DD):** <what was in flight, mid-edit files, running sessions and jobs, the exact
next action, and anything about the current state that is not obvious from the files on disk.>
```

A handoff that says "nothing is running" must be *checked*, not remembered: list background
sessions (`claude agents`), long jobs (`tmux ls`, `pgrep`) and worktrees (`git worktree list` in
each repository) before writing it.

Then tell the user the state is saved and it is safe to run `/compact` or `/clear`. If they run
`/compact`, suggest passing focus instructions for what to keep.

## When the session is handing over — the kickoff message

The usual end of a work block is checkpoint → `/clear` (or a new session) → the next `Next` item.
`ROADMAP.md` says **what** comes next; it deliberately does not carry **how**. The kickoff is where
the how goes. So when the checkpoint closes a session (the user says handover, clear, next session,
or the block is done), finish by printing a **kickoff message** in chat, in one fenced block the
user pastes as the next session's first prompt. Not a file: it is consumed once. (A specialist's
kickoff may also be saved as `designs/<session>/kickoff_<date>.md` when the coordinator will launch
the new session itself.)

It contains, in this order, and nothing the files already say at length:

1. **Start line** — who the new session is (coordinator, or the specialist for which repository),
   the harness path, `Read CLAUDE.md and ROADMAP.md first (Next item N is this task)`, the session
   to report to, and the two or three files of context to open (today's findings, the latest
   handover, the worktree path), by path.
2. **Task** — one sentence, the objects in scope.
3. **Recipe** — numbered steps with the exact commands, flags and paths that worked, and the order
   to run them in. This is the bulk: what a fresh session would otherwise rediscover from the
   archive.
4. **Traps** — what cost time and is not obvious from the code: an expiring token, a linter that
   rewrites files, a failure that is not a bug, a step that looks done but is not. One line each,
   with the dead-end file if there is one.
5. **Rules** — the standing rules that bind this task (the user's calls), one line each. Always
   include: pushes and posts only on the user's go typed in that session.
6. **What needs the user** — runs to ask before, UI steps the user does, decisions that are theirs.

Keep it under ~40 lines. Check every path and command in it exists before printing — a kickoff is
read as instructions, and a stale path sends the next session down the wrong road. If the next
`Next` item needs a different recipe, say so in one line after the block rather than guessing it.

Point the next session at `ROADMAP.md`: after a compaction or a `/clear`, that file plus
`CLAUDE.md`, `roadmap/backlog.md`, the `roadmap/` archive, `designs/` and the git state of each
supervised repository are the entire recoverable state — anything not written down is gone.
