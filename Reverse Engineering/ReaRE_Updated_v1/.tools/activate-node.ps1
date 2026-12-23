# Activates the portable Node.js runtime bundled in .tools/node for this session's PATH.
# Usage: . .\.tools\activate-node.ps1
$nodeDir = Join-Path $PSScriptRoot "node"
if (Test-Path $nodeDir) {
    $env:PATH = "$nodeDir;$env:PATH"
    Write-Host "Node.js activated: $(& "$nodeDir\node.exe" -v)"
} else {
    Write-Warning "Portable Node.js not found at $nodeDir"
}
