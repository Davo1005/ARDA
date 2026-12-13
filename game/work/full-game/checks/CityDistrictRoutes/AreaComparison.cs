using System.Security.Cryptography;
using System.Text.Json;

internal static class AreaComparison
{
    internal static async Task Write(string previousPath, string candidatePath, string outputPath)
    {
        var previousBytes = await File.ReadAllBytesAsync(previousPath);
        var candidateBytes = await File.ReadAllBytesAsync(candidatePath);
        using var previousDoc = JsonDocument.Parse(previousBytes);
        using var candidateDoc = JsonDocument.Parse(candidateBytes);
        var previous = previousDoc.RootElement;
        var candidate = candidateDoc.RootElement;
        var city = previous.GetProperty("city").GetString();
        var oldArea = previous.GetProperty("area");
        var newArea = candidate.GetProperty("area");
        var layout = candidate.GetProperty("assetsSha256").GetProperty($"assets/worlds/{city}/district-layout.json");
        if (city != candidate.GetProperty("city").GetString()
            || !JsonElement.DeepEquals(oldArea.GetProperty("spawn"), newArea.GetProperty("spawn"))
            || !JsonElement.DeepEquals(previous.GetProperty("assetsSha256").GetProperty("comparisonProbeLayout"), layout)
            || !JsonElement.DeepEquals(oldArea.GetProperty("radiusMetres"), newArea.GetProperty("radiusMetres"))
            || !JsonElement.DeepEquals(oldArea.GetProperty("gridStepMetres"), newArea.GetProperty("gridStepMetres")))
        {
            throw new InvalidDataException("Area comparison requires the same city, probe coordinates, spawn, radius and grid step.");
        }
        var oldSquareMetres = oldArea.GetProperty("horizontalSquareMetres").GetDouble();
        var newSquareMetres = newArea.GetProperty("horizontalSquareMetres").GetDouble();
        var oldPositions = oldArea.GetProperty("positions").EnumerateArray().ToDictionary(PointKey);
        var newPositions = newArea.GetProperty("positions").EnumerateArray().ToArray();
        if (newPositions.Length != oldPositions.Count || newPositions.Any(p => !oldPositions.ContainsKey(PointKey(p))))
        {
            throw new InvalidDataException("The two area receipts contain different probe positions.");
        }
        var gains = newPositions.Where(p => p.GetProperty("reachable").GetBoolean()
            && !oldPositions[PointKey(p)].GetProperty("reachable").GetBoolean()).ToArray();
        if (newSquareMetres <= oldSquareMetres || gains.Length == 0)
        {
            throw new InvalidDataException("The expanded district added no measured walkable area or no new reachable stops.");
        }
        var result = new { city, previousOrigin = previous.GetProperty("origin"), candidateOrigin = candidate.GetProperty("origin"),
            previousReceiptSha256 = Convert.ToHexStringLower(SHA256.HashData(previousBytes)),
            candidateReceiptSha256 = Convert.ToHexStringLower(SHA256.HashData(candidateBytes)),
            previousRevision = previous.GetProperty("revision"), candidateRevision = candidate.GetProperty("revision"), layoutSha256 = layout,
            radiusMetres = newArea.GetProperty("radiusMetres"), gridStepMetres = newArea.GetProperty("gridStepMetres"),
            oldSquareMetres, newSquareMetres, addedSquareMetres = newSquareMetres - oldSquareMetres, newlyReachable = gains };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(outputPath))!);
        await File.WriteAllTextAsync(outputPath, JsonSerializer.Serialize(result, new JsonSerializerOptions { WriteIndented = true }));
        Console.WriteLine($"PASS {city} reachable area {oldSquareMetres} -> {newSquareMetres} m² ({outputPath})");
    }

    private static (string?, double, double) PointKey(JsonElement p) =>
        (p.GetProperty("name").GetString(), p.GetProperty("x").GetDouble(), p.GetProperty("z").GetDouble());
}
