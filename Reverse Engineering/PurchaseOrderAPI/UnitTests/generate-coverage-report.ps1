# Clean previous results
$testResultsDir = "TestResults"
if (Test-Path $testResultsDir) { Remove-Item $testResultsDir -Recurse -Force }

$runSettingsFile = Join-Path (Get-Location) "UnitTests/coverlet.runsettings"
if (-not (Test-Path $runSettingsFile)) { Write-Warning "RunSettings file not found: $runSettingsFile" }

Write-Host "Running tests with coverage collection..."
$resultsDirFull = Join-Path (Get-Location) $testResultsDir

# Invoke dotnet test with proper quoting
& dotnet test "UnitTests/UnitTests.csproj" --settings "$runSettingsFile" --collect:"XPlat Code Coverage" --results-directory "$resultsDirFull" --logger "trx;LogFileName=TestRun.trx"

# Locate trx for test summary
$trxFile = Get-ChildItem -Path $testResultsDir -Filter "*.trx" -Recurse | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$testSummaryPath = Join-Path $testResultsDir 'TestSummary.json'
$testSummaryTxtPath = Join-Path $testResultsDir 'TestSummary.txt'
$testSummaryHtmlPath = Join-Path (Get-Location) 'UnitTests/TestSummary.html'

function Write-TestSummary {
    param($trx,$jsonPath,$txtPath,$htmlPath)
    try {
        [xml]$doc = Get-Content $trx.FullName
        $resultNode = $doc.TestRun.ResultSummary
        $counters = $resultNode.Counters
        $unitResults = $doc.TestRun.Results.UnitTestResult
        $obj = [ordered]@{
            Total = [int]$counters.total
            Executed = [int]$counters.executed
            Passed = [int]$counters.passed
            Failed = [int]$counters.failed
            Error  = [int]$counters.error
            Timeout = [int]$counters.timeout
            Inconclusive = [int]$counters.inconclusive
            Aborted = [int]$counters.aborted
            NotRunnable = [int]$counters.notRunnable
            NotExecuted = [int]$counters.notExecuted
            Disconnected = [int]$counters.disconnected
            Warning = [int]$counters.warning
            Completed = [int]$counters.completed
            StartTime = $doc.TestRun.Times.start
            EndTime = $doc.TestRun.Times.finish
            DurationSeconds = ([DateTime]$doc.TestRun.Times.finish - [DateTime]$doc.TestRun.Times.start).TotalSeconds
            PassRate = if ([int]$counters.executed -eq 0) { 0 } else { ([int]$counters.passed / [int]$counters.executed) * 100 }
        }
        ($obj | ConvertTo-Json -Depth 4) | Set-Content $jsonPath
        $lines = @(
            "Test Summary","============","Total: $($obj.Total)","Executed: $($obj.Executed)","Passed: $($obj.Passed)","Failed: $($obj.Failed)","Errors: $($obj.Error)","Warnings: $($obj.Warning)","Pass Rate (%): $([System.Math]::Round($obj.PassRate,2))","Duration (s): $([System.Math]::Round($obj.DurationSeconds,2))"
        )
        $lines | Set-Content $txtPath

        $rows = foreach ($r in $unitResults) {
            $dur = if ($r.duration) { [string]$r.duration } else { '' }
            "<tr><td>$($r.testName)</td><td>$($r.outcome)</td><td>$dur</td></tr>"
        }
        $html = @"
<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'/><title>Test Summary</title><style>body{font-family:Segoe UI,Arial,sans-serif;margin:20px;}table{border-collapse:collapse;margin-bottom:20px;}th,td{padding:6px 10px;border:1px solid #ccc;}th{background:#f0f0f0;} .pass{color:#2e7d32;font-weight:bold;} .fail{color:#c62828;font-weight:bold;} .outcome-Passed{background:#e8f5e9;} .outcome-Failed{background:#ffebee;} </style></head><body><h1>Test Summary</h1><table><tr><th>Total</th><td>$($obj.Total)</td></tr><tr><th>Executed</th><td>$($obj.Executed)</td></tr><tr><th>Passed</th><td class='pass'>$($obj.Passed)</td></tr><tr><th>Failed</th><td class='fail'>$($obj.Failed)</td></tr><tr><th>Errors</th><td>$($obj.Error)</td></tr><tr><th>Warnings</th><td>$($obj.Warning)</td></tr><tr><th>Pass Rate (%)</th><td>$([System.Math]::Round($obj.PassRate,2))</td></tr><tr><th>Duration (s)</th><td>$([System.Math]::Round($obj.DurationSeconds,2))</td></tr><tr><th>Start</th><td>$($obj.StartTime)</td></tr><tr><th>End</th><td>$($obj.EndTime)</td></tr></table><h2>Tests</h2><table><tr><th>Test Name</th><th>Outcome</th><th>Duration</th></tr>$([string]::Join('', $rows))</table></body></html>
"@
        $html | Out-File -FilePath $htmlPath -Encoding utf8
        Write-Host "Test summary written to: $jsonPath, $txtPath and $htmlPath"
    } catch { Write-Warning "Failed to parse test results: $_" }
}
if ($trxFile) { Write-TestSummary -trx $trxFile -jsonPath $testSummaryPath -txtPath $testSummaryTxtPath -htmlPath $testSummaryHtmlPath }

# Coverage
$coverageFile = Get-ChildItem -Path $testResultsDir -Filter "coverage.cobertura.xml" -Recurse | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($coverageFile) {
    Write-Host "Coverage file found: $($coverageFile.FullName)"
    $nugetCache = Join-Path $env:USERPROFILE ".nuget\packages"
    $reportGenRoot = Join-Path $nugetCache "reportgenerator"
    $reportGenDll = Get-ChildItem -Path $reportGenRoot -Filter "ReportGenerator.dll" -Recurse -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
    if (-not $reportGenDll) { Write-Host "ReportGenerator not found; installing global tool..."; dotnet tool install --global dotnet-reportgenerator-globaltool | Out-Null }
    $reportDir = Join-Path $testResultsDir "CoverageReport"
    New-Item -ItemType Directory -Force -Path $reportDir | Out-Null
    Write-Host "Generating coverage report..."
    $assemblyFilter = "+Costco.NationalApp.PurchaseOrder.Api;+Costco.NationalApp.PurchaseOrder.Application;+Costco.NationalApp.PurchaseOrder.Domain;+Costco.NationalApp.PurchaseOrder.Infrastructure"
    if ($reportGenDll) {
        dotnet exec $reportGenDll.FullName -reports:"$($coverageFile.FullName)" -targetdir:"$reportDir" -reporttypes:"Html;JsonSummary;Cobertura" -assemblyfilters:"$assemblyFilter" -classfilters:"-*.Program;-*.Startup" -verbosity:Info -title:"Purchase Order Component Coverage Report"
    } else {
        reportgenerator -reports:"$($coverageFile.FullName)" -targetdir:"$reportDir" -reporttypes:"Html;JsonSummary;Cobertura" -assemblyfilters:"$assemblyFilter" -classfilters:"-*.Program;-*.Startup" -verbosity:Info -title:"Purchase Order Component Coverage Report"
    }
    $summaryPath = Join-Path $reportDir "Summary.json"
    $coverageSummaryTxt = Join-Path $reportDir "CoverageSummary.txt"
    $coverageSummaryHtml = Join-Path (Get-Location) 'UnitTests/CoverageSummary.html'
    if (Test-Path $summaryPath) {
        $jsonSummary = Get-Content -Path $summaryPath | ConvertFrom-Json
        # Flexible extraction of numeric values
        function Get-Numeric([object]$val) {
            if ($null -eq $val) { return 0 }
            if ($val -is [double] -or $val -is [int] -or $val -is [float] -or $val -is [decimal]) { return [double]$val }
            $str = $val.ToString()
            if ([double]::TryParse($str,[ref]([double]$n = 0))) { return [double]$str } else { return 0 }
        }
        $line = if ($jsonSummary.PSObject.Properties['coverage']) { Get-Numeric $jsonSummary.coverage } else { if ($jsonSummary.assemblies) { Get-Numeric $jsonSummary.assemblies[0].coverage } else { 0 } }
        $branch = if ($jsonSummary.PSObject.Properties['branchcoverage']) { Get-Numeric $jsonSummary.branchcoverage } else { if ($jsonSummary.assemblies) { Get-Numeric $jsonSummary.assemblies[0].branchcoverage } else { 0 } }
        $method = if ($jsonSummary.PSObject.Properties['methodcoverage']) { Get-Numeric $jsonSummary.methodcoverage } else { if ($jsonSummary.assemblies) { Get-Numeric $jsonSummary.assemblies[0].methodcoverage } else { 0 } }
        $assemblies = $jsonSummary.assemblies
        $content = @("Coverage Summary","==============","Line: $([System.Math]::Round($line,2))%","Branch: $([System.Math]::Round($branch,2))%","Method: $([System.Math]::Round($method,2))%")
        $content | Set-Content $coverageSummaryTxt
        $assemblyRows = ""
        if ($assemblies) {
            foreach ($a in $assemblies) {
                $an = $a.name
                $ac = [System.Math]::Round((Get-Numeric $a.coverage),2)
                $ab = [System.Math]::Round((Get-Numeric $a.branchcoverage),2)
                $am = [System.Math]::Round((Get-Numeric $a.methodcoverage),2)
                $assemblyRows += "<tr><td>$an</td><td>$ac%</td><td>$ab%</td><td>$am%</td></tr>"
            }
        }
        $covHtml = @"
<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'/><title>Component Coverage Summary</title><style>body{font-family:Segoe UI,Arial,sans-serif;margin:20px;}table{border-collapse:collapse;margin-bottom:20px;}th,td{padding:6px 10px;border:1px solid #ccc;}th{background:#f0f0f0;} .pct{font-weight:bold;} </style></head><body><h1>Component Coverage Summary</h1><table><tr><th>Line Coverage</th><td class='pct'>$([System.Math]::Round($line,2))%</td></tr><tr><th>Branch Coverage</th><td class='pct'>$([System.Math]::Round($branch,2))%</td></tr><tr><th>Method Coverage</th><td class='pct'>$([System.Math]::Round($method,2))%</td></tr></table><h2>Assemblies</h2><table><tr><th>Name</th><th>Line %</th><th>Branch %</th><th>Method %</th></tr>$assemblyRows</table><p>Detailed HTML report folder: <code>$reportDir</code></p></body></html>
"@
        $covHtml | Out-File -FilePath $coverageSummaryHtml -Encoding utf8
        Write-Host "Coverage summary written to: $coverageSummaryTxt and $coverageSummaryHtml"
    } else { Write-Warning "Summary.json not found after report generation." }
} else { Write-Error "No coverage file found in $testResultsDir"; exit 1 }