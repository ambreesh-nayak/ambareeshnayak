#!/usr/bin/env bash
set -euo pipefail
base=http://127.0.0.1:8088
api="$base/lab-api"
read_counts() {
  curl -fsS --connect-timeout 2 --max-time 5 "$api/totals"
}
await_counts() {
  for i in {1..30}; do
    if read_counts 2>/dev/null; then return; fi
    sleep 1
  done
  echo "Lab did not become ready" >&2
  return 1
}
assert_counts() {
  python3 -c 'import json,sys; assert json.load(sys.stdin) == {"valid": int(sys.argv[1]), "invalid": int(sys.argv[2])}' "$1" "$2"
}

curl -fsS --retry 10 --retry-connrefused --max-time 5 "$base/" | grep -F 'Synthetic phone validation lab'
await_counts | assert_counts 0 0
for fixture in fictional-us too-short; do
  curl -fsS -X POST -H 'X-Phone-Lab: synthetic' "$api/cases/$fixture" >/dev/null
done
code=$(curl -sS -o /dev/null -w '%{http_code}' -X POST -H 'X-Phone-Lab: synthetic' \
  --data 'unexpected=fixture-data' "$api/cases/fictional-us")
[[ "$code" == 400 ]]
read_counts | assert_counts 1 1
docker compose -f compose.lab.yml restart api db
await_counts | assert_counts 1 1
echo "Synthetic lab persistence and no-input guard passed."
