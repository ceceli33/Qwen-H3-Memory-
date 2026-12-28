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
 61) sha256sum -c plan.sha256 scripts.sha256 > "$out/source.log"
     gcc --version > "$out/compiler.txt"
     gcc -std=c11 -O3 -ffreestanding -fno-builtin -fno-stack-protector -nostdinc -nostdlib -c core.c -o "$b/core.o"
     nm -u "$b/core.o" > "$out/imports.txt";test ! -s "$out/imports.txt"
     size "$b/core.o" > "$out/size.txt"
     for a in study check red70 need70 forget70;do gcc -std=c11 -Wall -Wextra -Werror -O3 "$a.c" -o "$b/$a";done;;
 62) "$b/check" > "$out/checks.csv"
     gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all study.c -o "$b/safe"
     "$b/safe" 704201 6 > "$b/s";"$b/study" 704201 6 > "$b/t";cmp "$b/s" "$b/t";echo OK > "$out/ubsan.txt";;
 63) "$b/need70" > "$out/need.csv";;
 64) "$b/study" 61710001 256 > "$out/raw1.csv";;
 65) "$b/study" 62710001 256 > "$out/raw2.csv";;
 66) "$b/red70" > "$out/red.csv";;
 67) "$b/forget70" > "$out/forget.csv";;
 68) for i in 1 2;do "$b/study" "$((60710001+i*1000000))" time > "$out/time$i.csv";awk -f cpu.awk "$out/time$i.csv" > "$out/cpu$i.csv";done;;
 69) for i in 1 2;do
       awk -f summary.awk "$out/raw$i.csv" > "$out/summary$i.csv"
       awk -f paired.awk "$out/raw$i.csv" > "$out/diff$i.csv"
     done;;
 70) for i in 1 2;do
       awk -f verdict.awk "$out/summary$i.csv" "$out/cpu$i.csv" > "$out/verdict$i.csv"
       cat "$out/verdict$i.csv"
     done
     (cd "$out";sha256sum ./*.csv > results.sha256);;
 esac
 log "$1 tamamlandı"
}
stage 61 'Kaynak ve çekirdek denetimi'
stage 62 'Adres, zaman sırası ve gözlenmeyen veriler'
stage 63 'Hangi yerel kanalda yardım gerekiyor?'
stage 64 'Birleşik ağ • ilk 256 dünya'
stage 65 'Birleşik ağ • yeni 256 dünya'
stage 66 'Kırmızı takım • yerel ikizler'
stage 67 'Unutma hızının karşılaştırılması'
stage 68 'Uyku, durum ve CPU süresi'
stage 69 'Eşleştirilmiş etki ve belirsizlik'
stage 70 'Kabul ölçütleri ve kayıt'
