# R-046/R-059: this efficiency hook can deny a repeated sequence.
# All other outcomes leave the host's permission checks in charge.
param(
    [Parameter(Position = 0)]
    [AllowEmptyString()]
    [string]$StdinOverride,
    [switch]$Reset
)

$ErrorActionPreference = 'Stop'

function Write-Degradation([string]$Reason) {
    try {
        [Console]::Error.WriteLine("ctx-sequence: $Reason")
    } catch {
        # Diagnostics are best effort and must not change the hook decision.
    }
}

function Invoke-SequenceGuard {
    param([AllowEmptyString()][string]$InputJson)
    try {
        $inputJson = if ($PSBoundParameters.ContainsKey('InputJson')) { $InputJson } else { [Console]::In.ReadToEnd() }
    } catch {
        Write-Degradation 'input_unavailable'
        return
    }

    $eventName = if ($Reset) { 'sessionstart' } else { 'pretooluse' }
    if (Get-Command context-mode -ErrorAction SilentlyContinue) {
        try {
            $env:IDEA_INITIAL_DIRECTORY = $PWD.Path
            $inputJson | context-mode hook jetbrains-copilot $eventName *> $null
            if ($LASTEXITCODE -ne 0) { Write-Degradation 'telemetry_unavailable' }
        } catch {
            Write-Degradation 'telemetry_unavailable'
        }
    } else {
        Write-Degradation 'telemetry_unavailable'
    }

    try {
        $eventData = ConvertFrom-Json -InputObject $inputJson -ErrorAction Stop
        if ($inputJson.TrimStart() -notmatch '^\{' -or $eventData -isnot [pscustomobject]) {
            throw 'invalid event'
        }
    } catch {
        Write-Degradation 'invalid_event'
        return
    }

    $session = $eventData.sessionId
    if ($null -eq $session) { $session = $eventData.session_id }
    if ($null -eq $session -or $session -ceq '') {
        Write-Degradation 'session_id_unavailable'
        return
    }
    if ($session -isnot [string] -or $session -cnotmatch '\A[A-Za-z0-9_.:-]{1,256}\z' -or
        ($null -ne $eventData.sessionId -and $null -ne $eventData.session_id -and $eventData.sessionId -cne $eventData.session_id)) {
        Write-Degradation 'invalid_event'
        return
    }

    $tool = $eventData.toolName
    if ($null -eq $tool) { $tool = $eventData.tool_name }
    if (-not $Reset -and ($tool -isnot [string] -or $tool -cnotmatch '\A[A-Za-z0-9_.:-]{1,256}\z')) {
        Write-Degradation 'tool_name_unavailable'
        return
    }

    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        $key = [BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($session))).Replace('-', '').ToLowerInvariant()
    } finally {
        $sha.Dispose()
    }
    $stateDir = Join-Path $PSScriptRoot '.state/sequence-v2'
    $marker = Join-Path $stateDir "$key.seen"

    try {
        if ($Reset -or $tool -cnotmatch '\Actx_execute(_file)?\z') {
            if ([IO.Directory]::Exists($stateDir)) { [IO.File]::Delete($marker) }
            return
        }

        [IO.Directory]::CreateDirectory($stateDir) | Out-Null
        # CreateNew maps to an atomic exclusive create. The marker only records presence.
        try {
            $markerFile = [IO.File]::Open($marker, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::Delete)
            $markerFile.Dispose()
        } catch {
            $item = Get-Item -LiteralPath $marker -Force -ErrorAction Stop
            if ($item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                throw
            }
            return 'deny'
        }
    } catch {
        Write-Degradation 'state_unavailable'
    }
}

$decision = try {
    if ($PSBoundParameters.ContainsKey('StdinOverride')) {
        Invoke-SequenceGuard -InputJson $StdinOverride
    } else {
        Invoke-SequenceGuard
    }
} catch {
    Write-Degradation 'guard_unavailable'
}
if ($decision -eq 'deny') {
    '{"permissionDecision":"deny","permissionDecisionReason":"Circuit Breaker R-046/R-059: chamadas unitarias consecutivas de ctx_execute. Consolide os alvos conhecidos em ctx_batch conforme a skill context-mode."}'
} else {
    '{}'
}
