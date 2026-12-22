<!-- OUTPUT TEMPLATE for <solution-name>.architecture.md Usage: the Architecture Generator agent copies this structure exactly. - Replace every <angle-bracket> value with verified content. - Delete these HTML comments in the final document. - Never delete a section. If it cannot be filled, keep the header and write: [TODO: requires manual code review — no verifiable source found] - Every factual claim must cite a file path relative to the solution root. -->
Architecture: <SolutionName>
Field	Value
Solution	<SolutionName>
SLN Path	<sln_path>
Generated	<YYYY-MM-DD>
SOP Version	v2.0
Status	DRAFT — pending RE/SA verification
Reviewer	[TODO: Architect/Tech Lead name]

⚠️ DRAFT NOTICE: This document was generated during Phase 0 Day-Zero inventory. All [TODO] and [NOT FOUND] markers must be resolved before this document is used as a grounding anchor for Phase 2 use-case analysis.

<!-- Include the duplicate warning below ONLY if the solution name appears more than once in the specs JSON -->

⚠️ WARNING: This solution name has duplicate entries in the project specs file. Confirm with the repo team whether these are distinct solution files or stale entries before treating this architecture.md as authoritative.

1. Solution Overview

<3–5 sentences covering:

Domain owned within the OMS platform (cite the project/namespace that shows it).
Architectural style, with the decision-tree result and the evidence (project layout, MediatR, Fody, etc.).
Primary communication mechanisms, each tied to a NuGet package or config key.>

Architectural style determination

Check	Result	Evidence
MediatR present in Application/Query	Yes / No / [TODO: verify]	<csproj path>
Separate Query project	Yes / No	<project id>
API + Application + Infrastructure + Core layout	Yes / No	<project ids>
MethodBoundaryAspect.Fody present	Yes / No	<csproj path>
HTTP-only communication	Yes / No	<package or config>

Style: <Clean Architecture / CQRS / Mediator / AOP / Synchronous API or WCF / BizTalk / Other>

2. Component Breakdown
<!-- Repeat the block below for EVERY project in the project table. For BizTalk solutions, adapt per the skill. -->
<ProjectId>

2a. Architectural Role <Layer name> — <one-line reason> (source: <csproj path>, SDK <SDK>)

2b. Responsibility Boundary

Folder	Responsibility	Path
/Controllers	HTTP route handlers	<path>
/Handlers	Application use-case handlers	[NOT FOUND]

2c. Key Public Contracts

Interface / Abstract Class	File Path
<IName>	<path>

<If none: [TODO: no public interfaces found — verify manually]>

3. Internal Interaction Map

<Project-to-project edges only (solid edges). No NuGet packages. Label the direction.>

references
()
()
4. External System Interactions
System	Direction	Detected Via	Projects Involved	Verified Queue / Endpoint / Connection String
SQL Server	Outbound	System.Data.SqlClient (<csproj path>)	<ProjectId>	<config key and file> or [TODO: read config file to confirm]
read/write
SQL Server
5. Data Flow and Control Flow

Primary flow: <name of the flow> Entry point: <Controller/ServiceHost>.<Method> (<file path>)

<SQL Server / MSMQ / Event Hubs / Pub/Sub>
<real class>
[<role>]
<real class>
[<role>]
<real class>
[<role>]
<caller>
<SQL Server / MSMQ / Event Hubs / Pub/Sub>
<real class>
[<role>]
<real class>
[<role>]
<real class>
[<role>]
<caller>
[TODO: verify call chain here]
<verified method or message>
<verified method>
<verified method>
<SqlCommand / Send / Publish>
Result
Return
Response
Response / ACK
<!-- BizTalk solutions: omit this diagram and write "Not applicable — BizTalk runtime. See Section 7." -->
6. Key Services and Integration Points
Class / Interface	Project	File Path	Role	Calls Into
<Name>	<ProjectId>	<path>	<role>	<target>
<Name>	<ProjectId>	—	—	[NOT FOUND — manual verification required]
7. Dependency Injection Registration

Entry point file(s) read: <Program.cs / Startup.cs / *Extensions.cs paths>

Interface	Implementation	Lifetime	Registered In
<IName>	<Impl>	Singleton / Scoped / Transient	<path>:<line>

<If not found: [TODO: DI registration file not found — verify project entry point]>

AOP: <Include only if MethodBoundaryAspect.Fody is present>

AOP is active via Fody weaving. Cross-cutting behaviors may be applied at method boundaries without explicit DI registration. [TODO: list woven aspects found in <project folder>]

<!-- BizTalk solutions: replace this section with: orchestration schemas (.xsd) and maps (.btm), send/receive port binding patterns, pipeline components via Costco.BizTalk.System.Components. -->
8. Architecture Decision Notes
Indicator	Present?	Evidence / Note
Nullable reference types	Per project: <ProjectId> = <value from csproj>	<csproj path>
CQRS / MediatR	Yes / No	[TODO: list handler files found]
Functional (CSharpFunctionalExtensions)	Yes / No	[TODO: verify usage in Domain project]
BizTalk	Yes / No	<assembly reference or .btproj>
Enterprise Library	Yes / No	<config file path>
MSMQ	Yes / No	[TODO: list queue names found in config]
Test projects	Yes / No	<ProjectId> — framework: <xUnit / NUnit / MSTest>
Duplicate solution entry	Yes / No	<count in specs JSON>
Verification Checklist
<!-- List EVERY [TODO: ...] and [NOT FOUND ...] marker in the document, grouped by section. -->
Section 1
 <marker text> — <what to check>
Section 2
 <marker text>
Section 3
 <marker text>
Section 4
 <marker text>
Section 5
 <marker text>
Section 6
 <marker text>
Section 7
 <marker text>
Section 8
 <marker text>

Totals: <N> TODO markers, <M> NOT FOUND markers