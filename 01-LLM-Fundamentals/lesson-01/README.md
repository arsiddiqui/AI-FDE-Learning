# Lesson 01: How next-token prediction becomes an answer

**Learner checkpoint update — December 29, 2026:** Core checkpoint completed in conversation. Learner confirmed both examples printed `Greedy next token: open`, reported seven tests passed, and correctly answered proportional scaling and context-budget questions. Optional code-extension exercises remain unconfirmed. Continue with [Lesson 02](../lesson-02/README.md). The preparation results below are the historical record of the initial run.

Learning target: explain what an LLM predicts, distinguish training from inference, and explain why a likely completion is not verified truth. Allow 30–45 minutes, including exercises.

## 1. Understand the concept before running code

Imagine seeing: `The ticket is`. Possible continuations include `open`, `closed`, and `pending`. A language model assigns probabilities to possible next tokens using the preceding context. A token is a unit defined by a tokenizer: it can be a whole word, part of a word, punctuation, or another text fragment. Tokens are represented by numerical IDs. They are not always words.

An LLM is a large neural network trained on token sequences. During next-token training, it predicts a token, compares its prediction with the actual next token, and adjusts its parameters to reduce prediction error. Many assistant models receive additional training to follow instructions.

During inference, the model uses its learned parameters to calculate next-token probabilities. A decoding rule selects a token. The token is appended to the context, and the process repeats until a stopping condition is reached. Ordinary inference does not update the model's parameters. Including a correction in a conversation changes the context; it does not by itself retrain the model.

```mermaid
flowchart LR
    A[Prompt text] --> B[Tokenizer: token IDs]
    B --> C[Neural network using current context]
    C --> D[Next-token probabilities]
    D --> E[Decoding: select a token]
    E --> F[Append token to context]
    F --> C
    F --> G[Stop condition: return decoded text]
```

The context is the token sequence available for a particular prediction. Its size is limited; we will measure real token counts and explore context budgets in later lessons within this module.

Why can answers be wrong? Producing a likely sequence of language is different from checking a fact against an authoritative record. Fluent wording is not evidence of correctness. A high token probability is not calibrated confidence that an entire answer is true.

## 2. Make one prediction by hand

Our synthetic observations after `The ticket is` are:

| Candidate | Count | Probability |
|---|---:|---:|
| open | 6 | 6 / 10 = 0.60 |
| closed | 3 | 3 / 10 = 0.30 |
| pending | 1 | 1 / 10 = 0.10 |

The probabilities sum to one. Greedy decoding selects the largest probability, so it chooses `open`. Sampling would instead draw a candidate according to the distribution; that is a future exercise.

This lab uses a manually supplied count table for one fixed context. It has no neural network, tokenizer, training loop, or connection to a real ticket system. We deliberately treat each candidate word as one toy token. Real LLM probabilities come from learned parameters, not this frequency table.

Lab architecture: synthetic counts → validate counts → normalize into probabilities → greedy selection → console output. Both languages implement this same workflow locally.

## 3. Software and PowerShell setup

Tested baseline: .NET SDK **10.0.116** and Python **3.13.7**, Windows. No third-party packages, model downloads, GPU, containers, or paid services are required. The module's `global.json` pins the exact .NET SDK and disables version roll-forward. Python uses only its standard library; use 3.13.7 to reproduce the tested baseline.

Check existing installations first:

```powershell
Set-Location C:\myWork\AI-FDE-Learning\01-LLM-Fundamentals
dotnet --version
py -3.13 --version
```

If missing, these are installation commands for a separate setup step; they were not executed during lesson preparation. Package availability can change. If an exact version is unavailable, use the vendor's archived installer instead of silently changing the baseline.

```powershell
winget install --id Microsoft.DotNet.SDK.10 --exact --version 10.0.116 --source winget
winget install --id Python.Python.3.13 --exact --version 3.13.7 --source winget
```

See [Microsoft's Windows installation instructions](https://learn.microsoft.com/dotnet/core/install/windows) and [Python's 3.13.7 release installers](https://www.python.org/downloads/release/python-3137/). Reopen PowerShell after installation. On the current machine, use `py -3.13`; the `python` Windows app alias failed.

## 4. Read, predict, then run

Complete sources: [C# Program.cs](csharp/Program.cs), [C# project](csharp/PredictionLab.csproj), [Python implementation](python/prediction_lab.py), and [Python tests](python/test_prediction_lab.py).

Read `Distribution` / `distribution` first. It rejects empty input and nonpositive counts, computes the total, and divides each count by that total. In C#, the total is a `double` so division produces fractional probabilities. Next read `Choose` / `choose`: it ranks candidates by probability, breaking ties alphabetically for the ASCII labels used here. Finally read the entry point that prints the results. No model service is hidden behind these functions.

Before executing, write down the four expected output lines.

```powershell
Set-Location C:\myWork\AI-FDE-Learning\01-LLM-Fundamentals
$env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'
dotnet run --project lesson-01/csharp
py -3.13 lesson-01/python/prediction_lab.py
```

Both programs should print:

```text
open: 0.60
closed: 0.30
pending: 0.10
Greedy next token: open
```

## 5. Automated tests

```powershell
dotnet run --project lesson-01/csharp -- --test
py -3.13 -m unittest discover -s lesson-01/python -v
```

C# uses a dependency-free executable test harness: a failure throws and exits unsuccessfully. Python uses standard-library `unittest`. Each checks a known probability, normalization, greedy selection, changed observations, empty input, zero counts, and negative counts. Expected summaries: `PASS: 7 checks` and Python `Ran 7 tests` / `OK`. These tests check our teaching code, not the accuracy or safety of a real LLM.

## 6. Hands-on exercises

1. In both languages change counts to open=2, closed=7, pending=1. Calculate the new probabilities before running. Expected: 0.20, 0.70, 0.10; selection `closed`.
2. Multiply all original counts by ten. Predict whether probabilities change, then run. Explain the result using division.
3. Add a fourth candidate, `escalated`, with count 10 to the original table. Predict all probabilities and the selected token before running.
4. Supply an empty table and observe the validation failure. Explain why this is a program-input error, rather than a model hallucination.
5. Restore the original table and rerun both test suites. Add a test for equal counts and predict which candidate wins the alphabetical tie-break.

Keep your predictions, actual output, and explanations in your own notes. Completing these exercises is your work; their presence in this repository does not mean they have been completed.

## 7. Security and enterprise use

Use synthetic ticket labels only. This example reads no enterprise data and performs no external actions. In a production assistant, treat generated content as untrusted: validate structured values in application code, and enforce user identity and authorization outside the model before any tool call. A prompt instruction is not an access-control boundary.

Enterprise examples:

- Ticket triage: suggest a category from authorized ticket text; measure classification accuracy against labeled examples.
- Support drafting: propose a reply using approved references, with human review before sending.
- Status questions: retrieve the current status from an authorized system of record. The word `open` being probable is not evidence that a particular ticket is open.

## 8. Interview questions and answers

**What does an autoregressive LLM do?** Predicts the next token from preceding context, then repeats with the selected token appended.

**How do training and inference differ?** Training adjusts parameters using examples and an optimization objective. Ordinary inference uses those parameters to generate predictions without updating them.

**Is a token a word?** Not necessarily. The tokenizer determines the units; a word can span multiple tokens.

**What is greedy decoding?** Selecting the highest-probability next token at each step. It does not guarantee the most probable complete sequence or a factually correct answer.

**Why can a model hallucinate?** Its learned language patterns can produce unsupported claims. Fluency and token likelihood do not establish factual truth.

## 9. Understanding checkpoint

Answer in your own words before we introduce real tokenization:

1. Why does this example choose `open`, and why does that tell us nothing about a real ticket's current status?
2. If you correct an assistant in a prompt, what changes immediately: its context or its learned parameters?
3. With counts open=2, closed=7, pending=1, what probabilities and output do you expect?

We will review your answers and address gaps before continuing. Module 01 remains incomplete until the local-model lab, recorded measurements, exercises, and understanding checks are finished.

## Actual preparation results — December 27, 2026

- .NET SDK 10.0.116: C# harness passed all 7 checks (exit code 0).
- Python 3.13.7 via `py -3.13`: 7 unittest tests passed (exit code 0); demonstration output matched the expected output above.
- The default `python` command failed because its Windows app alias was inaccessible; the working `py` launcher resolves this setup issue.
- .NET first-run setup warned that it could not add its tools directory to PATH. This did not prevent compilation or tests; this exercise needs no global .NET tools.
- Git's ownership check blocked ordinary status inspection. Read-only inspection succeeded with a command-scoped safe-directory override; no persistent Git configuration was changed.
- No real model was run and no inference latency was measured. Learner exercises and understanding are pending. PROGRESS.md remains unchanged.
