# Build rules

Optional. Copy to `designs/build-rules.md` (or one per repository) and fill in the placeholders.
Every build specialist reads it before planning; its kickoff carries only what is specific to the
ticket (`designs/_templates/kickoff-build.md`). Reviewers read `coding-standards.md` instead.

## Shape

- Write the smallest change that meets the ticket.
- Validate only at system boundaries: files, external services, the user's input. Trust your own
  functions' return values.
- Each new function or module earns its place: deleting it would push complexity into its callers.
  A function used once lives where it is used; an interface with one implementation is a function.
- Before adding code, look for code that already does the same thing (in meaning, not just in text)
  and call it.
- One home per invariant.
- Structure and behaviour go in separate commits, and in separate pull requests when the structural
  part is large.
- Add no flags, settings or compatibility paths unless the ticket names them. A compatibility path
  names the condition for removing it.

## Tests

- Test through public names. Expected values are literals or worked examples, never computed the way
  the code computes them. Patch only boundaries (external services, time, network, filesystem root).
- When replacing an implementation, write pinning tests first and commit them on the old code.
- A bug fix comes with a test, at the interface, that shows the bug.

## Gates

Done means all of these pass:

- `<test command>`, `<lint command>`, `<format check>`;
- `<size or shape checks, if any>`;
- `<behaviour-preservation check, if any: replay, snapshot, output diff>`;
- the ticket's own "Done when".

Meet a gate by fixing the cause. If the only way to pass is to delete or skip code, add an exception,
or raise a limit, stop and report it. **A size limit may be raised only for a structural change,
never for a fix or a feature**; the pull request names each raised entry with a reason, and the
coordinator approves it.

## Size

A pull request over **400 changed lines** (moves excluded) is split, or says why not.

## Report to the coordinator — the same order as the pull request description

1. **Plan:** what and why, in three lines.
2. **Picture:** the smallest view of the change (a call-tree or file-tree diff, the moved names).
3. **Evidence:** before and after (tests, behaviour checks, output diffs).
4. **Merge risk:** one-way or two-way door; what breaks for a user if it is wrong.
5. **Lines:** added and deleted per file (`git diff --numstat origin/<default>`).
6. **What else can be deleted:** in the diff, or next to it.

## Evidence traps

- **Every before/after comparison carries a negative control:** one known-different pair, so the
  checker is shown to report a difference. "Identical" from a checker never seen to fail proves
  nothing.
- **Test data can be silently ignored** by a `.gitignore` higher up (a parent repository ignoring
  `*.csv`, say): a test passes locally and its data is never committed. Check that `git ls-files`
  lists every file a test reads before reporting.
- **A shell wrapper or hook can rewrite tool output** (a token-saving proxy, an alias): evidence comes
  from the raw binary (`/usr/bin/diff`) or from Python, never from a wrapped command.

## Git

- One branch per ticket, from a fresh `origin/<default>`; `git branch --unset-upstream` so a bare
  push cannot target the default branch.
- Stage by explicit path. Push only on the user's go, typed in your own session.
- Force pushes are denied. To update a pushed branch, **merge `origin/<default>` in; never rebase**.
- **A shared generated file that conflicts between parallel branches** (a lock file, a measured
  baseline) gets a written recipe here, e.g.: resolve each conflicted entry to the value that keeps
  both sides valid, regenerate it with `<command>`, and check the diff against the default branch only
  moves in the allowed direction.
- `<repository-specific recipes: worktree setup, environment files, description upload>`.
