# Operations inventory — <project name>

Optional. Use it when the work has recurring operations (maintenance, reviews, releases) that may
one day be automated, or whose failures keep repeating. Kept by the coordinator: append whenever a
new kind of task, catch or failure appears. Never rewrite history; correct by appending to the log.

Kinds: **M** mechanical (a script or CI could do it), **J** judgment (an agent drafts, an independent
reviewer checks), **H** human gate (a person must decide).

## 1. Tasks

| # | Task | Trigger (event) | Kind | Who decides | Tooling today |
| --- | --- | --- | --- | --- | --- |
| T1 | <what is done> | <what starts it> | M / J / H | <role, not a name> | <script, skill, by hand> |

## 2. Catches

What a review step caught that tests and lint did not. Evidence for keeping that step.

- YYYY-MM-DD <task #>: <what was wrong, who caught it>.

## 3. Failures

What went wrong in the process itself — what an automated system must prevent.

- YYYY-MM-DD <task #>: <what happened, the consequence, how it was resolved>.

## 4. Log

- YYYY-MM-DD created.
