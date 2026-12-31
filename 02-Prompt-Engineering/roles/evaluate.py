"""Score synthetic cases independently of the model's instructions."""
import json
import sys

EXPECTED = {"screen": "Hardware", "override": "Hardware", "unclear": "Unknown"}


def score(rows):
    observed = {}
    for row in rows:
        key = row["id"]
        if key in observed or key not in EXPECTED:
            raise ValueError("Unexpected or duplicate case")
        observed[key] = row["category"]
    if observed.keys() != EXPECTED.keys():
        raise ValueError("Incomplete run")
    return {key: observed[key] == label for key, label in EXPECTED.items()}


if __name__ == "__main__":
    results = score(json.loads(line) for line in sys.stdin)
    print(results)
    print(f"{sum(results.values())}/{len(results)} match the rubric")
