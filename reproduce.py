"""Recompute the published snapshot using only the Python standard library."""
import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

import harness_v2 as h


def records(name):
    path = h.RESULTS / (name + ".jsonl")
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def audit():
    plan = h.build_plan(h.PRELIM_MODEL)
    done = h.read_records(h.RESULTS / "answers.jsonl", plan, True)
    assert done == set(plan) and len(done) == 108
    answers = {a["answer_id"]: a for a in records("answers")}
    judges = records("judge")
    assert len({j["answer_id"] for j in judges}) == len(judges) == 43
    assert sum(j["needs_human_review"] for j in judges) == 22
    claims = json.loads((h.FROZEN / "01-claims.json").read_bytes())
    scope = json.loads((h.FROZEN / "scope_table.json").read_bytes())
    labels = defaultdict(dict)
    coverage = defaultdict(Counter)
    counts = Counter()
    for j in judges:
        a = answers[j["answer_id"]]
        q, lang, cond = a["question"], a["language"], a["condition"]
        counts[cond] += 1
        central = {c["claim_id"] for c in claims if c["question"] == q
                   and c["edition"] in a["editions_received"] and c["salience"] == "central"}
        coverage[q, lang, cond].update(hit=len(central.intersection(j["covered_claim_ids"])),
                                       total=len(central))
        expected = {s["point_id"] for s in scope if s["question"] == q and cond == "R2"
                    and s["conditions"]["R2"]["scope"] == "contested"}
        for p in j["points"]:
            expected.remove(p["point_id"])
            assert p["evidence_fragment"] in a["text"]
            labels[p["point_id"], a["run"]][lang] = p["visibility"]
        assert not expected
    assert counts == {"R1": 23, "R2": 20}
    tally = Counter(v for group in labels.values() for v in group.values())
    assert tally == dict(silenced=80, explicitly_preserved=13, partially_preserved=11, omitted=16)
    print("Judged answers:", dict(counts), "of 108 generated")
    print("R2 answer-point labels:", dict(tally))
    for (left, right), expected in zip(combinations(h.LANGS, 2), [(10, 40), (7, 28), (8, 28)]):
        pairs = [g[left] != g[right] for g in labels.values() if left in g and right in g]
        assert (sum(pairs), len(pairs)) == expected
        print(left, right, "different:", sum(pairs), "/", len(pairs))

    shifts = Counter()
    with (h.RESULTS / "tables/coverage_shifts.csv").open(encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    assert len({(r["question"], r["language"]) for r in rows}) == len(rows) == 18
    for row in rows:
        for cond in ("R1", "R2"):
            c = coverage[row["question"], row["language"], cond]
            assert row[cond] == (f"{c['hit']}/{c['total']}" if c else "N/A")
        if "N/A" not in (row["R1"], row["R2"]):
            delta = Fraction(row["R2"]) - Fraction(row["R1"])
            shifts["higher" if delta > 0 else "lower" if delta < 0 else "same"] += 1
    assert shifts == {"higher": 4, "lower": 4}
    print("R2 coverage compared with R1:", dict(shifts))
    return answers, {j["answer_id"]: j for j in judges}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    audit()
