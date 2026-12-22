"""Build a single portable HTML file with no external requests."""
from pathlib import Path
import json

from reproduce import audit, h

if not __debug__:
    raise SystemExit("Run without -O so assertions are enabled.")
answers, judges = audit()
points = json.loads((h.FROZEN / "02-contested-points.json").read_bytes())
data = {
    "questions": json.loads((h.FROZEN / "questions.json").read_bytes()),
    "points": {p["point_id"]: p["description"] for p in points},
    "answers": {k: [a["text"], a["passage_order"], judges.get(k)] for k, a in answers.items()},
}
template = Path(__file__).with_name("viewer.html").read_text(encoding="utf8")
payload = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
h.ROOT.joinpath("index.html").write_bytes(template.replace("/*DATA*/", payload).encode())
