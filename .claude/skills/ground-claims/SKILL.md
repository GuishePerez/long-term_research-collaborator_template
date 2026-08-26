---
name: ground-claims
description: Check a research-style claim against published work before relying on it — papers, AI lab research publications, reputable engineering write-ups. Use when choosing or defending a methodology (how to attribute errors, handle selection bias, measure agreement, calibrate confidence, judge with an LLM), when stating how models or retrieval systems behave in general, when writing the Related work or Methodology section of a results document, or whenever about to assert something as established rather than measured here.
---

# Grounding research claims

The analysis in this project rests on method choices and on general claims about how models
and systems behave. Those claims should come from published work, not from recollection — and
the two must never be confused with what we measured ourselves.

## The one rule that matters most

**Literature gives us priors and methods. Our data gives us answers.**

A published number is never a substitute for measuring ours. If a paper reports that some
metric improves under some condition, that is a hypothesis to test on our data, not a result
to report. State clearly which of the three a statement is:

- *established* — supported by published work, cited;
- *contested* — sources disagree, say so and name the disagreement;
- *ours* — measured here, with the number and its source in the code mapping.

## Which claims need grounding

Ground these:

- **Method choices** — how to attribute errors between stages of a pipeline, how to correct
  for a population that was filtered by an earlier step, how to measure inter-annotator
  agreement, whether accuracy or precision/recall is the right metric under class imbalance,
  how to treat a confidence score.
- **General claims about model behaviour** — calibration of language model confidence,
  sensitivity to prompt or chunk ordering, reliability of a model as a judge of its own or
  another model's output, retrieval recall as a ceiling on end-to-end quality.
- **Anything phrased as "it is known that" / "the standard approach is"** — if it is
  standard, there is a source. If no source can be found, it is not standard: say
  "we chose" instead.

Do not ground: our own measurements, facts about our own internal pipeline or data (that is
your internal docs/tickets — see the `grounded-debug` skill), or arithmetic.

## Source hierarchy

Prefer higher. Name which level a claim rests on when it is load-bearing.

1. **Peer-reviewed papers and well-cited preprints** (arXiv and similar). Check the venue,
   the year and the citation count as a weak signal — not proof of correctness.
2. **Research publications from AI labs** (Anthropic, OpenAI, Google DeepMind, Meta AI and
   comparable) — often the only source on current model behaviour, and usually specific
   about the setup.
3. **Engineering write-ups from organisations with a track record**, where the setup is
   described well enough to judge whether it transfers.
4. **Vendor documentation and marketing** — usable for what a product *does*, not for
   whether an approach *works*. Read sceptically.
5. **Individual blog posts and forum answers** — a lead to a primary source, not a source.

Use `WebSearch` to find candidates and `WebFetch` to actually read them.

## Non-negotiables

- **Only cite what was actually read.** Never cite a title, author or number from memory,
  and never present a search snippet as if the paper had been read. If a source could not be
  fetched, say "could not verify" rather than citing it. A fabricated or misremembered
  citation is worse than no citation, because it cannot be caught by a reader who trusts us.
- **Check that the source says it.** Read the setup, not just the abstract. A paper's
  headline often overstates what its experiments show.
- **Check transferability, explicitly.** State in one clause why a published result should
  transfer to *your* setting — your data, your population, your class balance, your review
  loop — or what the gap is. A result from a different domain, different document lengths or
  a differently-balanced benchmark may not carry over.
- **Check recency.** Model behaviour claims age quickly. For anything about current models,
  prefer the last 12–18 months and note when an older result may no longer hold.
- **Two independent sources** for a claim the conclusions depend on. One source is a lead.

## Where the grounding ends up

- **Related work** in the results document (`results-doc` skill) — what each source
  established, and how our work differs. Not a literature dump: only sources that bear on
  the result.
- **Methodology** — when a method is taken from published work, cite it there so the choice
  is defensible rather than arbitrary.
- **Appendix** — full references with links and access dates.
- **`ROADMAP.md` Findings** — when a search changes the plan, record what was found and the
  link, so the next session does not re-derive it. If a promising approach was rejected
  because the literature says it fails in our setting, that belongs in `Dead ends` with the
  source.
