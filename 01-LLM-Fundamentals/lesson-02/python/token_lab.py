"""Real tokenization of synthetic text; no model inference."""
import json
import tiktoken

SAMPLES = ["hello world", "hello world!", " hello world", "hello  world",
           "Ticket DEMO-42 is closed.", "Café ☕", ""]


def inspect(text: str, encoding) -> dict:
    ids = encoding.encode(text)
    return {"text": text, "ids": ids, "count": len(ids), "decoded": encoding.decode(ids)}


if __name__ == "__main__":
    encoding = tiktoken.get_encoding("cl100k_base")
    for sample in SAMPLES:
        print(json.dumps(inspect(sample, encoding), ensure_ascii=True))
