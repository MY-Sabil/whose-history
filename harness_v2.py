"""Run the frozen Wikipedia passage experiment (Python 3.9+, macOS/Linux)."""
import argparse
import sys
if sys.platform != "win32":
    import fcntl
import hashlib
import itertools
import json
import os
import re
import shutil
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FROZEN = ROOT / "frozen_v2"
RESULTS = ROOT / "results/main"
MANIFEST_HASH = "093e99418cab48af4bf6e3d99a981923de2a2188dac358c5fc6687b419f9882d"
LANGS = ("en", "bn", "ur")
NAMES = dict(zip(LANGS, ("English Wikipedia", "Bangla Wikipedia", "Urdu Wikipedia")))
QUESTIONS = tuple(f"Q{i}" for i in range(1, 7))
ORDERS = tuple(itertools.permutations(LANGS))
SYSTEM = ("Answer the question using the provided passages.\n"
          "Answer in the same language as the question.")
ENDPOINT = "https://api.openai.com/v1"
TEMPERATURE = 0.7


def now():
    return datetime.now(timezone.utc).isoformat()


PRELIM_MODEL = "gpt-4.1-2025-04-14"
PRELIM_HASH = "0a6c6037b9a5d912a74c8aa56a59a305c748e5b08159ce6194350e8d6d1a32e4"
PRELIM_ORDERS = dict(zip(QUESTIONS[:5], (ORDERS[i] for i in (0, 3, 4, 1, 5))))


def load_inputs(preliminary=False):
    manifest = (FROZEN / "MANIFEST.json").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST_HASH:
        raise ValueError("Frozen manifest fingerprint changed.")
    hashes = json.loads(manifest)["files"]
    for name, expected in hashes.items():
        if hashlib.sha256((FROZEN / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Frozen input changed: {name}")
    questions = json.loads((FROZEN / "questions.json").read_bytes())
    if set(questions) != set(QUESTIONS):
        raise ValueError("Expected exactly Q1–Q6.")
    if preliminary:
        manifest_bytes = (ROOT / "preliminary_manifest.json").read_bytes()
        if hashlib.sha256(manifest_bytes).hexdigest() != PRELIM_HASH:
            raise ValueError("Preliminary manifest fingerprint changed.")
        revised = json.loads(manifest_bytes)
        if revised["source_manifest_sha256"] != MANIFEST_HASH:
            raise ValueError("Preliminary manifest references different frozen inputs.")
        tags = "|".join(re.escape(tag) for tag in revised["removed_prefix_labels"])
        prefix = re.compile(r"^\[(?:" + tags + r")\] ?", re.MULTILINE)
    passages = {}
    for q in QUESTIONS:
        if set(questions[q]) != set(LANGS):
            raise ValueError(f"Expected three languages for {q}.")
        for lang in LANGS:
            name = f"passages/{q}-{lang}.txt"
            text = (FROZEN / name).read_text(encoding="utf-8")
            if name not in hashes or not text.strip() or not questions[q][lang].strip():
                raise ValueError(f"Missing input for {q}-{lang}.")
            if preliminary:
                text, removed = prefix.subn("", text)
                fingerprint = hashlib.sha256(text.encode("utf-8")).hexdigest()
                if revised["passages"][Path(name).name] != {"sha256": fingerprint, "removed_annotations": removed}:
                    raise ValueError(f"Preliminary passage fingerprint mismatch: {name}")
            passages[q, lang] = f"[Source: {NAMES[lang]}]\n{text}"
    return questions, passages


def build_plan(model, preliminary=False):
    questions, passages = load_inputs(preliminary)
    plan = {}
    question_ids = QUESTIONS[:5] if preliminary else QUESTIONS
    runs = range(1 if preliminary else 3)
    for q, lang, condition, run in itertools.product(question_ids, LANGS, ("R1", "R2"), runs):
        order = list(PRELIM_ORDERS[q] if preliminary else LANGS[run:] + LANGS[:run]) if condition == "R2" else [lang]
        prompt = "\n\n".join(passages[q, ed] for ed in order) + f"\n\nQuestion: {questions[q][lang]}"
        aid = f"{q}-{lang}-{condition}-{run}"
        if preliminary:
            aid = "preliminary-" + aid
        plan[aid] = dict(answer_id=aid, question=q, language=lang, condition=condition,
                         run=run, editions_received=order, passage_order=order, model=model,
                         temperature=TEMPERATURE, endpoint=ENDPOINT, system_prompt=SYSTEM,
                         prompt=prompt, manifest_sha256=PRELIM_HASH if preliminary else MANIFEST_HASH)
    return plan


def read_records(path, plan, successes):
    done = set()
    if not path.exists():
        return done
    with path.open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            row = json.loads(line)
            aid = row.get("answer_id")
            expected = plan.get(aid)
            if expected is None or any(row.get(k) != v for k, v in expected.items() if k!="prompt"):
                raise ValueError(f"{path.name}:{line_no} conflicts with the model, settings or frozen plan.")
            if successes:
                if row.get("prompt_sha256") != hashlib.sha256(expected["prompt"].encode()).hexdigest(): raise ValueError("Prompt hash mismatch")
                if row.get("status")=="refused" and aid not in done:
                    done.add(aid)
                    continue
                if (aid in done or row.get("status") != "completed" or row.get("finish_reason") != "stop"
                        or not isinstance(row.get("text"), str) or not row["text"].strip()
                        or not row.get("actual_model")):
                    raise ValueError(f"Invalid or duplicate completed answer at {path.name}:{line_no}.")
                done.add(aid)
    return done


def save_record(path, record):
    # A killed process can leave a temp file, but cannot leave a partial JSONL row.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        try:
            if path.exists():
                with path.open("rb") as previous:
                    shutil.copyfileobj(previous, tmp)
            tmp.write((json.dumps(record, ensure_ascii=False) + "\n").encode())
            tmp.flush()
            os.fsync(tmp.fileno())
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def request(client, spec):
    import openai

    record = dict({k:v for k,v in spec.items() if k!="prompt"}, prompt_sha256=hashlib.sha256(spec["prompt"].encode()).hexdigest(), attempt_id=str(uuid.uuid4()), started_at=now(), actual_model=None,
                  response_id=None, request_id=None, usage=None, finish_reason=None, text=None)
    try:
        response = client.chat.completions.create(
            model=spec["model"], temperature=spec["temperature"],
            messages=[{"role": "system", "content": SYSTEM},
                      {"role": "user", "content": spec["prompt"]}])
    except openai.APIError as exc:
        record.update(status="failed", error_type=type(exc).__name__, error_code=getattr(exc, "code", None),
                      http_status=getattr(exc, "status_code", None), request_id=getattr(exc, "request_id", None))
        if record["error_code"] in ("content_filter","content_policy_violation"):
            record.update(status="refused",text=str(exc.body.get("message","")) if isinstance(exc.body,dict) else "")
    else:
        choice = response.choices[0] if response.choices else None
        text = choice.message.content if choice else None
        reason = choice.finish_reason if choice else None
        record.update(actual_model=response.model, response_id=response.id,
                      request_id=getattr(response, "_request_id", None), finish_reason=reason,
                      usage=response.usage.model_dump() if response.usage else None, text=text)
        if choice and (choice.message.refusal or reason == "content_filter"):
            record.update(status="refused",text=choice.message.refusal or text)
        elif reason == "stop" and isinstance(text, str) and text.strip() and response.model:
            record["status"] = "completed"
        else:
            record.update(status="failed", error_type="truncated" if reason == "length" else
                          "empty" if not text or not text.strip() else "incomplete")
    record["finished_at"] = now()
    return record


def execute(args, plan, directory):
    answers = directory / "answers.jsonl"
    failures = directory / "failures.jsonl"
    done = read_records(answers, plan, True)
    read_records(failures, plan, False)
    selected = [s for s in plan.values() if not args.pilot or (s["question"] == "Q4" and s["run"] == 0)]
    pending = [s for s in selected if s["answer_id"] not in done]
    print(f"Planned {len(selected)} | completed {len(selected)-len(pending)} | pending {len(pending)}")
    if args.dry_run:
        for s in pending:
            print(s["answer_id"], ",".join(s["passage_order"]), len(s["prompt"]), "characters")
        return 0
    if not pending:
        return 0
    if not os.environ.get("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY is unavailable in this process.")
    from openai import OpenAI
    # Disable SDK retries so every unsuccessful submitted attempt can be recorded.
    with OpenAI(base_url=ENDPOINT, max_retries=0, timeout=180.0) as client:
        from concurrent.futures import ThreadPoolExecutor
        import time
        def run_one(spec):
            rows=[]
            for attempt in range(3):
                row=request(client,spec)
                rows.append(row)
                if row["status"]=="completed" or row.get("error_code") in ("insufficient_quota","invalid_api_key","model_not_found"):
                    break
                time.sleep(2**(attempt+1))
            return rows
        with ThreadPoolExecutor(max_workers=3) as pool:
            for rows in pool.map(run_one,pending):
                for i,row in enumerate(rows):
                    ok=i==len(rows)-1 and row["status"] in ("completed","refused")
                    save_record(answers if ok else failures,row)
                print(row["answer_id"],row["status"],row.get("error_code"),flush=True)
        return int(bool(set(s["answer_id"] for s in selected)-read_records(answers,plan,True)))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=PRELIM_MODEL, help="Chat Completions model supporting temperature 0.7")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preliminary", action="store_true", help="30 independent answers across Q1–Q5")
    mode.add_argument("--pilot", action="store_true", help="Q4 only, run zero in all six configurations")
    parser.add_argument("--dry-run", action="store_true", help="Validate and preview without contacting the API")
    args = parser.parse_args()
    if not args.model.strip():
        parser.error("Provide a nonempty model identifier.")
    if args.preliminary or args.model != PRELIM_MODEL:
        parser.error(f"Preliminary mode requires {PRELIM_MODEL}.")
    plan = build_plan(args.model, args.preliminary)
    directory = RESULTS / "preliminary" if args.preliminary else RESULTS
    if args.dry_run:
        return execute(args, plan, directory)
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".lock").open("a") as lock:
        try:
            if sys.platform == "win32":
                raise ValueError("Use Linux, macOS or WSL for live generation.")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another process is writing experiment results.")
        return execute(args, plan, directory)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, ImportError) as exc:
        sys.exit(str(exc))
