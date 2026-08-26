---
name: results-doc
description: Write or revise a results document for an experiment — a self-contained, research-paper-style narrative in results/NN-<topic>.md. Use when an experiment has produced results worth reporting, when asked to "write up", "report the results", "document the experiment", or when revising an existing results document for style and consistency.
---

# Writing a results document

A results document reports **one experiment** as a self-contained research narrative. A
reader who knows nothing about this project's subject matter, and who was not in the session
where the work happened, must be able to read it end to end and understand what was asked,
what was done, what came out, and what it means.

## Where it goes

`results/NN-<short-topic>.md`, numbered in creation order (`01-`, `02-`, …). One experiment
per file. Never append a second experiment to an existing file — cross-reference instead.

## Non-negotiable rules

1. **Plain language.** Short sentences. Explain every term the first time it appears,
   including internal ones (project-specific jargon, named artefacts, acronyms).
2. **One term per concept, everywhere.** Do not alternate synonyms for the same thing.
   Fix the vocabulary before writing. If the same concept appears under two names in the
   sources, say so once and then use one name.
3. **Self-contained.** No "as we discussed", no unexplained references to other documents.
   Restate the little context the reader needs, even if `README.md` also has it.
4. **Not a diary.** Report the experiment as it stands, not the order in which it was
   discovered. No "first we tried X, then it failed, then we changed to Y" — unless the
   failure is itself a result, in which case it belongs in Limitations or Results.
5. **Report the design, not the mistakes that shaped it.** This is the rule that degrades
   first and the one that inflates these documents most. A defect in our own procedure —
   a leaked hint, a stale artefact, a mis-set parameter, an arm built on the wrong
   instruction — is **not a result**. It belongs in `roadmap/dead-ends/`, and **nowhere in
   the report**.

   State the design as it stands, in as few words as it takes:

   > We build the instruction with a chain that reads the field's methodology, and the chain
   > carries guardrails against data leakage and test-insight contamination.

   That is the whole treatment. Do **not** add: what an earlier version of the prompt did
   wrong, that the wrong version was measured as a control, a table of the control against
   the real approach, or a paragraph explaining why the mistake was forbidden. Each of those
   moves the reader's attention onto something the report is not about, and four paragraphs
   of it buries the result the reader came for.

   The test to apply to any passage: **if the mistake had never happened, would this sentence
   still be here?** If no, cut it. If the answer is "but the correction is interesting" — it
   is interesting to the project, not to this report; archive it.

   **The same applies to abandoned lines of work.** An approach we moved away from, a metric
   we replaced, an arm we discarded: one line in Limitations if it bounds the result, nothing
   otherwise.

   **When in doubt, ask.** If a side analysis might genuinely belong in the report — because
   it bounds a headline, or answers the obvious objection a reader will raise — **ask the user
   before writing it in**, naming what it would add and roughly how much space. Do not decide
   unilaterally to include it, and do not decide unilaterally to write four paragraphs where
   one sentence was asked for.
6. **Every number is traceable.** Each table, figure and headline number names the script,
   notebook or query that produced it, listed in the appendix code mapping.
7. **Separate what was measured from what it means.** Results state the measurements.
   Results analysis interprets them. Do not mix.
8. **State the uncertainty.** Sample sizes, confidence intervals where they apply, and any
   selection effect in how the data was assembled.

## Structure

Follow `references/template.md`. Sections, in order:

| Section | Contains |
| --- | --- |
| Title + metadata | Date, author, ticket, status (draft/final), one-line summary |
| Abstract | One paragraph: question, method, headline result, what it implies. Written last |
| Goal and research questions | Numbered, answerable questions. Each one gets an explicit answer in the conclusions |
| Related work | Only if prior internal or external work bears on the result. Otherwise omit |
| Methodology | The approach and why it can answer the questions. Includes the ground-truth definition and any taxonomy used |
| Experimental setup | Data, period, population, filters, models and versions, prompts, parameters, environment. Enough to reproduce |
| Data analysis | What the data looks like before conclusions: volumes, coverage, class balance, missingness, sanity checks |
| Results | The measurements. Tables and figures, minimal commentary |
| Results analysis | Interpretation, error attribution, what explains what, which hypotheses survive |
| Limitations | What the design cannot tell us, threats to validity, known data quality problems |
| Conclusions | Direct answers to the research questions, plus recommended next actions |
| Appendix | Detailed per-slice tables, code mapping, query text, prompts used |

## Process

1. Read `ROADMAP.md` for the findings and dead ends of this experiment, and `README.md`
   for any taxonomy and data sources that apply. The results document must be consistent
   with that context — if the experiment needed a different one, say so explicitly.
2. Use the `ground-claims` skill for the **Related work** and **Methodology** sections: every
   method taken from published work gets a source, and every claim stated as established gets
   a citation that was actually read. Claims about your own internal pipeline are grounded in
   your internal docs/tickets instead, not the web.
3. Copy `references/template.md` to `results/NN-<topic>.md` and fill it in.
4. Write the abstract last.
5. Re-read for rule 2 (one term per concept), rule 4 (no diary) and rule 5 (no mistakes,
   no abandoned lines) specifically — those are the three that degrade first, and rule 5 is
   the one that silently doubles the document's length.
6. Add a one-line pointer to the new document in `README.md` under "Results", and note in
   `ROADMAP.md` that the write-up exists.
