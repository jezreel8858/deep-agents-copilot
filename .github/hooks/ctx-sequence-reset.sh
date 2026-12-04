#!/usr/bin/env bash
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)" || exit 0
guard="$script_dir/ctx-sequence-guard.sh"
if [[ -f "$guard" ]]; then
  exec bash "$guard" --reset
fi
printf 'ctx-sequence: guard_unavailable\n' >&2
printf '{}\n'
