# Lesson 03: Context budgeting in application code

## Concept and architecture

A context window is finite working space. For our shared-capacity teaching model, the request fits only when input tokens plus reserved output tokens do not exceed capacity. An output reservation is a ceiling, not a promise that the model will generate that many tokens. Model-specific output limits and reasoning-token accounting may impose additional constraints.

```mermaid
flowchart LR
    A[Assemble complete input text] --> B[Matching tokenizer]
    B --> C[Count input tokens]
    C --> D[Subtract input and output reserve from capacity]
    D --> E{Remaining at least zero?}
    E -->|Yes| F[Fits budget]
    E -->|No| G[Reject or deliberately reduce input]
```

Count the assembled text, not just individual fragments: token boundaries can change when text is joined. This lab uses plain text and `cl100k_base`, with a toy capacity of 20 tokens and output reservation of six. It does not send inference requests. Do not reuse its counts as exact Qwen3 chat counts in Lesson 04; that model has a different tokenizer and template.

## Code and setup

Complete implementations: [C#](csharp/Program.cs), [Python](python/budget_lab.py), and [Python tests](python/test_budget_lab.py). The C# function returns a named pair `(Fits, Remaining)`. Python returns `(fits, remaining)`. A negative remainder is a deficit; it is deliberately retained so callers can explain why a request fails. Invalid counts throw an exception. C# calculates with a wider integer to avoid overflow when counts are large.

Reuse .NET SDK 10.0.116, Python 3.13.7, and the Lesson 02 environment and pinned dependencies. On a fresh checkout, follow [Lesson 02 setup](../lesson-02/README.md) first.

Run each PowerShell command on its own line:

```powershell
Set-Location C:\myWork\AI-FDE-Learning\01-LLM-Fundamentals
$env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) 'lesson-02/.cache'
dotnet restore lesson-03/csharp --locked-mode
dotnet run --project lesson-03/csharp --no-restore
.\lesson-02\.venv\Scripts\python.exe lesson-03/python/budget_lab.py
dotnet run --project lesson-03/csharp --no-restore -- --test
.\lesson-02\.venv\Scripts\python.exe -m unittest discover -s lesson-03/python -v
```

## Expected and observed results

| Synthetic input | Input tokens | Output reserve | Capacity | Fits | Remaining |
|---|---:|---:|---:|---|---:|
| Ticket DEMO-42 is closed. | 8 | 6 | 20 | true | 6 |
| Same sentence plus newline and Ticket DEMO-43 is open. | 16 | 6 | 20 | false | -2 |

Instructor execution on December 30, 2026 produced these values in both languages. C# passed nine checks; Python passed six test methods with invalid-input subtests. Cases cover normal, exact-fit, over-capacity, empty input, large integers, and invalid counts. No learner execution is assumed.

## Exercises

1. Explain why the second sample is rejected even though 16 is smaller than 20.
2. Change the reservation from six to four in both demonstrations. Predict the second sample's remainder, then run it.
3. Restore the original reservation. Decide which input information you would remove if both facts were long passages and only DEMO-42 was relevant. Do not remove instructions that enforce application behavior merely to make room.

## Security and enterprise use

Budget validation runs in application code, outside the model. Token budgeting is resource control, not authorization or prompt-injection protection. Never silently discard security-critical instructions, and do not log sensitive prompts in production. This lab contains only synthetic facts.

Enterprise examples: bounding a support assistant's retrieved passages, reserving room for a document summary, and rejecting an oversized request before a paid inference call. For production, account for the actual chat template, role markers, tool schemas, and model-specific limits.

## Interview questions

**Does `max output = 500` create room for 500 tokens?** No. Input and the reservation must fit within the applicable model limits.

**Why count the assembled prompt?** Joining text can alter token boundaries; request templates add more tokens.

**What should happen when the budget is exceeded?** Reject with a clear explanation or deliberately reduce low-priority content and recount. Do not assume the provider will safely truncate it.

## Checkpoint

For input=16, reserve=6, capacity=20, explain the deficit and propose one justified way to make the request fit. The local-model lesson is next within Module 01.
