using Microsoft.CodeAnalysis;

using Microsoft.CodeAnalysis.MSBuild;

using System.Text.Json;



namespace CallGraphAnalyzer;



internal static class CallGraphRunner

{

    public static async Task GenerateCallGraphAsync(string solutionPath, string outputPath)

    {

        Console.WriteLine($"Loading: {solutionPath}");



        using var workspace = MSBuildWorkspace.Create();

        workspace.RegisterWorkspaceFailedHandler(e =>

            Console.Error.WriteLine($"[WARN] {e.Diagnostic.Message}"));



        Solution solution;

        if (solutionPath.EndsWith(".sln", StringComparison.OrdinalIgnoreCase))

            solution = await workspace.OpenSolutionAsync(solutionPath);

        else

        {

            var project = await workspace.OpenProjectAsync(solutionPath);

            solution = project.Solution;

        }



        var methods = new Dictionary<string, MethodInfo>();

        var externalCalls = new List<ExternalCallInfo>();



        foreach (var project in solution.Projects)

        {

            Console.WriteLine($"  Analysing: {project.Name}");

            var compilation = await project.GetCompilationAsync();

            if (compilation is null) continue;



            foreach (var document in project.Documents)

            {

                if (!document.SupportsSyntaxTree) continue;

                var tree = await document.GetSyntaxTreeAsync();

                var root = await tree!.GetRootAsync();

                var model = compilation.GetSemanticModel(tree);

                var visitor = new CallGraphWalker(model, document.FilePath ?? "");



                visitor.Visit(root);



                foreach (var method in visitor.Methods)

                    methods[method.Key] = method.Value;



                externalCalls.AddRange(visitor.ExternalCalls);

            }

        }



        var output = new

        {

            summary = new

            {

                projects = solution.Projects.Count(),

                methods = methods.Count,

                internal_edges = methods.Values.Sum(m => m.Calls.Count),

                external_calls = externalCalls.Count,

            },

            methods,

            external_calls = externalCalls,

        };



        var json = JsonSerializer.Serialize(output, new JsonSerializerOptions { WriteIndented = true });

        await File.WriteAllTextAsync(outputPath, json);



        Console.WriteLine($"\nDone. Written to: {Path.GetFullPath(outputPath)}");

        Console.WriteLine($"  Methods        : {methods.Count}");

        Console.WriteLine($"  Internal edges : {methods.Values.Sum(m => m.Calls.Count)}");

        Console.WriteLine($"  External calls : {externalCalls.Count}");

    }

}