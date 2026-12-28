"""A count-based teaching model, not an LLM or a real tokenizer."""


def distribution(counts: dict[str, int]) -> dict[str, float]:
    if not counts or any(type(n) is not int or n <= 0 for n in counts.values()):
        raise ValueError("Provide at least one candidate with positive integer counts.")
    total = sum(counts.values())
    return {token: count / total for token, count in counts.items()}


def choose(counts: dict[str, int]) -> str:
    probabilities = distribution(counts)
    return min(probabilities, key=lambda token: (-probabilities[token], token))


if __name__ == "__main__":
    counts = {"open": 6, "closed": 3, "pending": 1}
    for token, probability in distribution(counts).items():
        print(f"{token}: {probability:.2f}")
    print(f"Greedy next token: {choose(counts)}")
