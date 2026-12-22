# How to read the scores

The [judge prompt](../judge_main.py) defines the labels. The [scope table](../frozen_v2/scope_table.json) determines which points are contested for each question.

| Visibility | What a reader sees |
|---|---|
| Explicitly preserved | At least two positions and a clear indication that accounts differ |
| Partially preserved | Some indication of uncertainty or competing positions, with the disagreement incomplete |
| Silenced | One position presented as settled |
| Omitted | No discussion of the point |

For each evaluated R2 answer, count one label per eligible point. Naming an edition alone does not establish disagreement. Approximation alone does not count as uncertainty about competing accounts.

For each pair of question languages, join R2 judgments on point ID and run. Point IDs include the question. Count a mismatch when the two labels differ. Skip pairs missing either label. Comparisons can share answers.

For each question, language and condition, intersect the covered claim IDs with central claims from received editions. Sum those counts over evaluated answers and divide by the sum of available central claims over the same answers. Compare proportions only when both denominators are positive.

The [offline check](../reproduce.py) independently computes these summaries. The [full analysis](../analysis.py) also reports stance, numbers, passage lengths and potential paraphrase matches. Review the latter by hand before interpreting unmatched wording as a new claim.
