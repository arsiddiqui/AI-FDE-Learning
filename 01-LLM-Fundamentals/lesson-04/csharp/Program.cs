using System.Diagnostics;
using System.Net;
using System.Net.Http.Json;
using System.Text.Json;

const string model = "qwen3:0.6b-q4_K_M";
const string prompt = "Use only these synthetic facts: Ticket DEMO-42 is closed. Ticket DEMO-43 is open. What is the status of DEMO-42? Reply in one short sentence.";
if (args.Contains("--test"))
{
    int count = 0;
    foreach (var test in new[] {
        (HttpStatusCode.OK, "{\"done\":true,\"response\":\"Closed.\"}", true),
        (HttpStatusCode.NotFound, "{}", false),
        (HttpStatusCode.OK, "invalid json", false),
        (HttpStatusCode.OK, "{\"done\":false,\"response\":\"partial\"}", false),
        (HttpStatusCode.OK, "{\"done\":true}", false) })
    {
        using var fake = new HttpClient(new FakeHandler(test.Item1, test.Item2));
        bool success;
        try { await Generate(fake); success = true; }
        catch (Exception ex) when (ex is HttpRequestException or JsonException or InvalidDataException) { success = false; }
        if (success != test.Item3) throw new Exception("Test failed");
        count++;
    }
    Console.WriteLine($"PASS: {count} checks");
    return;
}
try
{
    using var http = new HttpClient(new HttpClientHandler { UseProxy = false, AllowAutoRedirect = false }) { Timeout = TimeSpan.FromMinutes(3) };
    var watch = Stopwatch.StartNew();
    var response = await Generate(http);
    Console.WriteLine(JsonSerializer.Serialize(new { client = "csharp", model, prompt, temperature = 0, seed = 42, wall_seconds = watch.Elapsed.TotalSeconds, response }));
}
catch (Exception ex) when (ex is HttpRequestException or TaskCanceledException or JsonException or InvalidDataException)
{
    Console.Error.WriteLine($"Local inference failed: {ex.Message}. Check the loopback server and downloaded model.");
    Environment.ExitCode = 1;
}

static async Task<JsonElement> Generate(HttpClient http)
{
    using var response = await http.PostAsJsonAsync("http://127.0.0.1:11434/api/generate", new {
        model, prompt, stream = false, think = false, keep_alive = "5m",
        options = new { temperature = 0, seed = 42, num_ctx = 2048, num_predict = 64 }
    });
    response.EnsureSuccessStatusCode();
    using var document = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
    var root = document.RootElement;
    if (root.ValueKind != JsonValueKind.Object || !root.TryGetProperty("done", out var done) || done.ValueKind != JsonValueKind.True ||
        !root.TryGetProperty("response", out var text) || text.ValueKind != JsonValueKind.String)
        throw new InvalidDataException("Expected a complete response with string text");
    return root.Clone();
}

sealed class FakeHandler(HttpStatusCode status, string body) : HttpMessageHandler
{
    protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken) =>
        Task.FromResult(new HttpResponseMessage(status) { Content = new StringContent(body) });
}
