using System.Text.Json;

namespace CallGraphAnalyzer;

internal static class SpecsJsonLoader
{
    public static List<string> LoadSolutionPaths(string jsonPath)
    {
        var fullJsonPath = Path.GetFullPath(jsonPath);
        var jsonDir = Path.GetDirectoryName(fullJsonPath) ?? Directory.GetCurrentDirectory();
        using var doc = JsonDocument.Parse(File.ReadAllText(fullJsonPath));

        if (doc.RootElement.ValueKind != JsonValueKind.Array)
            return new List<string>();

        var paths = new List<string>();
        foreach (var entry in doc.RootElement.EnumerateArray())
        {
            if (!entry.TryGetProperty("sln_path", out var slnPathElement))
                continue;

            if (slnPathElement.ValueKind != JsonValueKind.String)
                continue;

            var slnPath = slnPathElement.GetString();
            if (string.IsNullOrWhiteSpace(slnPath))
                continue;

            var normalized = slnPath
              .Replace('\\', Path.DirectorySeparatorChar)
              .Replace('/', Path.DirectorySeparatorChar);

            var resolvedPath = Path.GetFullPath(Path.Combine(jsonDir, normalized));
            paths.Add(resolvedPath);
        }

        return paths
          .Distinct(StringComparer.OrdinalIgnoreCase)
          .ToList();
    }
}