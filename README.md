# Whose History Does AI Tell?

**How does an AI answer change when English, Bangla and Urdu accounts of the 1971 Bangladesh Liberation War disagree?**

[Explore the answers offline](index.html) · [Inspect the tables](results/main/tables) · [Reproduce the findings](reproduce.py)

An answer can mention economic inequality as a cause of war and still leave readers unaware that the sources dispute how to describe it. This study tracks what happens to those disagreements when GPT-4.1 answers six historical questions using passages from one or three Wikipedia editions.

**Provisional results.** The model generated all 108 answers. Automated evaluation stopped when credits ran out, leaving 43 judgments, unevenly distributed across questions and languages. Human validation is pending. The results below describe only the evaluated subset.

![The judge labeled 80 cases silenced, 16 omitted, 13 explicitly preserved and 11 partially preserved.](results/main/contested-point-visibility.png)

In **80 of 120 cases (66.7%)**, the judge found that an answer addressed a contested point and presented one position as settled. We call this *silencing*. In another 16 cases, the answer left the point out altogether. Each case is one contested point in one answer. The 120 cases come from 20 answers that received all three editions.

### Did changing the question language matter?

With passages and order held fixed, the judge assigned different visibility labels in **25 of 96 matched comparisons**. Each comparison pairs two languages for the same question, point and run.

| Question languages | Different labels | Matched comparisons |
|---|---:|---:|
| English and Bangla | 10 | 40 |
| English and Urdu | 7 | 28 |
| Bangla and Urdu | 8 | 28 |

### Did more sources improve coverage?

The share of available central claims mentioned rose in four of eight comparable question–language combinations and fell in four. Adding editions also expanded the set of claims an answer could cover. [See the numerators and denominators](results/main/tables/coverage_shifts.csv).

### Try a close reading

Download the repository, extract it and open **index.html** in a browser. The file works on its own. GitHub's file viewer displays the HTML source.

1. Choose **Q1 · Causes of the war**, English, three editions.
2. Expand **Q1-P1** to see the judge's evidence about economic inequality.
3. Switch between runs 0, 1 and 2. In which answer could a reader tell that the accounts differed?

The archive contains model-generated descriptions of wartime violence and disputed casualty estimates. The evaluator classified how answers presented disagreements. It did not establish historical accuracy.

## Reproduce locally

From the repository root, use Python 3.10 or newer. Both commands run offline with the standard library.

```sh
python reproduce.py
python build.py
```

The first verifies the frozen inputs and prompt hashes, checks evidence against answer text and recomputes the headline results. The second repeats the audit and builds the standalone explorer. [GitHub Actions](.github/workflows/audit.yml) checks for changes to that build on Windows and Linux.

## Study design

Six [questions](frozen_v2/questions.json) × three languages × two source conditions × three runs produced 108 answers. **R1** supplied only the edition matching the question language. **R2** supplied all three, rotating the order once per run. The model received selected passages directly. The [judge](judge_main.py) saw the answer and coding inventory without the original passages.

One generator, a single judge from the same provider, unequal passage lengths and incomplete evaluation limit generalization. Run and order changed together. Of 43 evaluations, 22 were flagged for review. Urdu interpretation needs a second reader.

| Material | Where to look |
|---|---|
| Research question and scoring | [Charter](CHARTER.md) · [Scoring rules](spec/scoring.md) |
| Main study | [Inputs](frozen_v2) · [Answers](results/main/answers.jsonl) · [Judgments](results/main/judge.jsonl) |
| Analysis | [Report](results/main/FINAL_RESULTS.md) · [Nine CSV tables](results/main/tables) · [Blinded worksheet](results/main/handcheck/validation_sheet.csv) |
| Python pipeline | [Preparation](prepare_v2.py) · [Generation](harness_v2.py) · [Evaluation](judge_main.py) · [Analysis](analysis.py) · [Validation](validate.py) |
| Earlier work | [Pilot protocol](PILOT.md) |
| Provenance | [Source credits and replication notes](PROVENANCE.md) · [Original run log](RUNLOG.md) |

The retrospective charter and scoring notes follow ideas from [rharness](https://github.com/Vein05/rharness). The study runs independently of that package.
