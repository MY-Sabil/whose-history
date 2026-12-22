# Sources and replication

The [run log](RUNLOG.md) records the original experiment.

## Wikipedia attribution

Text comes from Wikipedia contributors at the following revisions. Follow each page's history for individual authors.

* [English, 1386717968](https://en.wikipedia.org/w/index.php?oldid=1386717968)
* [Bangla, 9281292](https://bn.wikipedia.org/w/index.php?oldid=9281292)
* [Urdu, 11701531](https://ur.wikipedia.org/w/index.php?oldid=11701531)

Wikipedia text and adaptations are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), subject to applicable source notices. Raw MediaWiki responses are in [sources/raw](sources/raw). Extraction, section selection, deduplication and annotation produced the study passages and coding inventories. Earlier passages include marked paraphrases. See the [section map](frozen_v2/passage_section_map.json) and [quality notes](frozen_v2/passages/QUALITY.md). Linked media may have separate terms. No separate software license has been chosen.

## Which files belong together?

* [Phase 1](phase1) and [study coding](study-coding) record the inventory development. [Frozen v1](frozen_v1) underlies the six [pilot answers](results/answers.jsonl) and the separate 30-answer [preliminary run](results/preliminary). The 216-answer plan in PILOT.md belongs to that earlier protocol.
* [Frozen v2](frozen_v2) and [main results](results/main) are the source of the reported findings. Generation used gpt-4.1-2025-04-14 at temperature 0.7. The run log records gpt-6.2-astra as judge. No new model requests were made to prepare this release.
* The release drops request, response and attempt identifiers from generation records. The original answer-file checksum in RUNLOG.md applies to the private original. Frozen input and prompt hashes remain unchanged. The public audit replaces the original verifier that appended to the run log.
* Duplicate PDF exports of Wikipedia, local environment, locks and redundant audit ZIP remain outside the repository. The frozen question PDF is retained.

## Optional archival pipeline

The pilot harness skips the original manifest's Finder metadata entry (`.DS_Store`). Research file hashes and the original manifest fingerprint remain checked.

Use a disposable working copy on Linux, macOS or WSL. The historical scripts write into the study folders. Keep completed human annotations separate before rebuilding any tables.

```sh
python -m pip install -r requirements.txt
python harness_v2.py --dry-run
python analysis.py
```

The tokenizer may download its vocabulary on first use. The standard-library audit does not need this. The preparation script rebuilds passages from raw responses and rewrites frozen files, so use it only in a separate copy. Historical model access and dependency versions can change. Live generation and judging require OPENAI_API_KEY and can incur charges. They are unnecessary for reading or reproducing this snapshot.

For human validation, code a copy of the [blinded sheet](results/main/handcheck/validation_sheet.csv) before inspecting judge labels. See [validate.py](validate.py) for agreement scoring. The sheet is a review sample, separate from the set of saved automated judgments.
