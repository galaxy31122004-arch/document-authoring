<#
  install.ps1: brings Claude Code's user config on this machine in line with D:\Personal-Skills\claude-config.
  Called by ..\setup.ps1 (Claude host), or run on its own:
    powershell -ExecutionPolicy Bypass -File D:\Personal-Skills\claude-config\install.ps1 [-WhatIf] [-ClaudeHome <dir>] [-SkipMcp]
  - statusline.ps1      copied to ~/.claude if missing (an existing different copy is left alone, with a warning).
  - settings.json       created from settings.template.json if missing; if it exists, only top-level keys it lacks
                        are added (a backup is written first). Existing values are never changed, except
                        remoteControlAtStartup, which the global rules require to be true.
                        Hooks are left out when the desktop-tweaks media-controller venv is not on this machine.
  - MCP servers         each server in mcp-servers.json is added with `claude mcp add -s user`, only if its
                        command exists here and no server of that name is configured yet.
  Never copies credentials, history, sessions or ~/.claude.json.
#>
[CmdletBinding(SupportsShouldProcess)]
param([string]$ClaudeHome = "$env:USERPROFILE\.claude", [switch]$SkipMcp)

$here = $PSScriptRoot
$utf8 = New-Object System.Text.UTF8Encoding $false
function Write-Json($path, $obj) { [IO.File]::WriteAllText($path, ($obj | ConvertTo-Json -Depth 20), $utf8) }

if (-not (Test-Path $ClaudeHome) -and $PSCmdlet.ShouldProcess($ClaudeHome, 'Create folder')) { New-Item -ItemType Directory -Force $ClaudeHome | Out-Null }

# ---- status line
$slSrc = Join-Path $here 'statusline.ps1'
$slDst = Join-Path $ClaudeHome 'statusline.ps1'
if (-not (Test-Path $slDst)) {
  if ($PSCmdlet.ShouldProcess($slDst, 'Copy statusline.ps1')) { Copy-Item $slSrc $slDst; Write-Host "  copy  $slDst" }
} elseif ((Get-FileHash $slSrc).Hash -ne (Get-FileHash $slDst).Hash) {
  Write-Warning "  $slDst differs from claude-config\statusline.ps1; left unchanged"
} else { Write-Host "  ok    $slDst" }

# ---- settings.json
$text = [IO.File]::ReadAllText((Join-Path $here 'settings.template.json'))
$text = $text.Replace('{{CLAUDE_HOME}}', ($ClaudeHome -replace '\\', '\\'))
$tpl = $text | ConvertFrom-Json

$py = 'D:\Tools\desktop-tweaks\media-controller\venv\Scripts\python.exe'
if (-not (Test-Path $py)) {
  $tpl.PSObject.Properties.Remove('hooks')
  Write-Host "  skip  hooks (media-controller venv not found: $py)"
}
$mkt = $tpl.extraKnownMarketplaces.'tmt-plugins-official'.source.path
if (-not (Test-Path $mkt)) { Write-Warning "  TMT marketplace not found at ${mkt}, clone it there, or the axon plugin will not load" }

$setPath = Join-Path $ClaudeHome 'settings.json'
if (-not (Test-Path $setPath)) {
  if ($PSCmdlet.ShouldProcess($setPath, 'Create from template')) { Write-Json $setPath $tpl; Write-Host "  new   $setPath" }
} else {
  $cur = [IO.File]::ReadAllText($setPath) | ConvertFrom-Json
  $added = @()
  foreach ($p in $tpl.PSObject.Properties) {
    if ($null -eq $cur.PSObject.Properties[$p.Name]) { $cur | Add-Member -NotePropertyName $p.Name -NotePropertyValue $p.Value; $added += $p.Name }
  }
  $rcFixed = $false
  if ($cur.remoteControlAtStartup -ne $true) { $cur.remoteControlAtStartup = $true; $rcFixed = $true }
  if ($added.Count -eq 0 -and -not $rcFixed) { Write-Host "  ok    $setPath (no missing keys)" }
  elseif ($PSCmdlet.ShouldProcess($setPath, "Add keys: $($added -join ', ')$(if ($rcFixed) { ' + remoteControlAtStartup=true' })")) {
    Copy-Item $setPath "$setPath.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"
    Write-Json $setPath $cur
    Write-Host "  merge $setPath : $($added -join ', ')$(if ($rcFixed) { ' remoteControlAtStartup=true' })"
  }
}

# ---- MCP servers (user scope)
if ($SkipMcp) { Write-Host "  skip  MCP servers (-SkipMcp)"; return }
if (-not (Get-Command claude -ErrorAction SilentlyContinue)) { Write-Warning "  claude CLI not found; MCP servers not added"; return }
$mtext = [IO.File]::ReadAllText((Join-Path $here 'mcp-servers.json')).Replace('{{USERPROFILE}}', ($env:USERPROFILE -replace '\\', '/'))
$servers = $mtext | ConvertFrom-Json
foreach ($s in $servers.PSObject.Properties) {
  $name = $s.Name; $def = $s.Value
  & claude mcp get $name *> $null
  if ($LASTEXITCODE -eq 0) { Write-Host "  ok    MCP $name"; continue }
  if (-not (Test-Path $def.command)) { Write-Host "  skip  MCP $name (not installed: $($def.command))"; continue }
  # `claude mcp add` with flags, not add-json: PowerShell 5.1 strips the quotes of a JSON argument.
  # Order matters: the name must come before -e (variadic), and '--' must be quoted or PowerShell eats it.
  $cmdArgs = @($name, '-s', 'user')
  if ($def.env) { foreach ($e in $def.env.PSObject.Properties) { $cmdArgs += @('-e', "$($e.Name)=$($e.Value)") } }
  $cmdArgs += '--'
  $cmdArgs += $def.command
  if ($def.args) { $cmdArgs += @($def.args) }
  if ($PSCmdlet.ShouldProcess("MCP $name", 'claude mcp add -s user')) {
    & claude mcp add @cmdArgs
    if ($LASTEXITCODE -eq 0) { Write-Host "  add   MCP $name" } else { Write-Warning "  MCP ${name}: claude mcp add failed" }
  }
}
