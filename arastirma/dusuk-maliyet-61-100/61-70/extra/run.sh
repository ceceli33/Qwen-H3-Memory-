#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LC_ALL=C
d=${1:-"run_$$"}
mkdir "$d"
gcc -O3 -Wall -Wextra -Werror -std=c11 long.c -o "$d/test"
"$d/test" > "$d/raw.csv"
awk -v expected=128 -f table.awk "$d/raw.csv" > "$d/summary.csv"
cat "$d/summary.csv"
"$d/test" validation > "$d/validation.csv"
awk -v expected=256 -f table.awk "$d/validation.csv" > "$d/check.csv"
cat "$d/check.csv"
