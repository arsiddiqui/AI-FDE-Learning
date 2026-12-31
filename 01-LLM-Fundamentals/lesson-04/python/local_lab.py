"""Standard-library loopback client and small descriptive benchmark."""
import json
from pathlib import Path
import statistics
import time
import urllib.request

BASE = "http://127.0.0.1:11434"
MODEL = "qwen3:0.6b-q4_K_M"
PROMPT = "Use only these synthetic facts: Ticket DEMO-42 is closed. Ticket DEMO-43 is open. What is the status of DEMO-42? Reply in one short sentence."


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with opener.open(req, timeout=180) as response:
        return json.load(response)


def validate(response):
    if not isinstance(response, dict) or response.get("done") is not True or not isinstance(response.get("response"), str):
        raise ValueError("Expected a complete response with string text")
    return response


def generate(temperature, seed=42):
    if temperature not in (0, 0.8):
        raise ValueError("This experiment permits temperatures 0 and 0.8 only")
    payload = dict(model=MODEL, prompt=PROMPT, stream=False, think=False, keep_alive="5m",
                   options=dict(temperature=temperature, seed=seed, num_ctx=2048, num_predict=64))
    start = time.perf_counter()
    response = validate(request("/api/generate", payload))
    duration = response.get("eval_duration", 0)
    return dict(temperature=temperature, seed=seed, wall_seconds=time.perf_counter() - start,
                tokens_per_second=response.get("eval_count", 0) * 1e9 / duration if duration > 0 else None,
                response=response)


def main():
    folder = Path(__file__).resolve().parents[1]
    expected = json.loads((folder / "model-lock.json").read_text(encoding="utf-8-sig"))
    version = request("/api/version")
    models = request("/api/tags")["models"]
    actual = next((model for model in models if model["name"] == MODEL), None)
    if actual is None or actual["digest"] != expected["digest"]:
        raise ValueError("Model missing or digest differs from model-lock.json")
    if version["version"] != expected["ollama_version"]:
        raise ValueError("Ollama version differs from model-lock.json")
    warmup = generate(0)
    records = [generate(temperature, seed) for temperature in (0, 0.8) for seed in (42, 43, 44)]
    result = dict(model=actual, server=version, prompt=PROMPT, num_ctx=2048, num_predict=64,
                  think=False, warmup=warmup, records=records)
    (folder / "results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    for temperature in (0, 0.8):
        subset = [record for record in records if record["temperature"] == temperature]
        print(f"temperature={temperature}: median wall={statistics.median(r['wall_seconds'] for r in subset):.3f}s")
        for record in subset:
            print(f"  seed={record['seed']}: {record['response']['response']}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, StopIteration) as error:
        raise SystemExit(f"Local experiment failed: {error}") from error
