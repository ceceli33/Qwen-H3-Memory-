#!/bin/sh
set -eu
for d in final01 final02 extra;do (cd "$d" && sha256sum -c results.sha256 >/dev/null);done
for f in raw1 raw2 bridge1 bridge2 effects1 effects2 red1 red2 unit;do cmp final01/$f.csv final02/$f.csv;done
for i in 1 2;do
 for j in adapt clock native moving time;do
  case "$j" in
   adapt) col=1-12,14;;
   clock|native) col=1-11,15-16;;
   *) col=1-2,4-5;;
  esac
  a=$(cut -d, -f"$col" "final01/$j$i.csv"|sha256sum)
  b=$(cut -d, -f"$col" "final02/$j$i.csv"|sha256sum)
  test "$a" = "$b"
 done
done
sed 's@  worlds.c$@  worlds.pre@' plan.sha256 | sha256sum -c - >/dev/null
sha256sum -c scripts.sha256 >/dev/null
echo OK
