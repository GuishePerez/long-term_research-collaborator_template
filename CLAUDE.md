# CLAUDE.md — <project name>

<One or two sentences: what this project is investigating, and a link to its tracking ticket
if you have one.> See `README.md` for how the project is structured and how to run things.

## Start of work here

Read `ROADMAP.md` first — it is short: `Now`, `Next`, and an index of the archive. It carries
the current state and points at the decisions, findings and dead ends from previous sessions.
Do not re-derive what they already record.

**Never read the archive whole.** `roadmap/` will grow to many dated entries; reading it all
burns a large amount of context and buries the entry you needed. Read the index, then open
the one dated file it points at. For anything broader than one entry — "have we tried this?",
"what did we conclude about X?" — delegate to the `archive-search` subagent, which reads it in
its own context and returns the answer with `file:line` pointers.

## Which document gets what

| Document | Holds | Write rule |
| --- | --- | --- |
| `README.md` | What this project is, how it works, how to run things, how the folder is structured | Update when the project changes shape, not when an experiment produces a result |
| `ROADMAP.md` | Working state: `Now`, `Next`, and the archive index | `Now`/`Next` are rewritten in place. The index is regenerated, never hand-edited |
| `roadmap/<section>/<date>.md` | The archive: `decisions/`, `findings/`, `dead-ends/`, one file per date | **Append-only** to today's file. Create it if today has none |
| `results/NN-<topic>.md` | One self-contained research narrative per experiment | Written with the `results-doc` skill. Never a diary |

Never put experiment results in `ROADMAP.md` or in `roadmap/`, and never put narrative history
in a results document. Archived findings are raw and dated; results documents are the
cleaned-up story.

## Rules for results documents

Invoke the `results-doc` skill — it carries the full template. The non-negotiables:

- Plain language. One term per concept, used consistently across the whole document
  (do not alternate synonyms: pick one name for each thing and stay with it).
- Self-contained: a reader who knows nothing about this project must be able to follow it.
- No back-and-forth development narrative. State what was done and what came out, not
  the order in which we discovered it.
- Every number traces to the script, notebook or query that produced it — recorded in the
  appendix code mapping.

## Grounding: never answer from intuition alone

Route by what the claim depends on:

| Subject | Source | Skill |
| --- | --- | --- |
| **Anything about your own systems and data** — internal platform behaviour, database table/column semantics, field definitions, who owns what | **Your internal docs and ticket system** (e.g. Confluence/Jira, plus source control and monitoring dashboards). The public internet does not know about your internal systems | `grounded-debug` |
| **Research claims and method choices** — error attribution, selection bias, calibration, agreement metrics, LLM-as-judge, retrieval quality | **Web search**: papers, AI lab research publications, reputable engineering write-ups | `ground-claims` |
| **Dependency behaviour** — an exception from inside a library, a break after an upgrade, a deprecation | The installed source for the version in use, then official docs for **that version**, changelogs, upstream issues | `grounded-debug` |
| **Our own code and data** | A reproduction, the data, `git log` | — no search |

Only cite what was actually read. Never cite a paper, a table or a column from memory: if it
could not be verified, say so instead of asserting it.

## Delegating to subagents

Subagents are for two things only: **absorbing context** (work that reads a lot and concludes
a little) and **fresh-context judgement** (a reviewer that never saw the reasoning it is
checking). Anything else is fan-out for its own sake.

| Delegate | To | Returns |
| --- | --- | --- |
| "Have we already tried / concluded X?" | `archive-search` | The answer, with `roadmap/…:line` pointers, or an explicit "not found" |
| Schema and internal-docs reconnaissance | `archive-search` or an ad-hoc subagent | Verified names **and the query that verified each** |
| Checking a headline number before it enters a results doc | `claim-refuter` | Ranked validity threats, or "no threat found" |
| Literature sweeps for `ground-claims` | an ad-hoc subagent | **Candidates only**: URL + the verbatim passage. Never a verdict |
| Reading a draft results document as a first-time reader would | `results-reader` | Ranked defects with line numbers, or "no defect found" |

**Never delegate inference.** No subagent decides a number, a category, a threshold or a
grouping — that is the measured procedure, and it is the experiment. No subagent writes a
results document: one voice, one term per concept.

**A subagent inherits nothing** — not this conversation, not any memory system. Every
delegation must name the file or table, state the question, and state the return shape.

**A subagent's summary is not a reading.** `ground-claims` forbids citing what was not read;
a subagent reading a paper does not satisfy that. Fetch and read anything load-bearing here,
in this session, before citing it.

## Before compaction / at the end of a work block

Invoke the `checkpoint` skill: it flushes state into `ROADMAP.md` and, when compaction is
imminent, leaves a handoff note for the next context window.

## Conventions

*Fill this section in for your own project — house rules that cost time when broken tend to
belong here. Examples of the kind of thing that goes in this section:*

- The language/runtime and how to invoke it (e.g. `uv run` for everything).
- Lint/format tooling and any gotcha about running it from the wrong directory.
- Notebook naming convention, if you use notebooks.
- What is git-ignored (raw data) versus committed (results).
- Anything generated that must never be hand-patched — name the script that regenerates it.
- The `ROADMAP.md` archive index is generated: append to `roadmap/<section>/<date>.md`, then run
  `uv run python scripts/maintain/build_roadmap_index.py apply`. Never hand-edit the index.
