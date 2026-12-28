#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LC_ALL=C
out=${1:-"run_$$"}
mkdir "$out"
b="$out/bin"; mkdir "$b"
log(){ printf '%s\n' "$@" | tee -a "$out/flow.log"; }
stage(){
 log "$1 başladı  $2"
 case "$1" in
 11) sha256sum -c plan.sha256 code.sha256 > "$out/source.log"
    gcc --version > "$out/compiler.txt"
    gcc -O3 -std=c11 -ffreestanding -fno-builtin -fno-stack-protector -nostdinc -nostdlib -c core.c -o "$b/core.o"
    nm -u "$b/core.o" > "$out/imports.txt"
    test ! -s "$out/imports.txt"
    size "$b/core.o" > "$out/size.txt"
    for x in choice return ablate latency red20 audit;do gcc -std=c11 -O3 -Wall -Wextra -Werror "$x.c" -o "$b/$x";done;;
 12) "$b/audit" > "$out/equality.csv"
     grep -qx 16777216 "$out/equality.csv";;
 13) "$b/choice" 1901101 192 > "$out/c1.csv";;
 14) "$b/choice" 2901101 192 > "$out/c2.csv"
     for i in 1 2;do
      awk -f choice.awk "$out/c$i.csv" > "$out/choice$i.csv"
      sed -n 's/,CACHED,/,ACTIVE,/p' "$out/c$i.csv" > "$b/copy"
      grep ',ACTIVE,' "$out/c$i.csv" > "$b/orig"
      cmp "$b/copy" "$b/orig"
     done;;
 15) "$b/red20" > "$out/red.csv"
     test "$(wc -l < "$out/red.csv")" -eq 49;;
 16) for i in 1 2;do
     "$b/return" eval "$((2901101+i*1000000))" 96 > "$out/r$i.csv"
     awk -f return.awk "$out/r$i.csv" > "$out/return$i.csv"
     test "$(wc -l < "$out/return$i.csv")" -eq 49
     done;;
 17) for i in 1 2;do
     "$b/ablate" "$((2901101+i*1000000))" > "$out/drop$i.csv"
     "$b/latency" "$((2901101+i*1000000))" > "$out/extra$i.csv"
     cut -d, -f1-8 "$out/extra$i.csv" > "$b/two"
     cmp "$b/two" "$out/drop$i.csv"
     awk -f latency.awk "$out/extra$i.csv" > "$out/latency$i.csv"
     done;;
 18) for i in 1 2;do
     "$b/choice" "$((901101+i*1000000))" time > "$out/ct$i.csv"
     "$b/return" time "$((2901101+i*1000000))" > "$out/rt$i.csv"
     awk -f cpu.awk "$out/ct$i.csv" "$out/rt$i.csv" > "$out/cpu$i.csv"
     done;;
 19) for i in 1 2;do
     awk -f pairs.awk "$out/c$i.csv" "$out/r$i.csv" "$out/drop$i.csv" > "$out/diff$i.csv"
     done;;
 20) for i in 1 2;do
     awk -f verdict.awk "$out/choice$i.csv" "$out/return$i.csv" "$out/cpu$i.csv" > "$out/verdict$i.csv"
     cat "$out/verdict$i.csv"
     done
     (cd "$out";sha256sum ./*.csv > results.sha256);;
 esac
 log "$1 tamamlandı"
}
stage 11 'Kaynak bütünlüğü ve bağımsız çekirdek'
stage 12 'Hızlı ve doğrudan kararların eşliği'
stage 13 'Eşit keşif bütçesi, ilk küme'
stage 14 'Yeni kökler ve kayıt denetimi'
stage 15 'Kırmızı takım ve sabit ödül kontrolü'
stage 16 'Eski beceri ve ikinci bağın korunması'
stage 17 'Aynı öğrencide uyuyan bağı silme deneyi'
stage 18 'İşlem zamanı ve durum boyutu'
stage 19 'Dünya bazında eşli farklar'
stage 20 'Önceden seçilen eşiklere göre karar'
