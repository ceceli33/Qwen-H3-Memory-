#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
d=$1
sha256sum -c extra.sha256
gcc -O3 -std=c11 -Wall -Wextra -Werror extra/shared.c -o "$d/bin/shared"
"$d/bin/shared" > "$d/shared.csv"
awk -f extra/table.awk "$d/shared.csv" > "$d/common.csv"
cat "$d/common.csv"
(cd "$d";sha256sum ./*.csv ./*.txt > results.sha256)
