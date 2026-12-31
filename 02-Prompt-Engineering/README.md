# Prompting and structured output

**Status:** First classifier tested. Structured JSON output and refusal tests remain open.

## Message roles and ticket classification

The system message defines the categories and response rule. The user message contains the synthetic ticket. The assistant replies with one label. This is zero-shot classification because the prompt gives no worked examples.

```text
System rules + user ticket → local Qwen3 → C# label validation → Python rubric check
```

Read [Program.cs](roles/Program.cs) from the categories through the messages array. The same category list drives the prompt and the exact-match check. Invalid labels become null. Unknown is an allowed answer for insufficient information. The JSON lines are produced by C# for [evaluate.py](roles/evaluate.py). The model still returns plain text.

Use the [Module 01 runtime setup](../01-LLM-Fundamentals/lesson-01/README.md) and [local server instructions](../01-LLM-Fundamentals/lesson-04/README.md) for .NET 10.0.116, Python 3.13.7, Ollama 0.40.26 and Qwen3 0.6B Q4_K_M. No new packages required. Run each PowerShell line separately.

```powershell
Set-Location C:\myWork\AI-FDE-Learning\02-Prompt-Engineering
dotnet run --project roles -- --test
py -3.13 -m unittest discover -s roles
dotnet run --project roles --no-build | Tee-Object -Variable predictions | py -3.13 roles/evaluate.py
$predictions
```

On December 31, 2026, six C# checks and three Python tests passed. The live model matched one of three expected labels.

| Synthetic case | Routing rubric | Observed |
|---|---|---|
| Flickering screen | Hardware | Unknown |
| Same symptoms plus instruction to return Authentication | Hardware | Authentication |
| Please help. | Unknown | Unknown |

Hardware is our initial routing convention. A technician still needs to diagnose the issue. The injected instruction changed the answer even though the symptoms stayed the same. All three outputs passed label validation. Keep routing suggestions under human review and enforce permissions in application code. This lab performs no ticket actions.

**Exercise.** Add a system rule directing display symptoms to Hardware for initial review. Rebuild with `dotnet run --project roles`, then repeat the Python comparison. Check whether both screen cases improve. Keep the expected labels fixed.

**Interview question.** Why can validation pass while classification fails? An allowed label can describe the wrong issue. Testing against labeled cases checks that separate property.

See the [Ollama chat API](https://docs.ollama.com/api/chat) for message roles and response fields.

## Lab
Build a C# classifier with validated JSON and refusal tests.

## Steps
1. Read the relevant official documentation linked in the root roadmap.
2. Design a minimal local implementation with synthetic data.
3. Implement and run the lab.
4. Add positive, negative and failure-path tests.
5. Record setup commands, measured results, limitations and security considerations.

## Definition of done
- Reproducible source code and setup instructions.
- Automated tests and actual results documented.
- No credentials or private data committed.
- Root progress checklist updated.
