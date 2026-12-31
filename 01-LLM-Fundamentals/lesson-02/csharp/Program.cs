using Microsoft.ML.Tokenizers;
using System.Text.Json;

var tokenizer = TiktokenTokenizer.CreateForEncoding("cl100k_base");
string[] samples = ["hello world", "hello world!", " hello world", "hello  world", "Ticket DEMO-42 is closed.", "Café ☕", ""];
if (args.Contains("--test"))
{
    int passed = 0;
    void Check(bool condition, string name)
    {
        if (!condition) throw new Exception($"FAIL: {name}");
        passed++;
    }
    Check(tokenizer.EncodeToIds("hello world").SequenceEqual(new[] { 15339, 1917 }), "known token IDs");
    foreach (string sample in samples)
        Check(tokenizer.Decode(tokenizer.EncodeToIds(sample)) == sample, $"round trip: {sample}");
    Check(tokenizer.EncodeToIds("").Count == 0, "empty input");
    Check(!tokenizer.EncodeToIds("hello world").SequenceEqual(tokenizer.EncodeToIds("hello  world")), "spacing changes encoding");
    try
    {
        TiktokenTokenizer.CreateForEncoding("not_a_real_encoding");
        throw new Exception("FAIL: unsupported encoding accepted");
    }
    catch (ArgumentException) { passed++; }
    Console.WriteLine($"PASS: {passed} checks");
    return;
}
foreach (string sample in samples)
{
    var ids = tokenizer.EncodeToIds(sample);
    Console.WriteLine(JsonSerializer.Serialize(new { text = sample, ids, count = ids.Count, decoded = tokenizer.Decode(ids) }));
}
