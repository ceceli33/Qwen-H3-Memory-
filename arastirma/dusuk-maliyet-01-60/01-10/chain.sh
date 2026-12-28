#!/bin/sh
# Her oturum bir öncekinden başarıyla dönüşte çağrılır.
set -eu
cd "$(dirname "$0")"
out=${1:-"run_$$"}
mkdir "$out"
bin="$out/bin"
mkdir "$bin"
export LC_ALL=C
CC=${CC:-gcc}
CFLAGS="-O3 -std=c11 -Wall -Wextra -Werror"
log(){ printf '%s\n' "$*" | tee -a "$out/flow.log"; }
stage(){
 n="$1"
 label="$2"
 log "$n / 10  BAŞLADI  $label"
 case "$n" in
 01)
  for f in TARIH.md KIRMIZI.md QHM.md PLAN.md TRI_PLAN.md; do test -s "$f"; done
  "$CC" --version > "$out/compiler.txt"
  "$CC" -O3 -std=c11 -ffreestanding -fno-builtin -fno-stack-protector -nostdinc -nostdlib -c core_build.c -o "$bin/core.o"
  nm -u "$bin/core.o" > "$out/imports.txt"
  test ! -s "$out/imports.txt"
  size "$bin/core.o" > "$out/size.txt"
  for a in arena red tri scale alias fuse; do "$CC" $CFLAGS "$a.c" -o "$bin/$a"; done
  "$CC" $CFLAGS -fno-tree-vectorize scale.c -o "$bin/scale_plain"
  "$CC" $CFLAGS -march=native fuse.c -o "$bin/fuse_native"
  sha256sum ./*.c ./*.h ./*.sh ./*.awk PLAN.md TRI_PLAN.md > "$out/sources.sha256";;
 02) "$bin/scale" check > "$out/equality.csv";;
 03) "$bin/scale" bench > "$out/scale.csv"
  "$bin/scale_plain" bench > "$out/scale_plain.csv"
  "$bin/fuse" > "$out/fused.csv"
  "$bin/fuse_native" > "$out/fused_native.csv";;
 04) "$bin/arena" fixed 481003 96 > "$out/fixed.csv";;
 05) "$bin/arena" return 481003 96 > "$out/return.csv";;
 06) "$bin/arena" stress 481003 96 > "$out/stress.csv";;
 07) "$bin/red" > "$out/red.csv"
  "$bin/alias" > "$out/alias.csv";;
 08) "$bin/tri" 481003 96 > "$out/tri.csv";;
 09) "$bin/arena" all 782003 96 > "$out/repeat.csv"
  "$bin/tri" 782003 96 > "$out/tri_repeat.csv";;
 10) "$bin/arena" time 935127 > "$out/cpu.csv"
  sha256sum -c "$out/sources.sha256" > "$out/locked.txt"
  awk -f judge.awk "$out"/fixed.csv "$out"/return.csv "$out"/stress.csv "$out"/repeat.csv > "$out/edges.csv"
  awk -f tri_summary.awk "$out"/tri.csv "$out"/tri_repeat.csv > "$out/triples.csv"
  awk -f verdict.awk "$out"/edges.csv "$out"/cpu.csv "$out"/fused.csv "$out"/scale.csv > "$out/verdict.csv"
  (cd "$out" && sha256sum ./*.csv > results.sha256);;
 esac
 log "$n / 10  TAMAM  $label"
}
stage 01 "Üç depo, tarih ve bağımlılık denetimi"
stage 02 "Bit hesabı ile tek tek hesaplamanın eşliği"
stage 03 "Ölçek ve bellek"
stage 04 "Güçlü ve zayıf ilişki"
stage 05 "Uzun ve kısa aradan dönüş"
stage 06 "İkinci beceri ve dönmeyen eş"
stage 07 "Kırmızı takım ve düzeltme"
stage 08 "Üç eylem ve tek sonuç"
stage 09 "Yeni dünyalarda tekrar"
stage 10 "İşlem maliyeti ve karar"
log "Tüm oturumlar tamamlandı. Sonuç dizini $out"
