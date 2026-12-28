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
 71) sha256sum -c plan.sha256 scripts.sha256 > "$out/source.log"
     gcc --version > "$out/compiler.txt"
     gcc -std=c11 -O3 -ffreestanding -fno-builtin -fno-stack-protector -nostdinc -nostdlib -c core.c -o "$b/core.o"
     nm -u "$b/core.o" > "$out/imports.txt";test ! -s "$out/imports.txt"
     size "$b/core.o" > "$out/size.txt"
     for a in study check red80 window80 grow80;do gcc -std=c11 -Wall -Wextra -Werror -O3 "$a.c" -o "$b/$a";done;;
 72) "$b/check" > "$out/checks.csv"
     gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all study.c -o "$b/safe"
     "$b/safe" 804201 3 > "$b/s";"$b/study" 804201 3 > "$b/t";cmp "$b/s" "$b/t";echo OK > "$out/ubsan.txt";;
 73) "$b/red80" > "$out/red.csv";;
 74) "$b/study" 71810001 128 > "$out/raw1.csv";;
 75) "$b/study" 72810001 128 > "$out/raw2.csv";;
 76) "$b/window80" > "$out/window.csv";;
 77) "$b/grow80" > "$out/grow.csv";;
 78) for i in 1 2;do "$b/study" "$((70810001+i*1000000))" time > "$out/time$i.csv";awk -f cpu.awk "$out/time$i.csv" > "$out/cpu$i.csv";done;;
 79) for i in 1 2;do
       awk -f summary.awk "$out/raw$i.csv" > "$out/summary$i.csv"
       awk -f paired.awk "$out/raw$i.csv" > "$out/diff$i.csv"
     done;;
 80) for i in 1 2;do
       awk -f verdict.awk "$out/diff$i.csv" "$out/summary$i.csv" "$out/cpu$i.csv" > "$out/verdict$i.csv"
       cat "$out/verdict$i.csv"
     done
     (cd "$out";sha256sum ./*.csv > results.sha256);;
 esac
 log "$1 tamamlandı"
}
stage 71 'Kaynak ve bağımsız çekirdek'
stage 72 'Karar sırası, gizli veri ve geri bildirim'
stage 73 'Kırmızı takım • yankı ve yanlış güven'
stage 74 'Ana deney • ilk 128 dünya'
stage 75 'Ana deney • yeni 128 dünya'
stage 76 'Bellek süresi seçimi'
stage 77 'Bağ kurma ve budama'
stage 78 'CPU süresi ve durum'
stage 79 'Eşleştirilmiş karşılaştırmalar'
stage 80 'Ölçütler ve sonuç kaydı'
