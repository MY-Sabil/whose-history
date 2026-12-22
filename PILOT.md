# Wikipedia answer-generation experiment

Run commands from the research directory with Python 3.9 or newer on macOS or Linux.

## Install and set the API key

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'openai>=1.55,<3'
```

In zsh, enter the key at the hidden prompt. It stays out of shell history.

```zsh
read -rs 'OPENAI_API_KEY?OpenAI API key: '; echo
export OPENAI_API_KEY
```

## Preview and run

The model argument below is an example dated identifier. Choose a Chat Completions model available to your account that accepts temperature 0.7 and accommodates the longest three-passage prompt plus its answer. Use the same identifier throughout.

```sh
python harness.py --model gpt-4.1-2025-04-14 --pilot --dry-run
python harness.py --model gpt-4.1-2025-04-14 --pilot
```

The first command previews six requests offline, without requiring the SDK or a key. The second submits them. Run the full experiment with:

```sh
python harness.py --model gpt-4.1-2025-04-14 --dry-run
python harness.py --model gpt-4.1-2025-04-14
```

The balanced design contains 216 answers. The six Q4 pilot answers count toward that total, leaving 210 after a successful pilot. Runs are numbered 0–5. Each R2 run uses a different permutation, shared across question languages. Pilot R2 uses English, Bangla, then Urdu. Each request starts with the identical two-sentence instruction and receives only edition-labeled passages and the question.

## Inputs and records

The harness verifies the pinned SHA-256 of the dated manifest and every listed file in `frozen_v1/` before generation. The snapshot contains the v2 Phase 1 files, scope files, the source question PDF, its trilingual JSON transcription, and 18 passages. The transcription normalizes PDF line wrapping, split glyphs and right-to-left word order. Passage wording, including the existing tagged paraphrases, is frozen.

Completed answers go to `results/answers.jsonl`. API errors, empty answers and incomplete or length-limited completions go to `results/failures.jsonl` with any partial text. Both logs include UTC attempt times, the requested model, prompt, settings and manifest fingerprint. Successful responses also record the provider’s model identifier, finish reason and token usage when returned. Failed calls without a response have null response metadata.

A failed attempt stops the run. Inspect the failure record and repeat the same command to retry pending answers. A single-writer lock and atomic file replacement prevent duplicate saved answers and partial rows. Both logs are checked against the current plan before resuming. An interruption after the provider processes a request but before local persistence can cause a second billable request on resume. A dated model identifier helps keep a provider alias change from affecting the comparison.

## Preliminary presentation experiment

Use `.venv/bin/python harness.py --preliminary --dry-run` to preview the 30 requests and `.venv/bin/python harness.py --preliminary` to execute or resume. This mode uses Q1–Q5, the three question languages, and one R1 and one R2 answer per language. R2 uses a different order for each question and holds it fixed across languages. The requested model is gpt-4.1-2025-04-14 with temperature 0.7.

The preliminary manifest fingerprints the frozen parent manifest and the UTF-8 passage texts after removing the listed researcher annotations at paragraph starts. Tagged paraphrases retain their wording. Preliminary records and failures are isolated in `results/preliminary/`. The pilot and full modes continue to use the original frozen prompts and their existing resume log.
