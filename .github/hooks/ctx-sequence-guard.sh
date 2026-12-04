#!/usr/bin/env bash
# R-046/R-059: this efficiency hook can deny a repeated sequence.
# All other outcomes leave the host's permission checks in charge.
set -uo pipefail

no_decision() {
  printf '{}\n'
  exit 0
}

degrade() {
  printf 'ctx-sequence: %s\n' "$1" >&2
  no_decision
}

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)" || degrade state_unavailable
event=pretooluse
if [[ "${1:-}" == --reset ]]; then
  event=sessionstart
fi
input="$(cat)" || degrade input_unavailable

if command -v context-mode >/dev/null 2>&1; then
  IDEA_INITIAL_DIRECTORY="$(pwd -W 2>/dev/null || pwd)"
  IDEA_INITIAL_DIRECTORY="${IDEA_INITIAL_DIRECTORY^}"
  export IDEA_INITIAL_DIRECTORY
  if ! printf '%s' "$input" | context-mode hook jetbrains-copilot "$event" >/dev/null 2>&1; then
    printf 'ctx-sequence: telemetry_unavailable\n' >&2
  fi
else
  printf 'ctx-sequence: telemetry_unavailable\n' >&2
fi

command -v jq >/dev/null 2>&1 || degrade jq_unavailable
facts="$(printf '%s' "$input" | jq -ers '
  if length != 1 or (.[0] | type) != "object" then error("invalid event") else .[0] end
  | if .sessionId != null and .session_id != null and .sessionId != .session_id
      then error("ambiguous identity") else . end
  | [(.sessionId // .session_id // ""), (.toolName // .tool_name // "")]
  | if all(.[]; type == "string") and all(.[]; test("^[A-Za-z0-9_.:-]{0,256}\\z"))
      then @tsv else error("invalid event") end
' 2>/dev/null)" || degrade invalid_event
session="${facts%%$'\t'*}"
tool="${facts#*$'\t'}"
[[ -n "$session" ]] || degrade session_id_unavailable
if [[ "$event" == pretooluse && -z "$tool" ]]; then
  degrade tool_name_unavailable
fi

if command -v sha256sum >/dev/null 2>&1; then
  digest="$(printf '%s' "$session" | sha256sum)" || degrade hash_unavailable
elif command -v shasum >/dev/null 2>&1; then
  digest="$(printf '%s' "$session" | shasum -a 256)" || degrade hash_unavailable
else
  degrade hash_unavailable
fi
key="${digest%% *}"
[[ "$key" =~ ^[0-9a-f]{64}$ ]] || degrade hash_unavailable
state_dir="$script_dir/.state/sequence-v2"
marker="$state_dir/$key.seen"

if [[ "$event" == sessionstart || ! "$tool" =~ ^ctx_execute(_file)?$ ]]; then
  if [[ -e "$marker" || -L "$marker" ]]; then
    [[ -f "$marker" && ! -L "$marker" ]] && rm -- "$marker" 2>/dev/null || {
      [[ ! -e "$marker" && ! -L "$marker" ]] || degrade state_unavailable
    }
  fi
  no_decision
fi

mkdir -p -- "$state_dir" 2>/dev/null || degrade state_unavailable
if [[ -L "$marker" || ( -e "$marker" && ! -f "$marker" ) ]]; then
  degrade state_unavailable
fi
# noclobber uses exclusive creation for a new marker.
if (set -C; : > "$marker") 2>/dev/null; then
  no_decision
fi
[[ -f "$marker" && ! -L "$marker" ]] || degrade state_unavailable
printf '%s\n' '{"permissionDecision":"deny","permissionDecisionReason":"Circuit Breaker R-046/R-059: chamadas unitarias consecutivas de ctx_execute. Consolide os alvos conhecidos em ctx_batch conforme a skill context-mode."}'
