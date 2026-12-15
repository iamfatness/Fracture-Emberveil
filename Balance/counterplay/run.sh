#!/bin/bash
set -eu
cd "$(dirname "$0")"
out=${1:-results.csv}
workers=${WORKERS:-8}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
pids=()
for ((i=0;i<workers;i++)); do
 node bench.cjs 32 "$i" "$workers" > "$tmp/$i" &
 pids+=($!)
done
for p in "${pids[@]}";do wait "$p";done
test "$(cat "$tmp"/*|wc -l)" -eq "${EXPECTED:-1152}"
printf 'size,map,A,B,seed,swap,winner,first,flips,seconds,contested,score0,score1' > "$out"
for t in 0 1;do for role in Tank DPS Heal;do for stat in Kills Deaths Healing Point; do printf ',%s%s%s' "$role" "$stat" "$t" >> "$out"; done;done;done
echo >> "$out"
LC_ALL=C sort "$tmp"/* >> "$out"
