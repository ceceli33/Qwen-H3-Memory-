#!/bin/sh
# sh run_all.sh [61-70|71-80|81-90|91-100|all]
set -eu
cd "$(dirname "$0")"
case ${1:-all} in
 all) set -- 61-70 71-80 81-90 91-100;;
 61-70|71-80|81-90|91-100) set -- "$1";;
 *) echo '61-70, 71-80, 81-90, 91-100 veya all seçin' >&2;exit 2;;
esac
sh verify_all.sh
out=$(mktemp -d "$PWD/replay.XXXXXXXX")
printf 'Yeni kayıtlar %s\n' "$out"
for p do
  echo "QHM $p"
  sh "$p/execute.sh" "$out/$p"
  if [ "$p" = 61-70 ]; then
    sh "$p/extra/run.sh" "$out/$p/extra"
    for f in raw summary validation check;do cmp "$p/extra/results/$f.csv" "$out/$p/extra/$f.csv";done
  else
    sh "$p/extra/run.sh" "$out/$p"
  fi
  for f in raw1 raw2;do cmp "$p/final01/$f.csv" "$out/$p/$f.csv";done
  echo "QHM $p iki ana tabloyla eşleşti"
done
