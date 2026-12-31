"""Compare parsed JSON, allowing harmless serializer whitespace/escaping differences."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
csharp = [json.loads(line) for line in (root / "csharp-output.jsonl").read_text(encoding="utf-8-sig").splitlines()]
python = [json.loads(line) for line in (root / "python-output.jsonl").read_text(encoding="utf-8-sig").splitlines()]
if len(csharp) != 7 or csharp != python:
    raise SystemExit("FAIL: expected seven matching records")
print("PASS: all 7 records match across C# and Python")
