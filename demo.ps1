[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$Topic = 'all',
    [switch]$Live,
    [switch]$Pause
)
$demoArgs = @('-X', 'utf8', (Join-Path $PSScriptRoot 'demo.py'), $Topic)
if ($Live) { $demoArgs += '--live' }
if ($Pause) { $demoArgs += '--pause' }
& python @demoArgs
exit $LASTEXITCODE
