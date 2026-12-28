#!/bin/sh
# Usage: sh run_all.sh [01-10|11-20|21-30|31-40|41-50|51-60|all]
set -eu
cd "$(dirname "$0")"
case ${1:-all} in
 all) set -- 01-10 11-20 21-30 31-40 41-50 51-60;;
 01-10|11-20|21-30|31-40|41-50|51-60) set -- "$1";;
 *) echo "Unknown range" >&2;exit 2;;
esac
sh verify_all.sh
root=$(mktemp -d "$PWD/replay.XXXXXXXX")
printf 'Results %s\n' "$root"
for d do
 runner=execute.sh
 if [ -f "$d/chain.sh" ];then runner=chain.sh;fi
 printf '\n--- %s ---\n' "$d"
 sh "$d/$runner" "$root/$d"
done
