param(
    [Parameter(Position = 0)]
    [AllowEmptyString()]
    [string]$StdinOverride
)

$guard = Join-Path $PSScriptRoot 'ctx-sequence-guard.ps1'
if (Test-Path -LiteralPath $guard -PathType Leaf) {
    if ($PSBoundParameters.ContainsKey('StdinOverride')) {
        & $guard -StdinOverride $StdinOverride -Reset
    } else {
        & $guard -Reset
    }
} else {
    [Console]::Error.WriteLine('ctx-sequence: guard_unavailable')
    '{}'
}
