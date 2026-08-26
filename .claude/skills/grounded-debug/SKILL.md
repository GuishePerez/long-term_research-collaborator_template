---
name: grounded-debug
description: Diagnose a bug by grounding the fix in authoritative sources instead of intuition — the installed library source, official docs and changelogs for the version in use, upstream issue trackers, internal docs/tickets, and the community. Use when hitting an error, exception, stack trace, unexpected library behaviour, a wrong result from a dependency, a deprecation, or a version upgrade that broke something; and whenever about to propose a fix whose correctness depends on how someone else's code behaves.
---

# Grounded debugging

A fix that rests on a plausible-sounding guess is worse than no fix: it looks justified and
it silently misdirects the next person. Ground the diagnosis in something checkable.

But grounding is not "search the web for every bug". A web search about a bug that lives in
our own code is noise, and a forum post that superficially matches the symptom is how a
wrong fix gets a false alibi. So localise first, then ground against the *right* source.

## 1. Localise before searching

Always, and before any search:

- **Reproduce it.** Smallest input that still fails. If it cannot be reproduced, that is the
  finding — say so rather than fixing speculatively.
- **Read the real error.** Full traceback, not the last line. Which frame is ours, which is
  the library's.
- **Pin the versions** that matter, because almost every external answer is
  version-specific:

  ```bash
  uv run python -c "import <library>, sys; print(<library>.__version__, sys.version)"
  uv pip show <package> | head -3
  ```

- **Read the installed source.** For any "what does this function actually do" question, the
  library source on this machine is more authoritative than any article, and it is the exact
  version in use:

  ```bash
  uv run python -c "import <pkg>; print(<pkg>.__file__)"   # then Read / Grep that tree
  ```

## 2. Route to the right source

Classify what the bug depends on, then ground against that:

| The bug is in… | Authoritative source | Web search? |
| --- | --- | --- |
| **Our code** — wrong join key, bad filter, off-by-one, wrong aggregation, misread schema | A reproduction, the data itself, `git log`/`git blame`, our tests | No. Only for a language or library *idiom* we are unsure of |
| **A dependency's behaviour** — exception from inside the library, surprising output, deprecation, break after an upgrade | Installed source → official docs for **that version** → release notes/changelog → upstream issue tracker → community answers, in that order | Yes |
| **Our internal platform or data** — an internal system's behaviour, a database table's semantics, a column meaning something unexpected, a pipeline stage not firing | Your team's internal docs and ticket system (e.g. Confluence/Jira via an MCP server), the relevant source repo, the monitoring dashboards | Rarely — the public internet does not know about your internal systems |

For the internal case, search your internal docs/tickets **before** debugging: someone has
often already filed the issue or documented the quirk. That is usually the highest-yield
first move.

## 3. Quality of external sources

Ranked. Prefer higher, and say which one the fix rests on:

1. The installed source code, and the upstream repository at the matching tag.
2. Official documentation **for the installed version** — not the "latest" docs, which is
   the single most common way a grounded-looking answer goes wrong.
3. Release notes, changelogs, migration guides.
4. Upstream issues and pull requests — an open issue matching the symptom is strong
   evidence; a merged fix tells you which version resolves it.
5. Community answers (Stack Overflow, blog posts, forum threads) — treat as a hypothesis to
   verify locally, never as the conclusion. Check the date and the version discussed.

With `WebSearch`, put the version in the query and prefer the upstream repository and the
official docs domain. With `WebFetch`, read the actual page rather than trusting the
snippet. If `gh`/`glab` are not installed, upstream issues are reached through the web.

## 4. Verify locally, then write it down

- **A citation is not a fix.** The proof is a reproduction that failed before and passes
  after. Run it.
- **Cite or declare.** In the fix note and the commit message, either link the version-specific
  source the diagnosis rests on, or state plainly that there was no external source and it
  was diagnosed from a local reproduction. Never leave the reader unable to tell which.
- **Record it in `ROADMAP.md`** (see the `checkpoint` skill): the symptom, the actual cause,
  the source link, and the version it applies to. Under `Findings` if it is fixed, under
  `Dead ends` if a promising explanation turned out to be wrong — including what the
  matching-but-irrelevant source was, so it is not re-followed.

## 5. When not to search

- The cause is already proven by a local reproduction.
- The bug is in code written in this repository.
- The question is about our own data or schema — query it instead.
- The search would only confirm something the installed source already answers.

Skipping the search in these cases is not laziness; it is avoiding a false alibi. State that
the diagnosis is local and move on.
