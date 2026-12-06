# Coding standards — read at review

Optional. Copy to `designs/coding-standards.md` (or keep one per repository) and adapt. The
**Standards** reviewer reads this file, not the builder: the builder follows `build-rules.md`.
Linters and size checks enforce the mechanical rules; this file holds the judgement calls.

## Rules

- Names use the product's own words, as its spec defines them. A new domain word is defined in the
  spec in the same change, or replaced by an existing one.
- An invariant has one home. A guard written inline in a caller belongs to the module that owns the
  invariant.
- Compatibility code names the condition for removing it, in a comment, in the spec and on the ticket.
- A new module passes the deletion test: removing it would push complexity into its callers. If it
  would not, inline it.

## Smells to flag

Judgement calls; quote the hunk.

- Duplicated meaning: two pieces of code doing the same thing in different words.
- Speculative generality: parameters, classes or hooks for cases that do not exist.
- Middle man: a function that only passes its arguments on.
- Shotgun surgery: one change spread over many files.
- Feature envy: a function mostly using another module's data.
- Data clumps: the same three or four arguments travelling together.
- Mysterious names.

## The review of a build report

The coordinator runs both reviewers as **fresh subagents, in parallel**, on
`git diff origin/<default>...<branch>`, before the user sees the pull request. A ruling the
coordinator gave in plan review is in scope for the reviewers like any other code.

**Standards reviewer:**

> Review `git diff origin/<default>...<branch>` in `<worktree or checkout>` against
> `<path to this file>` and the smell list in it. For each finding give: file, hunk, rule or smell,
> and whether it is hard or a judgement call. Skip what the linters or size checks already enforce.
> Under 400 words.

**Spec reviewer:**

> Review the same diff against `<ticket id>` (pasted below) and `<path to the spec>`. Report:
> (a) asked for but missing or partial; (b) in the diff but not asked for; (c) present but wrong.
> Quote the ticket or spec line for each. Under 400 words.

Then the coordinator asks:

1. What can be deleted?
2. Would deleting each new module push complexity into its callers?
3. Does any new interface have only one implementation?
4. Does any new code repeat, in meaning, something that already exists?
5. Does each invariant have one home?
6. Does each compatibility path name the condition for removing it?

The coordinator sends the specialist **one combined fix list**, and clears the push once the fixes
are in; the push itself still waits for the user's go. Report correctness gaps, and do not ask for
every finding to be fixed: extra layers for impossible cases are a cost too. When the user's own
review catches something these missed, add a check or a line to this file.
