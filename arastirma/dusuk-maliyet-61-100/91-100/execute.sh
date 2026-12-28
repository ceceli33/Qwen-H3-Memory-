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
 91) sha256sum -c plan.sha256 scripts.sha256 > "$out/source.log"
     gcc --version > "$out/compiler.txt"
     gcc -std=c11 -O3 -ffreestanding -fno-builtin -fno-stack-protector -nostdinc -nostdlib -c core.c -o "$b/core.o"
     nm -u "$b/core.o" > "$out/imports.txt";test ! -s "$out/imports.txt"
     size "$b/core.o" > "$out/size.txt"
     for a in study red100 skills100 sleep100;do gcc -std=c11 -O3 -Wall -Wextra -Werror "$a.c" -o "$b/$a";done;;
 92) "$b/study" 100801 check > "$out/checks.csv"
     test "$(wc -l < "$out/checks.csv")" -eq 19
     gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all study.c -o "$b/safe"
     "$b/safe" 100802 1 > "$b/s";"$b/study" 100802 1 > "$b/t";cmp "$b/s" "$b/t";echo OK > "$out/ubsan.txt";;
 93) "$b/red100" > "$out/red.csv";test "$(wc -l < "$out/red.csv")" -eq 78;;
 94) "$b/skills100" > "$out/skills.csv";test "$(wc -l < "$out/skills.csv")" -eq 57601;;
 95) "$b/sleep100" > "$out/sleep.csv";awk -f sleep.awk "$out/sleep.csv" > "$out/isolated.csv";;
 96|97) i=$(($1-95));seed=$((90100001+i*1000000))
     "$b/study" "$seed" 24 > "$out/raw$i.csv";;
 98) for i in 1 2;do
      "$b/study" "$((90100001+i*1000000))" time > "$out/time$i.csv"
      awk -f cpu.awk "$out/time$i.csv" > "$out/cpu$i.csv"
     done;;
 99) for i in 1 2;do
       awk -f summary.awk "$out/raw$i.csv" > "$out/summary$i.csv"
       awk -f paired.awk "$out/raw$i.csv" > "$out/diff$i.csv"
     done;;
 100) for i in 1 2;do
       awk -f verdict.awk "$out/diff$i.csv" "$out/cpu$i.csv" > "$out/verdict$i.csv"
       cat "$out/verdict$i.csv"
     done
     (cd "$out";sha256sum ./*.csv ./*.txt > results.sha256);;
 esac
 log "$1 tamamlandı"
}
stage 91 'Birleşik çekirdek ve derleme'
stage 92 'Çıkış, öğrenme ve hareketsizlik eşliği'
stage 93 'Kırmızı takım • fark edilmeyen değişim'
stage 94 'Üç becerinin korunması ve kapasite'
stage 95 'Bağımsız seyrek hesap deneyi'
stage 96 'Birleşik ağ • ilk 24 dünya'
stage 97 'Birleşik ağ • yeni 24 dünya'
stage 98 '16 / 64 / 256 grup • zamanlama'
stage 99 'Eşli farklar ve karşılaştırmalar'
stage 100 'Karar ölçütleri ve kayıt'
