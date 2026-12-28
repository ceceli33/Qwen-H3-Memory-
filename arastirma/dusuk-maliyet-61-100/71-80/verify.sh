#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum -c plan.sha256 scripts.sha256 extra.sha256 >/dev/null
for d in final01 final02;do
 (cd "$d";sha256sum -c results.sha256 >/dev/null)
 test "$(grep -c tamamlandı "$d/flow.log")" -eq 10
 test ! -s "$d/imports.txt"
done
for f in raw1 raw2 summary1 summary2 diff1 diff2 checks window red grow compact small;do cmp "final01/$f.csv" "final02/$f.csv";done
for i in 1 2;do
 cmp "final01/smalltime$i.csv" "final02/smalltime$i.csv" >/dev/null || test "$(cut -d, -f1,3-4 "final01/smalltime$i.csv")" = "$(cut -d, -f1,3-4 "final02/smalltime$i.csv")"
 a=$(cut -d, -f1-2,4-5 "final01/time$i.csv"|sha256sum)
 b=$(cut -d, -f1-2,4-5 "final02/time$i.csv"|sha256sum)
 test "$a" = "$b"
done
echo OK
