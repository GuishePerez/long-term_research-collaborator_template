# <Experiment title: the question, not the activity>

| | |
| --- | --- |
| **Date** | YYYY-MM-DD |
| **Author** | |
| **Ticket** | [<TICKET-ID>](<link to your tracker, if any>) |
| **Status** | draft \| final |
| **In one line** | |

## Abstract

*One paragraph, written last.* What question was asked, how it was answered, the headline
result with its number, and what it implies. No citations, no tables, no forward references.

## 1. Goal and research questions

What this experiment is for, in two or three sentences.

- **RQ1** —
- **RQ2** —
- **RQ3** —

Each research question is answered explicitly in §8.

## 2. Related work

*Omit this section if nothing bears on the result.* Prior internal analyses, internal docs
that define the relevant behaviour, external references. State for each one what it
established and how this experiment differs.

## 3. Methodology

The approach, and the argument for why it can answer the research questions.

**Definitions.** The vocabulary used throughout, fixed once:

- *<term>* — <definition>

**Ground truth.** What counts as the truth in this experiment, where it comes from, and
what it does not cover.

**Error taxonomy.** The categories errors are attributed to, each one defined so that two
people would classify the same case the same way.

## 4. Experimental setup

- **Population and period** — which units of analysis, which time window, and every
  filter applied, with the count remaining after each filter.
- **Models** — algorithm, version, backend LLM, prompt, few-shot examples.
- **Search configuration** — query, embedding model, number of chunks retrieved.
- **Data sources** — tables and files, with the extraction date.
- **Environment** — anything that affects reproducibility.

## 5. Data analysis

What the assembled dataset looks like, before any conclusion: volumes, coverage, class
balance, missing values, and the sanity checks run on it. State anomalies here rather than
discovering them later in the narrative.

## 6. Results

The measurements. Tables and figures with captions; commentary limited to reading the
numbers out. Each table and figure names its source in the code mapping (§9.2).

## 7. Results analysis

Interpretation. Which hypotheses the numbers support and which they rule out, how errors
distribute across the taxonomy, and what drives the aggregate figure. Distinguish what the
data shows from what is inference.

## 8. Limitations

What this design cannot tell us. Selection effects, sample sizes, ground-truth quality,
known data problems, and any way the result could be an artefact of the setup.

## 9. Conclusions

Direct answers, one per research question:

- **RQ1** —
- **RQ2** —
- **RQ3** —

**Recommended next actions.** Concrete and ordered, each one tied to a conclusion above.

## Appendix

### 9.1 Detailed results

Per-slice and per-model tables that are too granular for §6.

### 9.2 Code mapping

| Result | Produced by |
| --- | --- |
| Table 1 | `notebooks/NN-xx-topic.ipynb`, cell "…" |
| Figure 2 | `scripts/….py` |
| Headline number | `results/….csv` via `…` |

### 9.3 Queries and prompts

The exact SQL and prompt text used, so the numbers can be reproduced without reading the
notebooks.
