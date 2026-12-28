#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum -c plan.sha256 scripts.sha256 extra.sha256 >/dev/null
for d in final01 final02;do
 (cd "$d";sha256sum -c results.sha256 >/dev/null)
 test "$(grep -c tamamlandı "$d/flow.log")" -eq 10
 test ! -s "$d/imports.txt"
done
for f in raw1 raw2 summary1 summary2 diff1 diff2 checks skills red;do cmp "final01/$f.csv" "final02/$f.csv";done
for i in 1 2;do
 a=$(cut -d, -f1-4,6-9 "final01/time$i.csv"|sha256sum)
 b=$(cut -d, -f1-4,6-9 "final02/time$i.csv"|sha256sum)
 test "$a" = "$b"
done
test "$(cut -d, -f1-9 final01/sleep.csv|sha256sum)" = "$(cut -d, -f1-9 final02/sleep.csv|sha256sum)"
test "$(cut -d, -f1-7 final01/stream.csv|sha256sum)" = "$(cut -d, -f1-7 final02/stream.csv|sha256sum)"
echo OK
