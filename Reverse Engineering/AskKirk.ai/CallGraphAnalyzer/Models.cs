namespace CallGraphAnalyzer;



public class MethodInfo(string key, string signature, string returnType, string file, int line)

{

    public string Key { get; } = key;

    public string Signature { get; } = signature;

    public string ReturnType { get; } = returnType;

    public string File { get; } = file;

    public int Line { get; } = line;

    public List<string> Calls { get; } = new();

    public List<ExternalCallSite> ExternalCalls { get; } = new();

}



public record ExternalCallSite(string Callee, string Signature, int Line);



public record ExternalCallInfo(

    string Caller,

    string CallerSignature,

    string Callee,

    string CalleeSignature,

    string File,

    int Line

);