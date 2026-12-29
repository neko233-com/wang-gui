#requires -Version 7.0
[CmdletBinding()]
param([Alias('Wang')][string]$WangExe = $env:WANG_EXE)

$ErrorActionPreference = 'Stop'
if ($PSBoundParameters.ContainsKey('WangExe') -or $null -ne $env:WANG_EXE) {
    if ([string]::IsNullOrWhiteSpace($WangExe) -or !(Test-Path -LiteralPath $WangExe -PathType Leaf)) {
        throw "Invalid Wang executable path (-WangExe or WANG_EXE): $WangExe"
    }
    $name = (Get-Item -LiteralPath $WangExe -Force).FullName
} else {
    $name = 'wang'
}
$compiler = (Get-Command -Name $name -CommandType Application -TotalCount 1).Source
if (!$compiler -or ($name -ne 'wang' -and $compiler -ne $name)) {
    throw "Wang executable not found: $name"
}

# Older Wang builds can report the same version without the current syntax.
$usage = & $compiler refactor migrate-syntax --help
if ($LASTEXITCODE -ne 0 -or !($usage -match '\brefactor migrate-syntax\b')) {
    throw "Wang with refactor migrate-syntax support required: $compiler"
}
$compiler
