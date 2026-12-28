#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LC_ALL=C
out=${1:-"run_$$"}
mkdir "$out"; b="$out/bin"; mkdir "$b"
log(){ printf '%s\n' "$*" | tee -a "$out/flow.log"; }
stage(){
 log "$1 başladı • $2"
 case "$1" in
 51) sha256sum -c plan.sha256 scripts.sha256 > "$out/source.log"
     gcc --version > "$out/compiler.txt"
     gcc -std=c11 -O3 -ffreestanding -fno-builtin -fno-stack-protector -nostdinc -nostdlib -c core.c -o "$b/core.o"
     nm -u "$b/core.o" > "$out/imports.txt";test ! -s "$out/imports.txt"
     size "$b/core.o" > "$out/size.txt"
     for a in main60 check60 red60 sleep60;do gcc -std=c11 -Wall -Wextra -Werror -O3 "$a.c" -o "$b/$a";done;;
 52) "$b/check60" > "$out/checks.csv"
     gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all main60.c -o "$b/safe"
     "$b/safe" 60121 6 > "$b/s";"$b/main60" 60121 6 > "$b/t";cmp "$b/s" "$b/t";echo OK > "$out/ubsan.txt";;
 53) "$b/main60" 51600101 256 > "$out/raw1.csv";;
 54) "$b/main60" 52600101 256 > "$out/raw2.csv";;
 55) for i in 1 2;do awk -f summary.awk "$out/raw$i.csv" > "$out/summary$i.csv";done;;
 56) "$b/red60" > "$out/red.csv";;
 57) "$b/sleep60" > "$out/sleep.csv";;
 58) for i in 1 2;do "$b/main60" "$((50600101+i*1000000))" time > "$out/time$i.csv";awk -f cpu.awk "$out/time$i.csv" > "$out/cpu$i.csv";done;;
 59) for i in 1 2;do awk -f compare.awk "$out/raw$i.csv" > "$out/diff$i.csv";done;;
 60) for i in 1 2;do
       awk -f verdict.awk "$out/summary$i.csv" "$out/cpu$i.csv" > "$out/verdict$i.csv"
       cat "$out/verdict$i.csv"
     done
     (cd "$out";sha256sum ./*.csv > results.sha256);;
 esac
 log "$1 tamamlandı"
}
stage 51 'Kaynak ve derleyici denetimi'
stage 52 'Seçilmeyen eşler ve sızıntı sınaması'
stage 53 'İlk 256 dünya'
stage 54 'Ayrı 256 dünya'
stage 55 'Aracı ve eş seçimini ayrıştırma'
stage 56 'Kırmızı takım ve yön değiştirme'
stage 57 'Uyku ve büyüme'
stage 58 'İstek bütçesi ve CPU'
stage 59 'Eşleştirilmiş farklar'
stage 60 'Karar ve kayıt'
