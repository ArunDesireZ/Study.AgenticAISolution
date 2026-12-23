using Microsoft.CodeAnalysis.CSharp;

using Microsoft.CodeAnalysis.CSharp.Syntax;



namespace CallGraphAnalyzer;



public class CallGraphWalker(SemanticModel model, string filePath) : CSharpSyntaxWalker

{

    public Dictionary<string, MethodInfo> Methods { get; } = new();

    public List<ExternalCallInfo> ExternalCalls { get; } = new();



    private readonly Stack<MethodInfo> _current = new();



    public override void VisitMethodDeclaration(MethodDeclarationSyntax node)

    {

        var symbol = model.GetDeclaredSymbol(node);

        if (symbol is null)

        {

            base.VisitMethodDeclaration(node);

            return;

        }



        var info = Build(symbol, node.GetLocation());

        Methods[info.Key] = info;

        _current.Push(info);

        base.VisitMethodDeclaration(node);

        _current.Pop();

    }



    public override void VisitConstructorDeclaration(ConstructorDeclarationSyntax node)

    {

        var symbol = model.GetDeclaredSymbol(node);

        if (symbol is null)

        {

            base.VisitConstructorDeclaration(node);

            return;

        }



        var info = Build(symbol, node.GetLocation());

        Methods[info.Key] = info;

        _current.Push(info);

        base.VisitConstructorDeclaration(node);

        _current.Pop();

    }



    public override void VisitInvocationExpression(InvocationExpressionSyntax node)

    {

        if (_current.TryPeek(out var caller))

        {

            var symbolInfo = model.GetSymbolInfo(node);

            var callee = (symbolInfo.Symbol ?? symbolInfo.CandidateSymbols.FirstOrDefault()) as IMethodSymbol;



            if (callee is not null)

            {

                var calleeKey = Key(callee);

                var calleeSig = Sig(callee);

                var line = node.GetLocation().GetLineSpan().StartLinePosition.Line + 1;



                // External symbols come from metadata instead of source files.

                if (callee.Locations.All(l => l.IsInMetadata))

                {

                    ExternalCalls.Add(new ExternalCallInfo(

                        caller.Key, caller.Signature, calleeKey, calleeSig, filePath, line));

                    caller.ExternalCalls.Add(new ExternalCallSite(calleeKey, calleeSig, line));

                }

                else if (!caller.Calls.Contains(calleeKey))

                {

                    caller.Calls.Add(calleeKey);

                }

            }

        }



        base.VisitInvocationExpression(node);

    }



    private static MethodInfo Build(IMethodSymbol symbol, Location location)

    {

        var line = location.GetLineSpan().StartLinePosition.Line + 1;

        return new MethodInfo(

            Key(symbol),

            Sig(symbol),

            symbol.ReturnType.ToDisplayString(),

            location.SourceTree?.FilePath ?? "",

            line);

    }



    private static string Key(IMethodSymbol symbol) =>

        symbol.ToDisplayString(SymbolDisplayFormat.FullyQualifiedFormat);



    private static string Sig(IMethodSymbol symbol) =>

        symbol.ToDisplayString(new SymbolDisplayFormat(

            globalNamespaceStyle: SymbolDisplayGlobalNamespaceStyle.Omitted,

            typeQualificationStyle: SymbolDisplayTypeQualificationStyle.NameAndContainingTypesAndNamespaces,

            genericsOptions: SymbolDisplayGenericsOptions.IncludeTypeParameters,

            memberOptions: SymbolDisplayMemberOptions.IncludeParameters

                         | SymbolDisplayMemberOptions.IncludeModifiers

                         | SymbolDisplayMemberOptions.IncludeAccessibility

                         | SymbolDisplayMemberOptions.IncludeType,

            parameterOptions: SymbolDisplayParameterOptions.IncludeType

                            | SymbolDisplayParameterOptions.IncludeName

                            | SymbolDisplayParameterOptions.IncludeDefaultValue,

            miscellaneousOptions: SymbolDisplayMiscellaneousOptions.UseSpecialTypes

        ));

}