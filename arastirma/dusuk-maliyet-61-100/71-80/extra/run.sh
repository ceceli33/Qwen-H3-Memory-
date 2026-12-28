#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
out=$1
sha256sum -c extra.sha256
gcc -O3 -std=c11 -Wall -Wextra -Werror extra/compact.c -o "$out/bin/compact"
"$out/bin/compact" > "$out/compact.csv"
awk -f extra/compact.awk "$out/raw1.csv" "$out/raw2.csv" "$out/compact.csv" > "$out/small.csv"
cat "$out/small.csv"
for i in 1 2;do
 "$out/bin/compact" "$((70810001+i*1000000))" > "$out/speed$i.csv"
 sed 's/m!=9/m!=3/' cpu.awk | awk -f - "$out/speed$i.csv" > "$out/smalltime$i.csv"
done
(cd "$out";sha256sum ./*.csv > results.sha256)
