param(
    [Parameter(Mandatory = $true)][string]$Dot,
    [ValidateSet('png', 'svg', 'pdf')][string]$Format = 'png',
    [int]$Dpi = 220
)
# Render a Graphviz .dot file next to itself. Finds dot.exe in PATH or the default install folder.
$ErrorActionPreference = 'Stop'
$exe = (Get-Command dot -ErrorAction SilentlyContinue).Source
if (-not $exe) {
    foreach ($p in @("$env:ProgramFiles\Graphviz\bin\dot.exe", "${env:ProgramFiles(x86)}\Graphviz\bin\dot.exe")) {
        if (Test-Path $p) { $exe = $p; break }
    }
}
if (-not $exe) { throw 'Graphviz dot not found. Install: winget install --id Graphviz.Graphviz -e' }
$src = (Resolve-Path $Dot).Path
$out = [System.IO.Path]::ChangeExtension($src, $Format)
$args = @("-T$Format", "-o", $out, $src)
if ($Format -eq 'png') { $args = @("-Gdpi=$Dpi") + $args }
& $exe @args
if ($LASTEXITCODE -ne 0) { throw "dot failed with exit code $LASTEXITCODE" }
Write-Output $out
