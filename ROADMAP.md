# ROADMAP — <project name>

Working state for <link to your tracking ticket, if any>. Owned by the coordinator session: only it
edits this file and `roadmap/` (see `CLAUDE.md` § Sessions).

`Now`, `Next` and `Blocked on` are rewritten in place by the `checkpoint` skill. `Next` holds **at
most 5** committed items; side findings not being chased go to `roadmap/backlog.md`, which is read
only when picking up new work. **Decisions, findings and dead ends are not kept in this file** —
they are append-only, dated, and live in `roadmap/<section>/<date>.md`. The index below is the
whole map: read the index, then open only the file you need. Never read the archive whole; for
anything broader than one entry, delegate the search to the `archive-search` subagent (see
`CLAUDE.md`). Experiment results go in `results/NN-<topic>.md`, not here.

## Now

<What is currently in flight, which sessions are running and on what, and what is blocking it. A
few lines, replaced in place each checkpoint — not a running log.>

## Next

<At most 5 items, numbered 1..5, in order. Each leaves by a named route: done, Blocked on, backlog
Deferred, or backlog Decided against. Never by deletion.>

## Blocked on

<Who owes what: one line per person or team outside the sessions. Exempt from the cap.>

## Archive index

### Decisions — `roadmap/decisions/`

### Findings — `roadmap/findings/`

### Dead ends — `roadmap/dead-ends/`

---

_0 archived entries. This index is generated — do not hand-edit it. Append to_
_`roadmap/<section>/<date>.md`, then re-run `scripts/maintain/build_roadmap_index.py apply`._
