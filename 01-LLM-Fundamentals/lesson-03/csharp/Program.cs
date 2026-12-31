using Microsoft.ML.Tokenizers;
using System.Text.Json;

var tokenizer = TiktokenTokenizer.CreateForEncoding("cl100k_base");
if (args.Contains("--test"))
{
    int checks = 0;
    void Check(bool value) { if (!value) throw new Exception("Test failed"); checks++; }
    Check(Budget(8, 6, 20) == (true, 6));
    Check(Budget(14, 6, 20) == (true, 0));
    Check(Budget(15, 6, 20) == (false, -1));
    Check(Budget(0, 0, 20) == (true, 20));
    Check(Budget(int.MaxValue, int.MaxValue, int.MaxValue).Remaining == -(long)int.MaxValue);
    foreach (var invalid in new[] { (-1, 6, 20), (8, -1, 20), (8, 6, 0) })
    {
        try { Budget(invalid.Item1, invalid.Item2, invalid.Item3); throw new Exception("Accepted invalid budget"); }
        catch (ArgumentOutOfRangeException) { checks++; }
    }
    Check(tokenizer.EncodeToIds("Ticket DEMO-42 is closed.").Count == 8);
    Console.WriteLine($"PASS: {checks} checks");
    return;
}
foreach (string prompt in new[] { "Ticket DEMO-42 is closed.", "Ticket DEMO-42 is closed.\nTicket DEMO-43 is open." })
{
    int input = tokenizer.EncodeToIds(prompt).Count;
    var result = Budget(input, 6, 20);
    Console.WriteLine(JsonSerializer.Serialize(new { prompt, input, reserved = 6, capacity = 20, fits = result.Fits, remaining = result.Remaining }));
}

static (bool Fits, long Remaining) Budget(int input, int reserved, int capacity)
{
    if (input < 0 || reserved < 0 || capacity <= 0) throw new ArgumentOutOfRangeException(nameof(input), "Counts must be nonnegative and capacity positive.");
    long remaining = (long)capacity - input - reserved;
    return (remaining >= 0, remaining);
}
