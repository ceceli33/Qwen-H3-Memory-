#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
d=$1
sha256sum -c extra.sha256
gcc -O3 -std=c11 -Wall -Wextra -Werror extra/stream.c -o "$d/bin/stream"
"$d/bin/stream" > "$d/stream.csv"
awk -f extra/speed.awk "$d/stream.csv" > "$d/speed.csv"
cat "$d/speed.csv"
(cd "$d";sha256sum ./*.csv ./*.txt > results.sha256)
