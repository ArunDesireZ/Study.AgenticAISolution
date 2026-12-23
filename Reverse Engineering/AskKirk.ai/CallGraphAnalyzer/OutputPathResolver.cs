namespace CallGraphAnalyzer;

internal static class OutputPathResolver
{
    public static string BuildBatchOutputPath(string solutionPath, string? outputDirectoryArg)
    {
        if (string.IsNullOrWhiteSpace(outputDirectoryArg))
            return BuildDefaultOutputPath(solutionPath);

        var fullDir = Path.GetFullPath(outputDirectoryArg);
        var fileName = $"{Path.GetFileNameWithoutExtension(solutionPath)}.callgraph.json";
        Directory.CreateDirectory(fullDir);
        return Path.Combine(fullDir, fileName);
    }

    public static string BuildDefaultOutputPath(string inputPath)
    {
        var fullInputPath = Path.GetFullPath(inputPath);
        var baseName = Path.GetFileNameWithoutExtension(fullInputPath);
        var fileName = $"{baseName}.callgraph.json";
        var startDir = Path.GetDirectoryName(fullInputPath) ?? Directory.GetCurrentDirectory();
        var outputDir = FindCallGraphsDirectory(startDir) ?? Directory.GetCurrentDirectory();

        Directory.CreateDirectory(outputDir);
        return Path.Combine(outputDir, fileName);
    }

    private static string? FindCallGraphsDirectory(string startDirectory)
    {
        var current = new DirectoryInfo(startDirectory);
        while (current is not null)
        {
            var reAnalysisDir = Path.Combine(current.FullName, "RE-Analysis");
            var callGraphsDir = Path.Combine(reAnalysisDir, "learning-docs", "call-graphs");

            if (Directory.Exists(reAnalysisDir))
                return callGraphsDir;

            current = current.Parent;
        }

        return null;
    }
}

