#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=${1:-trace_$$}
mkdir "$out"
gcc -O3 -std=c11 -Wall -Wextra -Werror trace.c -o "$out/test"
"$out/test" > "$out/messages.csv"
awk -f trace.awk "$out/messages.csv" > "$out/stats.csv"
cat "$out/stats.csv"
