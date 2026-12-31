#!/usr/bin/env bash
# Pre-dispatch risk gate wrapper for Herdr worker briefs.
# Scans both the brief file (and optional target repo) and the inline hc run arguments
# with scripts/handoff-risk-scan.py --strict before invoking `hc run ...`.
# Scanner diagnostics go strictly to stderr so `hc run --json` stdout stays intact.
# Refuses to launch a worker if high-risk directives are found (unless --allow-high-risk
# is explicitly passed after direct operator confirmation) or if the scanner errors.
#   dispatch-brief.sh --brief <path> [--repo <path>] [--allow-high-risk] -- <hc run args...>
# Exit 0: brief scanned and hc run succeeded (or replaced via exec).
# Exit 1: high-risk findings blocked dispatch.
# Exit 2: invalid arguments, missing scanner, or scan error (fail-closed).
set -Eeuo pipefail
shopt -s inherit_errexit
trap 'printf "%s: line %d: %s exited %d\n" "${0##*/}" "$LINENO" "$BASH_COMMAND" "$?" >&2' ERR

usage() {
  printf 'usage: dispatch-brief.sh --brief <path> [--repo <path>] [--allow-high-risk] -- <hc run args...>\n' >&2
  exit 2
}

brief='' repo='' allow_high_risk=0
while (($#)); do
  case $1 in
    --brief)
      (($# >= 2)) || usage
      brief=$2
      shift 2
      ;;
    --repo)
      (($# >= 2)) || usage
      repo=$2
      shift 2
      ;;
    --allow-high-risk)
      allow_high_risk=1
      shift
      ;;
    --)
      shift
      break
      ;;
    -h | --help)
      sed -n 2,11p "$0"
      exit 0
      ;;
    *) usage ;;
  esac
done

[[ -n $brief && $# -ge 1 ]] || usage

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
scanner=${KOMPUTA_RISK_SCANNER:-}
if [[ -z $scanner ]]; then
  for cand in \
    "$here/handoff-risk-scan.py" \
    "$here/../../../scripts/handoff-risk-scan.py" \
    "$HOME/.local/share/komputa-practice/runner/current/scripts/handoff-risk-scan.py"; do
    if [[ -f $cand ]]; then
      scanner=$cand
      break
    fi
  done
fi

if [[ -z $scanner || ! -f $scanner ]]; then
  printf 'dispatch-brief: handoff-risk-scan.py not found (set KOMPUTA_RISK_SCANNER); failing closed\n' >&2
  exit 2
fi

scan_args=(--brief-file "$brief" --strict)
[[ -z $repo ]] || scan_args+=(--repo "$repo")

set +e
python3 "$scanner" "${scan_args[@]}" >&2
brief_rc=$?
# Also scan inline hc run task text so high-risk directives cannot bypass via CLI args.
printf '%s\n' "$*" | python3 "$scanner" --brief-stdin --strict >&2
inline_rc=$?
set -e

if ((brief_rc >= 2 || inline_rc >= 2)); then
  printf 'dispatch-brief: scan failed (brief=%d, inline=%d); refusing to launch worker (fail-closed)\n' "$brief_rc" "$inline_rc" >&2
  exit 2
fi

if ((brief_rc == 1 || inline_rc == 1)); then
  if ((allow_high_risk)); then
    printf 'dispatch-brief: proceeding with --allow-high-risk after explicit operator confirmation\n' >&2
    exec hc run "$@"
  fi
  printf 'dispatch-brief: BLOCKED launch — high-risk directives detected. Review with the operator before re-running with --allow-high-risk.\n' >&2
  exit 1
fi

exec hc run "$@"
