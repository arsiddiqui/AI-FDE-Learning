using System.Globalization;

// Synthetic observations after the context "The ticket is".
var counts = new Dictionary<string, int> { ["open"] = 6, ["closed"] = 3, ["pending"] = 1 };
if (args.Contains("--test"))
{
    Check(Math.Abs(Distribution(counts)["open"] - 0.6) < 1e-12, "known probability");
    Check(Math.Abs(Distribution(counts).Values.Sum() - 1) < 1e-12, "normalized distribution");
    Check(Choose(counts) == "open", "greedy selection");
    Check(Choose(new() { ["open"] = 1, ["closed"] = 9 }) == "closed", "changed observations");
    Reject(new());
    Reject(new() { ["open"] = 0 });
    Reject(new() { ["open"] = -1 });
    Console.WriteLine("PASS: 7 checks");
    return;
}
foreach (var (token, probability) in Distribution(counts))
    Console.WriteLine($"{token}: {probability.ToString("F2", CultureInfo.InvariantCulture)}");
Console.WriteLine($"Greedy next token: {Choose(counts)}");

static Dictionary<string, double> Distribution(Dictionary<string, int> counts)
{
    if (counts.Count == 0 || counts.Values.Any(n => n <= 0))
        throw new ArgumentException("Provide at least one candidate with positive counts.");
    double total = counts.Values.Sum(n => (double)n);
    return counts.ToDictionary(pair => pair.Key, pair => pair.Value / total);
}
static string Choose(Dictionary<string, int> counts) =>
    Distribution(counts).OrderByDescending(pair => pair.Value)
        .ThenBy(pair => pair.Key, StringComparer.Ordinal).First().Key;
static void Check(bool condition, string name)
{
    if (!condition) throw new Exception($"FAIL: {name}");
}
static void Reject(Dictionary<string, int> counts)
{
    try { Distribution(counts); }
    catch (ArgumentException) { return; }
    throw new Exception("FAIL: invalid counts accepted");
}
