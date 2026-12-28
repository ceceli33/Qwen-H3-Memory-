#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
for d in 31-40 41-50 51-60;do (cd "$d" && sh verify.sh);done
echo 'Verified 01-60'
