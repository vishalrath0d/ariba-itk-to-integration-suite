#!/usr/bin/env bash
# Stand-in for the legacy toolkit's `aribafiletransfer.sh <optionsFile>`.
# The real toolkit is licensed SAP software and cannot be downloaded. This follows the documented
# "replace the data transfer tool with your own tool" protocol (curl multipart form post) and the
# documented option names and InDir/OutDir/logs layout.
set -euo pipefail

[[ $# -eq 1 && -f $1 ]] || { echo "usage: $0 <optionsFile.sh>" >&2; exit 2; }
# shellcheck disable=SC1090
source "$1"
: "${site:?}" "${event:?}" "${topDir:?}"
: "${ARIBA_BASE_URL:?set ARIBA_BASE_URL}" "${ARIBA_SHARED_SECRET:?set ARIBA_SHARED_SECRET}"
product="${product:-Buyer}"
fullload="${fullload:-false}"
numberOfReConnectionsToServer="${numberOfReConnectionsToServer:-3}"
waitTimeBeforeReconnection="${waitTimeBeforeReconnection:-2}"
returnExitStatus="${returnExitStatus:-1}"

mkdir -p "$topDir"/{InDir,OutDir/success,OutDir/failure,logs}
ts=$(date +%Y%m%d%H%M%S)
log="$topDir/logs/log-$ts-$$.log"
say() { printf '%s %s\n' "$(date +%H:%M:%S)" "$*" | tee -a "$log"; }

failed=0 found=0
for batch in "$topDir"/InDir/*/; do
  [[ -d $batch ]] || continue
  name=$(basename "$batch")
  [[ $name == processing* ]] && continue
  compgen -G "$batch*.csv" >/dev/null || continue
  found=1
  work="$topDir/InDir/processing-$name-$ts"
  mv "$batch" "$work"
  tmp=$(mktemp -d)
  (cd "$work" && zip -q -j "$tmp/batch.zip" ./*.csv)

  code=000
  for ((attempt = 1; attempt <= numberOfReConnectionsToServer; attempt++)); do
    # The secret goes in through a file descriptor so it does not show up in `ps`.
    code=$(curl -sS -o "$tmp/response" -w '%{http_code}' --max-time 120 \
      -F "sharedsecret=<"<(printf '%s' "$ARIBA_SHARED_SECRET") \
      -F "content=@$tmp/batch.zip;type=application/octet-stream" \
      -F "event=$event" -F "fullload=$fullload" \
      -F "clienttype=LegacyITK" -F "clientinfo=host=$(hostname)" -F "clientversion=1.0" \
      "$ARIBA_BASE_URL/$product/fileupload?realm=$site" 2>>"$log") || code=000
    say "batch=$name attempt=$attempt http=$code"
    # 2xx done; 4xx is permanent; 5xx and network errors are retried.
    [[ $code == 000 || $code == 5* ]] || break
    sleep "$waitTimeBeforeReconnection"
  done
  say "response: $(cat "$tmp/response" 2>/dev/null || true)"

  if [[ $code == 200 ]]; then dest=success; else dest=failure; failed=1; fi
  mv "$work" "$topDir/OutDir/$dest/$name.$ts"
  rm -rf "$tmp"
done

((found)) || say "no input items to process, exiting"
if ((returnExitStatus)); then exit "$failed"; fi
