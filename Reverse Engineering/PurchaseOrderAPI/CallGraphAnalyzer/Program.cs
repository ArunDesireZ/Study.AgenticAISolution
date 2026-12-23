
using Microsoft.Build.Locator;
using CallGraphAnalyzer;

MSBuildLocator.RegisterDefaults();

if (args.Length == 0)
{
    Console.Error.WriteLine("Usage: CallGraphAnalyzer <path-to-.sln-or-.csproj-or-.json> [output.json|output-directory]");
    return 1;
}

var inputPath = args[0];
var outputArg = args.Length > 1 ? args[1] : null;

if (inputPath.EndsWith(".json", StringComparison.OrdinalIgnoreCase))
{
    var solutionPaths = SpecsJsonLoader.LoadSolutionPaths(inputPath);
    if (solutionPaths.Count == 0)
    {
        Console.Error.WriteLine($"No sln_path entries found in: {Path.GetFullPath(inputPath)}");
        return 1;
    }

    var failures = 0;
    foreach (var solutionPath in solutionPaths)
    {
        Console.WriteLine($"\nProcessing: {solutionPath}");
        if (!File.Exists(solutionPath))
        {
            Console.Error.WriteLine($"[WARN] Solution not found: {solutionPath}");
            failures++;
            continue;
        }

        var batchOutputPath = OutputPathResolver.BuildBatchOutputPath(solutionPath, outputArg);
        try
        {
            await CallGraphRunner.GenerateCallGraphAsync(solutionPath, batchOutputPath);
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"[ERROR] Failed for {solutionPath}: {ex.Message}");
            failures++;
        }
    }

    Console.WriteLine($"\nBatch complete. Total: {solutionPaths.Count}, Succeeded: {solutionPaths.Count - failures}, Failed: {failures}");
    return failures == 0 ? 0 : 2;
}

var outputPath = outputArg ?? OutputPathResolver.BuildDefaultOutputPath(inputPath);
await CallGraphRunner.GenerateCallGraphAsync(inputPath, outputPath);
return 0;

