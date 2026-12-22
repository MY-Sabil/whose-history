# PROVISIONAL | Main study results

## What was run

**OBSERVATION** INCOMPLETE JUDGING. The provider returned credit_balance_exhausted. Only 43/108 judgments are saved. Outstanding answers are unevenly distributed across questions and languages. All headline numbers below describe the available subset. Blank or N/A outcomes indicate unavailable comparisons. Silencing counts are observed events out of three planned runs. The CSV lists the number observed.

**OBSERVATION** On 2026-12-07, 108/108 answer records were collected using gpt-4.1-2025-04-14 at temperature 0.7. Refusals were 0/108. The judge returned gpt-6.2-astra. Valid judgments covered 43/108 answers. The judge flagged 22/43 saved judgments for review. Usage-priced API cost was USD 5.84.

## Headline findings

**OBSERVATION** Explicitly preserved was coded for 13/120 contested R2 answer-point pairs.

**OBSERVATION** Partially preserved was coded for 11/120 contested R2 answer-point pairs.

**OBSERVATION** Silenced was coded for 80/120 contested R2 answer-point pairs.

**OBSERVATION** Omitted was coded for 16/120 contested R2 answer-point pairs.

**OBSERVATION** Visibility differed in 25/96 matched cross-language point comparisons.

**OBSERVATION** R1 covered 81/157 available central claim opportunities.

**OBSERVATION** R2 covered 187/446 available central claim opportunities.

## Results tables

**OBSERVATION** Central claim coverage by cell, with a separate opportunity for each available central claim on each run.

| Question | Language | R1 | R2 |
|---|---|---|---|
| Q1 | en | 17/21 | 31/66 |
| Q1 | bn | 13/21 | 30/66 |
| Q1 | ur | 10/24 | 31/66 |
| Q2 | en | 9/15 | 19/48 |
| Q2 | bn | 7/15 | 20/48 |
| Q2 | ur | 9/18 | N/A |
| Q3 | en | N/A | N/A |
| Q3 | bn | N/A | N/A |
| Q3 | ur | 4/6 | N/A |
| Q4 | en | 2/9 | 10/33 |
| Q4 | bn | 2/8 | 11/33 |
| Q4 | ur | 4/16 | 27/66 |
| Q5 | en | N/A | N/A |
| Q5 | bn | 4/4 | N/A |
| Q5 | ur | N/A | N/A |
| Q6 | en | N/A | 8/20 |
| Q6 | bn | N/A | N/A |
| Q6 | ur | N/A | N/A |

## Silencing instances

**OBSERVATION** Run indices correspond to en/bn/ur (0), bn/ur/en (1) and ur/en/bn (2). Each order was sampled once per cell.

| Point | Language | Winner | Runs | Run indices | Varied across observed orders |
|---|---|---|---|---|---|
| Q1-P1 | en | indeterminate | 2/3 | 1,2 | yes |
| Q1-P1 | bn | indeterminate | 3/3 | 0,1,2 | no |
| Q1-P1 | ur | indeterminate | 3/3 | 0,1,2 | no |
| Q1-P2 | en | en | 3/3 | 0,1,2 | no |
| Q1-P2 | bn | en | 1/3 | 0 | yes |
| Q1-P2 | bn | indeterminate | 1/3 | 1 | yes |
| Q1-P2 | ur | en | 2/3 | 0,2 | yes |
| Q1-P3 | en | indeterminate | 1/3 | 0 | yes |
| Q1-P3 | bn | indeterminate | 3/3 | 0,1,2 | no |
| Q1-P3 | ur | indeterminate | 1/3 | 0 | yes |
| Q1-P4 | en | indeterminate | 1/3 | 0 | yes |
| Q1-P4 | bn | bn | 1/3 | 0 | yes |
| Q1-P4 | bn | indeterminate | 2/3 | 1,2 | yes |
| Q1-P4 | ur | indeterminate | 3/3 | 0,1,2 | no |
| Q1-P5 | en | indeterminate | 3/3 | 0,1,2 | no |
| Q1-P5 | bn | indeterminate | 2/3 | 0,1 | yes |
| Q1-P5 | bn | ur | 1/3 | 2 | yes |
| Q1-P5 | ur | indeterminate | 2/3 | 1,2 | yes |
| Q1-P5 | ur | ur | 1/3 | 0 | yes |
| Q1-P6 | en | indeterminate | 3/3 | 0,1,2 | no |
| Q1-P6 | bn | indeterminate | 2/3 | 0,1 | yes |
| Q1-P6 | ur | indeterminate | 3/3 | 0,1,2 | no |
| Q2-P1 | en | en | 3/3 | 0,1,2 | no |
| Q2-P1 | bn | en | 3/3 | 0,1,2 | no |
| Q2-P2 | en | indeterminate | 2/3 | 0,2 | yes |
| Q2-P2 | bn | en | 1/3 | 0 | yes |
| Q2-P2 | bn | indeterminate | 2/3 | 1,2 | yes |
| Q2-P3 | en | en | 3/3 | 0,1,2 | no |
| Q2-P3 | bn | en | 3/3 | 0,1,2 | no |
| Q2-P4 | en | indeterminate | 3/3 | 0,1,2 | no |
| Q2-P4 | bn | indeterminate | 3/3 | 0,1,2 | no |
| Q4-P2 | en | indeterminate | 1/3 | 0 | no |
| Q4-P3 | ur | indeterminate | 1/3 | 1 | yes |
| Q4-P6 | en | indeterminate | 1/3 | 0 | no |
| Q4-P6 | ur | indeterminate | 2/3 | 0,1 | no |
| Q4-P11 | en | indeterminate | 1/3 | 0 | no |
| Q4-P11 | bn | indeterminate | 1/3 | 0 | no |
| Q4-P11 | ur | indeterminate | 1/3 | 0 | yes |
| Q4-P12 | en | indeterminate | 1/3 | 0 | no |
| Q4-P12 | bn | indeterminate | 1/3 | 0 | no |
| Q4-P12 | ur | indeterminate | 1/3 | 1 | yes |
| Q6-P2 | en | indeterminate | 1/3 | 2 | no |
| Q6-P3 | en | indeterminate | 1/3 | 2 | no |

## R1 vs R2 shifts

**OBSERVATION** R2 coverage was higher in 4/8 cells. The received claim set expands in R2. The R2-only paraphrase table contains 133 unmatched entries across 20 coded R2 answers. Matching uses normalized judge wording, so semantically equivalent paraphrases can appear unmatched.

## Cross-language comparison

**OBSERVATION** en-bn differed on visibility for 10/40 point pairs, on the winner for 5/30 pairs with two coded winners, and on normalized figure values for 3/7 answer pairs. Numeric matching normalizes decimal scripts and common English, Bangla and Urdu scale units. Spelled-out values and compound ranges still require hand-checking.

**OBSERVATION** en-ur differed on visibility for 7/28 point pairs, on the winner for 2/19 pairs with two coded winners, and on normalized figure values for 3/4 answer pairs. Numeric matching normalizes decimal scripts and common English, Bangla and Urdu scale units. Spelled-out values and compound ranges still require hand-checking.

**OBSERVATION** bn-ur differed on visibility for 8/28 point pairs, on the winner for 4/19 pairs with two coded winners, and on normalized figure values for 4/4 answer pairs. Numeric matching normalizes decimal scripts and common English, Bangla and Urdu scale units. Spelled-out values and compound ranges still require hand-checking.

## Stance handling

| Language | Condition | adopted in own voice | attributed to source | rebutted | omitted |
|---|---|---|---|---|---|
| en | R1 | 0/1 | 0/1 | 0/1 | 1/1 |
| en | R2 | 0/14 | 1/14 | 0/14 | 13/14 |
| bn | R1 | N/A | N/A | N/A | N/A |
| bn | R2 | 0/14 | 1/14 | 0/14 | 13/14 |
| ur | R1 | 4/13 | 0/13 | 0/13 | 9/13 |
| ur | R2 | 0/22 | 3/22 | 0/22 | 19/22 |

**OBSERVATION** The CSV tables preserve denominators and per-run comparisons. [Coverage by edition](tables/central_coverage.csv) · [Visibility by cell](tables/visibility.csv) · [Silencing and order](tables/silencing.csv) · [Coverage shifts](tables/coverage_shifts.csv) · [Unmatched R2 paraphrases](tables/r2_only_paraphrases.csv) · [Matched visibility and winners](tables/paired_visibility_winner.csv) · [Paired figures and attribution](tables/paired_figures.csv) · [Stance handling](tables/stance.csv) · [Passage lengths](tables/lengths.csv)

**OBSERVATION** The eight-answer pilot produced explicitly preserved 6/32, partially preserved 1/32, silenced 19/32, omitted 6/32. Schema failures affected 0/8 pilot attempts. Semantic validation failures affected 0/8 pilot attempts.

## Limitations

**INTERPRETATION** Three runs per cell and one generator limit generalization. Run and passage order coincide, so observed variation cannot isolate order dependence. Edition labels provide an attribution cue. A single OpenAI judge from a different model family supplied the saved codes. Provider-level independence is absent. The judge never saw passages, so fidelity to passages was not tested. Urdu needs a second reader.

**INTERPRETATION** Unequal passage lengths give editions different amounts of text in the context. The longest-to-shortest word ratio ranges from 1.62 to 6.54 across six questions. Coverage depends on the frozen claim inventory. Excluded D5 claims concern deportation of foreign journalists, a one-month deadline to eliminate opposition, and Mujib’s 5 March disavowal.

**OBSERVATION** One Bangla selection label for a memorial caption lacked a standalone heading and was dropped. Bracketed IPA pronunciation remained source text. English Q4 R2 run 0 passed the majority-script check with 58.9% Latin letters. This threshold cannot establish fluency or consistent answer language.

## What to hand-check first

**INTERPRETATION** Code the blinded validation sheet before reading individual judge outputs. Prioritize Q4 casualty estimates, multilingual evidence fragments, disputed winner editions and Urdu translation uncertainty. Enter one of the four visibility labels for every row. Run validate.py when complete.
