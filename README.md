# Long-term research collaborator template

A starting point for using Claude Code as a persistent collaborator on a multi-week/month
research or analysis project — one where a single conversation, or even a single context
window, can't hold the whole history, but the next session still needs to pick up exactly
where the last one left off.

The core problem this solves: **Claude has no memory between sessions, and a context window
that fills up mid-project loses everything not written down.** The pattern here is not a
memory feature — it's a small set of conventions (a working-state file, an append-only dated
archive, custom subagents, and skills that enforce how things get written) that make the
project's own files the memory. Read `ROADMAP.md` at the start of a session and you have
everything: what's done, what's next, why past decisions were made, and where they're proven.

## What's in here

```
CLAUDE.md              instructions read at the start of every session in this project
ROADMAP.md             Now / Next (≤ 5) / Blocked on / an index into the archive — read this first
roadmap/
  backlog.md           Deferred / Done / Decided against — where items leaving Next go
  decisions/<date>.md  choices made, and why — not to be re-litigated
  findings/<date>.md   verified facts, numbers, bugs — with their source
  dead-ends/<date>.md  what was tried and didn't work, so it isn't retried
results/
  NN-<topic>.md        one finished, self-contained write-up per experiment
designs/
  <session>/           a specialist session's plans, drafts and handover notes
  _templates/          handover note and (optional) operations inventory
scripts/maintain/
  build_roadmap_index.py   regenerates ROADMAP.md's archive index from roadmap/; `counts` checks the budget
scripts/new-harness.sh     creates a harness for one or more repositories from this template
scripts/launch-specialists.sh  starts the specialists as background sessions from designs/kickoffs/
scripts/allow-routine.py   installs push/delete ask rules and the routine-git allow list (run by the user);
                           --allow-feature-pushes opts a repository into prompt-free feature-branch pushes
.claude/
  agents/               subagents with narrow, single-purpose jobs (see below)
  skills/                skills that carry the actual "how to write this" instructions
  settings.json          a hook that prints ROADMAP.md at the start of every session
```

## The core idea: three tiers of writing

| Tier | File | Purpose |
| --- | --- | --- |
| Working state | `ROADMAP.md` `Now`/`Next` | What's in flight, rewritten in place every session |
| Raw archive | `roadmap/<section>/<date>.md` | Append-only, dated, never rewritten — the lab notebook |
| Finished narrative | `results/NN-<topic>.md` | One self-contained story per experiment, written once results are in |

Keeping these separate is what keeps `ROADMAP.md` short enough to read every session (it's
just `Now`, `Next`, and a one-line-per-entry index) while still preserving everything in
detail, dated, in the archive. A results document never becomes a diary of how the work went;
the archive carries that instead.

## A harness above the code: coordinator and specialists

The folder is meant to sit **outside** the code it supervises — one or more repositories, each with
its own `CLAUDE.md` or `AGENTS.md`. `CLAUDE.md` here lists them (path, what their own instructions
govern, which session works there). A session follows a repository's instructions only for work in
that repository, and never writes harness notes (roadmaps, handovers) into it.

With several repositories, work runs as separate Claude Code sessions:

- one **coordinator**, started in this folder, owns `ROADMAP.md` and `roadmap/`, sequences the work
  and reviews every plan and every draft before it is acted on or posted;
- one **specialist per repository**, started in that repository (so its own instructions load) with
  this folder added via `--add-dir`, owns `designs/<session>/` and its branches there, and writes a
  handover note at the end of each work block.

They talk with `SendMessage`: a self-contained first line; reports carry the commit, the paths and
the counts. Pushes, merges and anything posted happen only on the user's go, typed in the session
that does it. New sessions start from a kickoff message (format in the `checkpoint` skill).
`CLAUDE.md` § Sessions has the full protocol.

### Roadmap discipline

`Next` holds at most 5 committed items. Every item leaves by a named route — done, `Blocked on`
(a person owes something), backlog `Deferred`, or backlog `Decided against` — never by deletion.
New ideas while `Next` is full go to `roadmap/backlog.md`. `build_roadmap_index.py counts` checks
the budget.

### Creating a harness

```bash
scripts/new-harness.sh [--dest-root DIR] [--launch] <name> <repo-path> [<repo-path>...]
```

Copies this template's tracked files to `$HARNESS_ROOT/<name>` (default `~/research-harnesses`),
empties the roadmap, writes one row per repository into `CLAUDE.md` (recording which file holds its
instructions; the summary is left for a session to write after reading it), runs `git init` with a
first commit, and prints the kickoff messages for the coordinator and each specialist (also saved
in `designs/kickoffs/`). It never writes into a repository. `--launch` also starts the specialists
in the background (`claude --bg`, `acceptEdits` or `auto`, never `bypassPermissions`) via
`scripts/launch-specialists.sh`; that needs the harness and each repository trusted interactively
first and the permission rules installed by the user (`! python3 scripts/allow-routine.py`) (`CLAUDE.md` § Launching specialists),
so on a brand-new harness the usual order is: create, start the coordinator there, trust each
repository once, run `allow-routine.py`, then the launcher. Optional parts: an operations inventory (`designs/_templates/`) and a
worktree recipe per repository (`CLAUDE.md` § Worktrees).

## The agents

Small, single-purpose subagents that a session delegates to rather than doing the work inline
— each one gets a fresh context and a narrow job, so it isn't biased by the reasoning that
produced whatever it's checking.

- **`archive-search`** — answers "have we tried this? what did we conclude about X?" by
  reading `ROADMAP.md`'s index and the archive, without polluting the main session's context.
- **`claim-refuter`** — given a measured claim, tries to break it (comparability, selection
  effects, uncertainty, test-set hygiene) before it's reported anywhere.
- **`results-reader`** — reads a draft results document once, cold, as a first-time reader
  would, and reports exactly where it fails them.

## The skills

- **`checkpoint`** — flushes the session's state into `ROADMAP.md` and the archive at the end
  of a work block (a specialist writes its handover note instead), holds `Next` to 5 items, and
  prints a kickoff message when a session hands over.
- **`results-doc`** — the rules and template for writing a results document: plain language,
  one term per concept, no diary, every number traceable, and — the rule that matters most —
  report the design as it stands, not the mistakes that shaped it.
- **`ground-claims`** — before asserting a research claim as established, ground it in
  published work rather than intuition; distinguishes *established* / *contested* / *ours*.
- **`grounded-debug`** — before proposing a fix, ground the diagnosis in the installed source,
  official docs for the exact version, or your own internal docs — not a guess.

## Adopting this for your own project

1. Copy this whole structure into your project (or use it as a template repo on GitHub).
2. Fill in `CLAUDE.md` and `README.md` for your actual project — what it is, its conventions,
   where your internal docs/tickets live.
3. Delete the placeholder text in `ROADMAP.md`'s `Now`/`Next` and start using it for real.
4. The `roadmap/decisions/`, `roadmap/findings/`, `roadmap/dead-ends/` directories start
   empty — the first session that has something worth recording creates today's dated file.
5. Adjust or drop the agents/skills that don't fit your domain. `ground-claims` and
   `grounded-debug`'s "internal platform" rows are written as placeholders — point them at
   whatever your team actually uses (Confluence/Jira, Notion, internal wikis, ...).
6. `.claude/settings.json`'s `SessionStart` hook assumes this repo *is* the Claude Code
   working directory. If you're nesting this inside a larger monorepo, see the note at the
   bottom of this file.

## A note on monorepos

If you drop this into a subdirectory of a larger repo, Claude Code's session normally opens
at the outer repo's root — which means it won't discover this project's `.claude/agents/`,
`.claude/skills/`, or `.claude/settings.json` (agents and settings don't walk up/down
directories; skills only walk *parent* directories). The practical fix is a symlink from the
outer root's `.claude/agents` and `.claude/skills` into this project's, kept out of the outer
repo's commits (since they'd otherwise apply this project's tooling to unrelated work
elsewhere in the monorepo). `settings.json` is best *not* symlinked, since its hook would then
fire for every session in the monorepo, not just this project's.
