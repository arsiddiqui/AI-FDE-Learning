# Lesson 04 — Local inference and latency

The prompt supplies two synthetic ticket statuses. The model uses that context to generate an answer one token at a time. Changing a fact in the prompt changes the evidence available for this request. The model weights stay fixed.

```mermaid
flowchart LR
 A[Synthetic facts and question] --> B[C# or Python client]
 B --> C[Ollama on loopback]
 C --> D[Qwen3]
 D --> E[Answer and server metrics]
 E --> F[Check against facts and measure elapsed time]
```

Temperature zero favors the most likely next token. At 0.8, sampling gives alternatives more opportunity. A seed controls the random sequence. A strongly favored answer may still win every time. Check factual accuracy separately.

## Reproduce on Windows x64

Use the [Lesson 01 software setup](../lesson-01/README.md) for .NET SDK 10.0.116 and Python 3.13.7. Both clients use standard libraries. Run commands individually in PowerShell.

```powershell
Set-Location C:\myWork\AI-FDE-Learning\01-LLM-Fundamentals
Invoke-RestMethod http://127.0.0.1:11434/api/version
```

If the lab server already reports 0.40.26 with the model installed, skip setup. If the connection is refused, use the following steps. The setup script checks the portable archive SHA-256. The runtime archive and model require about 2.34 GB of downloads on first setup, plus extraction space. Wait for the version check to succeed before pulling.

```powershell
.\lesson-04\setup-local.ps1
.\lesson-04\start-local.ps1
Invoke-RestMethod http://127.0.0.1:11434/api/version
$env:OLLAMA_HOST = '127.0.0.1:11434'
.\.local\ollama\ollama.exe pull qwen3:0.6b-q4_K_M
```

Run the offline tests and then the live clients. The Python run replaces the local results.json, so copy it first to retain the original benchmark.

```powershell
dotnet run --project lesson-04/csharp -- --test
py -3.13 -m unittest discover -s lesson-04/python -v
Copy-Item lesson-04/results.json .local/original-results.json
py -3.13 lesson-04/python/local_lab.py
dotnet run --project lesson-04/csharp
```

Read [C# Generate](csharp/Program.cs) first. It posts one request, checks the HTTP status and validates the response. [Python generate and main](python/local_lab.py) repeat the request and measure elapsed time. Python checks the runtime and [model digest](model-lock.json) first. If the tag changes, investigate the mismatch before comparing results. Both clients disable proxies and redirects. The context setting is 2,048 with at most 64 generated tokens and thinking disabled. Use Ollama's reported counts for Qwen3. Lesson 03 uses a different vocabulary.

## Measured December 30, 2026

| Run | Wall time | Result |
|---|---:|---|
| Python warm-up | 2.08 s | Excluded from medians |
| Temperature 0, seeds 42–44 | 0.269 s median | 3 correct |
| Temperature 0.8, seeds 42–44 | 0.303 s median | 3 correct |
| C# single request | 0.272 s | 57 prompt tokens, 12 generated |

All six measured Python responses and the C# response said “The status of DEMO-42 is closed.” Inspect [Python measurements](results.json) and [C# response](csharp-result.json). The runtime reported zero VRAM usage. The C# request reused 56 cached prompt tokens. Loading, caching, system load and fixed run order can affect timing. Three samples per setting on one question cannot establish general speed or accuracy.

Wall time covers the client request through the completed response. Generation throughput divides generated tokens by evaluation seconds. Ollama reports durations in nanoseconds, so Python multiplies the count by one billion before dividing by eval_duration.

Five C# checks and six [Python test methods](python/test_local_lab.py) passed. They cover valid and incomplete responses, HTTP errors, malformed JSON in C#, timeouts in Python and zero-duration handling. The live runs separately verified connectivity. Ollama was initially absent. Portable setup resolved that blocker.

## Practice and interview review

Change DEMO-42 to open in the C# prompt only. Predict the result, run C# again and check it against the changed fact. Restore the original prompt for comparisons. In Python, compare the warm-up load_duration with a measured run.

**Why separate warm-up?** Loading weights and initializing the runtime can add time that later requests avoid.

**Does temperature zero guarantee truth?** No. A likely continuation can still contradict the evidence.

**How would you use this in support?** Retrieve authorized facts in application code, then draft a reply for review. Use synthetic data here. Keep the service bound to loopback. Saved responses include recoverable token IDs. Never execute generated instructions or let the model authorize access.

To stop only the server started by this lab, verify its executable before stopping it.

```powershell
$labProcess = Get-Process -Id (Get-Content .local/server.pid)
if ($labProcess.Path -eq (Resolve-Path .local/ollama/ollama.exe).Path) { Stop-Process -InputObject $labProcess }
```

See [Ollama Windows setup](https://docs.ollama.com/windows), [generation API](https://docs.ollama.com/api/generate) and [Qwen3 model](https://ollama.com/library/qwen3:0.6b-q4_K_M).

## Final Module 01 checkpoint

1. With capacity 20, input 16 and reserve 6, how much input must you remove if the reserve stays fixed?
2. Why could both temperatures produce the same answer?
3. Why measure the first request separately?
