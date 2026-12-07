# Export every slide of a PPTX to PNG through PowerPoint (COM), then build a contact sheet.
# Usage: powershell -ExecutionPolicy Bypass -File render.ps1 -Source <deck.pptx> -OutDir <folder> [-Python <python.exe>]
param(
    [Parameter(Mandatory = $true)][string]$Source,
    [Parameter(Mandatory = $true)][string]$OutDir,
    [string]$Python = "D:\Tools\Office-PowerPoint-MCP-Server-main\.venv\Scripts\python.exe"
)
$Source = (Resolve-Path $Source).Path
New-Item -ItemType Directory -Force $OutDir | Out-Null
$OutDir = (Resolve-Path $OutDir).Path
Get-ChildItem $OutDir -Filter 'slide-*.png' -ErrorAction SilentlyContinue | Remove-Item -Force
$app = New-Object -ComObject PowerPoint.Application
try {
    $deck = $app.Presentations.Open($Source, -1, 0, 0)
    foreach ($n in 1..$deck.Slides.Count) {
        $deck.Slides.Item($n).Export((Join-Path $OutDir ("slide-$n.png")), 'PNG', 1280, 720)
    }
    Write-Output "rendered $($deck.Slides.Count)"
    $deck.Close()
} finally {
    # Quit only if no other presentation is open: the user may be working in PowerPoint (closed it once, 2026-12-07).
    if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
$kit = Join-Path $PSScriptRoot 'deck_kit.py'
if (Test-Path $Python) { & $Python $kit sheet $OutDir (Join-Path $OutDir 'sheet.png') 2 }
