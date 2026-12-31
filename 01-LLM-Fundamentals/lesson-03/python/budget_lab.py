import json
import tiktoken


def budget(input_tokens: int, reserved: int, capacity: int) -> tuple[bool, int]:
    if any(type(value) is not int for value in (input_tokens, reserved, capacity)):
        raise ValueError("Budget values must be integers")
    if input_tokens < 0 or reserved < 0 or capacity <= 0:
        raise ValueError("Counts must be nonnegative and capacity positive")
    remaining = capacity - input_tokens - reserved
    return remaining >= 0, remaining


if __name__ == "__main__":
    encoding = tiktoken.get_encoding("cl100k_base")
    for prompt in ["Ticket DEMO-42 is closed.", "Ticket DEMO-42 is closed.\nTicket DEMO-43 is open."]:
        count = len(encoding.encode(prompt))
        fits, remaining = budget(count, 6, 20)
        print(json.dumps(dict(prompt=prompt, input=count, reserved=6, capacity=20, fits=fits, remaining=remaining)))
