#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum --quiet -c SHA256SUMS
for p in 61-70 71-80 81-90 91-100;do sh "$p/verify.sh";done
echo 'QHM 61–100 kayıtları doğrulandı'
