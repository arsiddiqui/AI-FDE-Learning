# Lesson 02: Inspect a real tokenizer

**Status:** Core learner checkpoint completed December 30, 2026. Learner supplied C# `PASS: 11 checks` and all five Python test methods marked `ok`; the final Python summary line was not included. Learner explained token-ID reversibility/privacy and correctly solved the context-budget question. Extension exercises and learner cross-language comparison remain unconfirmed. This is still Module 01.

## Understand first

Lesson 01 assigned probabilities to toy tokens. This lesson examines the earlier step: how text becomes token IDs. A tokenizer uses a vocabulary and deterministic rules to encode text. It does not predict the answer or consult a ticket system.

We use the named encoding `cl100k_base` in both languages. An encoding defines the vocabulary and splitting rules; an ID only makes sense within that encoding. Never assume these IDs or counts apply to every model.

This encoding uses byte-pair encoding (BPE). At a high level, BPE builds larger units by merging pairs according to learned merge ranks. At inference time those ranks are fixed; the tokenizer does not learn a new vocabulary from your prompt. Common text fragments can become single tokens while other fragments require several. The actual pipeline also applies text-splitting rules before byte-level merges.

```mermaid
flowchart LR
    A[Synthetic text] --> B[Fixed cl100k_base tokenizer]
    B --> C[Token IDs]
    C --> D[Count IDs]
    C --> E[Decode complete sequence]
    E --> F[Compare with original text]
```

Both programs load one tokenizer and reuse it. C# loads vocabulary data from a NuGet package; Python downloads and caches its vocabulary on first use. Encoding the sample text happens locally. No inference API, account, API key, GPU, database, or model download is needed.

Important distinction: these are raw-text counts. A chat request can add role markers, templates, tools, and other overhead. Counting only a user's sentence is not enough to budget an entire chat request.

## Setup in Windows PowerShell

Use the existing .NET SDK 10.0.116 and Python 3.13.7 baseline from [Lesson 01 setup](../lesson-01/README.md#3-software-and-powershell-setup). The module's `global.json` selects that SDK. Check versions before installing anything else:

```powershell
Set-Location C:\myWork\AI-FDE-Learning\01-LLM-Fundamentals
dotnet --version
py -3.13 --version
```

The following setup commands require internet access for public packages and the initial vocabulary fetch. The virtual environment is already created in the instructor workspace; create it only if missing. Calling its executable directly avoids PowerShell activation-policy changes.

```powershell
if (-not (Test-Path lesson-02/.venv/Scripts/python.exe)) {
    py -3.13 -m venv lesson-02/.venv
}
.\lesson-02\.venv\Scripts\python.exe -m pip install -r lesson-02/python/requirements.lock.txt
dotnet restore lesson-02/csharp --locked-mode
$env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) 'lesson-02/.cache'
```

The C# project pins Microsoft.ML.Tokenizers and its Cl100kBase data package to 2.0.0, plus Microsoft.Bcl.Memory 9.0.14. `packages.lock.json` records resolved dependencies. Python pins tiktoken 0.12.0; `requirements.lock.txt` records every resolved Python dependency from the successful environment. `requirements.txt` declares the direct dependency; use the lock file for reproduction. These pins document the tested environment, not a claim that they are the newest releases.

## Read the code before running

Complete examples: [C#](csharp/Program.cs), [project and dependencies](csharp/TokenLab.csproj), [Python](python/token_lab.py), [Python tests](python/test_token_lab.py), and [cross-language comparison](python/compare_outputs.py).

Follow these operations in order:

1. `CreateForEncoding` / `get_encoding` loads the named vocabulary and rules. This is setup, not model inference.
2. `EncodeToIds` / `encode` produces a sequence of integer IDs. The integers identify tokens, not their probabilities or importance.
3. `Count` / `len` counts tokens, not words or characters.
4. `Decode` / `decode` reconstructs the text from the complete sequence.
5. JSON serialization makes empty strings and whitespace visible. Differences in JSON escaping between C# and Python do not imply different text.

Do not assume decoding each token separately always gives a complete character. Byte-level tokens can split Unicode characters. Decode the full sequence for a reliable round trip. This exercise uses valid text and ordinary tokens; special-token handling is a separate configuration topic.

## Run the experiment

Predict which samples have the same token count before running:

```powershell
dotnet run --project lesson-02/csharp --no-restore
.\lesson-02\.venv\Scripts\python.exe lesson-02/python/token_lab.py
```

Both programs print seven JSON records. First expected record (formatting may differ):

```json
{"text":"hello world","ids":[15339,1917],"count":2,"decoded":"hello world"}
```

Actual measured results for the pinned encoding:

| Input text (JSON string) | Token IDs | Count |
|---|---|---:|
| `"hello world"` | 15339, 1917 | 2 |
| `"hello world!"` | 15339, 1917, 0 | 3 |
| `" hello world"` | 24748, 1917 | 2 |
| `"hello  world"` | 15339, 220, 1917 | 3 |
| `"Ticket DEMO-42 is closed."` | 35158, 51914, 46, 12, 2983, 374, 8036, 13 | 8 |
| `"Café ☕"` | 34, 2642, 978, 26182, 243 | 5 |
| `""` | empty sequence | 0 |

Notice that a leading space changes the first ID without changing the count. The second space between words introduces another token in this example. Neither observation is a universal rule about all spaces or all tokenizers.

## Automated checks and reproducible results

```powershell
dotnet run --project lesson-02/csharp --no-restore -- --test
.\lesson-02\.venv\Scripts\python.exe -m unittest discover -s lesson-02/python -v
.\lesson-02\.venv\Scripts\python.exe -m pip check
```

Expected summaries: C# `PASS: 11 checks`; Python `Ran 5 tests` and `OK`; pip `No broken requirements found.` Both implementations test known IDs, round trips over seven samples, empty input, spacing differences, and an unsupported encoding. Counts differ because Python groups the seven round trips as subtests within one test method. An unsupported encoding must raise an error rather than silently substitute another vocabulary.

To regenerate the saved result files and compare parsed records:

```powershell
dotnet run --project lesson-02/csharp --no-build | Set-Content -Encoding utf8 lesson-02/csharp-output.jsonl
.\lesson-02\.venv\Scripts\python.exe lesson-02/python/token_lab.py | Set-Content -Encoding utf8 lesson-02/python-output.jsonl
.\lesson-02\.venv\Scripts\python.exe lesson-02/python/compare_outputs.py
```

Expected: `PASS: all 7 records match across C# and Python`. The checked-in JSONL files contain actual instructor-run outputs, not invented examples. Run a build before using `--no-build`, especially after code edits.

### Actual instructor verification — December 29, 2026

- C# after dependency correction: 11 checks passed, exit code 0.
- Python: 5 test methods passed, including round-trip subtests for seven strings, exit code 0.
- Cross-language comparison: all seven complete records matched, exit code 0.
- Python dependency consistency: no broken requirements; locked NuGet restore passed.
- Initial sandbox downloads failed with socket-access errors. Approved network-enabled package installation and vocabulary download resolved the blocker.
- Initial NuGet restore warned about Microsoft.Bcl.Memory 9.0.4. Pinning patched version 9.0.14 removed that warning; build/tests and locked restore passed afterward. See [the advisory](https://github.com/advisories/GHSA-73j8-2gch-69rq).
- No model inference, answer-quality evaluation, or latency benchmark has been performed in this lesson. Learner execution was pending at preparation time; see the updated status above for subsequent evidence.

## Exercises: predict, run, explain

1. Compare `hello world` with ` hello world`. Explain why equal counts do not mean identical IDs.
2. Add `HELLO WORLD` to both sample lists. Predict whether IDs change, run both programs, and record actual IDs. Do not assume capitalization always increases the count.
3. Add `Ticket DEMO-42\nStatus: closed` in both languages. Explain how the newline appears in JSON and verify the decoded string equals the original.
4. In Python, inspect `encoding.decode_single_token_bytes(token_id)` for each ID in `Café ☕`. Bytes may be partial UTF-8 characters; this is why we decode the whole sequence for text.
5. Budget exercise: the original synthetic ticket sentence uses eight raw-text tokens. If a toy shared capacity is 20 and you reserve six output tokens, how many remain? This intentionally excludes real chat overhead.

The saved comparison expects the original seven records. Restore the original sample lists before regenerating and comparing baseline outputs, or deliberately update the comparison's expected record count for your extension. Keep your observations separate from instructor baseline results.

## Security and enterprise uses

Token IDs are reversible representations, not anonymization or encryption. Handle token logs with the same privacy rules as their source text. Use only synthetic samples here. The first run downloads public packages/vocabulary; it does not submit sample text for inference. Keep the vocabulary cache and virtual environment out of source control.

Token counting does not detect prompt injection, establish authorization, or validate factual claims. Production applications must enforce access control outside the model. Bound input sizes to protect application resources, and use the actual target model's tokenizer and request format for budgeting.

Enterprise uses include sizing retrieved document passages, estimating token-based usage before requests, and diagnosing why two apparently similar prompts consume different budgets. Tokenization alone does not prove the resulting answer will be useful.

## Interview questions and answers

**Why use token counts instead of word counts?** The model consumes tokens; words can span multiple tokens, and whitespace or punctuation changes tokenization.

**Are token IDs portable across models?** Only when the relevant encoding and configuration are compatible. The same number can mean something else in another vocabulary.

**Does tokenization remove sensitive information?** No. Decoding can recover the text.

**Why might decoding one token look broken?** A byte-level token can contain only part of a Unicode character. Decode the complete sequence to recover the original text.

**Does the raw text count equal a full chat request's count?** Not necessarily. Templates, roles, tools, and other request elements can consume tokens too.

## Understanding checkpoint

After running both programs and tests, explain:

1. Why can `hello world` and ` hello world` have equal counts but different IDs?
2. Why should token IDs for a confidential document still be treated as confidential?
3. In the toy budget exercise, how much capacity remains after eight input tokens and six reserved output tokens?

We will review these answers before continuing within Module 01.

## Official references

- [Microsoft tokenizer usage](https://learn.microsoft.com/en-us/dotnet/ai/how-to/use-tokenizers): encoding, counting, decoding, and reusing tokenizer instances.
- [tiktoken 0.12.0](https://pypi.org/project/tiktoken/0.12.0/): pinned package and BPE overview.
- [Cl100kBase vocabulary package](https://www.nuget.org/packages/Microsoft.ML.Tokenizers.Data.Cl100kBase/2.0.0): C# encoding data.
