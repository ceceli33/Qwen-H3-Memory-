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
 41) sha256sum -c plan.sha256 scripts.sha256 > "$out/source.log"
     gcc --version > "$out/compiler.txt"
     gcc -std=c11 -O3 -ffreestanding -fno-builtin -fno-stack-protector -nostdinc -nostdlib -c core.c -o "$b/core.o"
     nm -u "$b/core.o" > "$out/imports.txt";test ! -s "$out/imports.txt"
     size "$b/core.o" > "$out/size.txt"
     for a in study checks red50 contact50 evidence50;do gcc -std=c11 -Wall -Wextra -Werror -O3 "$a.c" -o "$b/$a";done;;
 42) "$b/checks" > "$out/checks.csv"
     gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all study.c -o "$b/safe"
     "$b/safe" 343412 4 > "$b/s";"$b/study" 343412 4 > "$b/t";cmp "$b/s" "$b/t";echo OK > "$out/ubsan.txt";;
 43) "$b/contact50" > "$out/contacts.csv";;
 44) "$b/evidence50" > "$out/evidence.csv";;
 45) "$b/study" 41500101 192 > "$out/raw1.csv";;
 46) "$b/study" 42500101 192 > "$out/raw2.csv";;
 47) "$b/red50" > "$out/red.csv";;
 48) for i in 1 2;do "$b/study" "$((40500101+i*1000000))" time > "$out/time$i.csv";done;;
 49) for i in 1 2;do
       awk -f summarize.awk "$out/raw$i.csv" > "$out/summary$i.csv"
       awk -f diff.awk "$out/raw$i.csv" > "$out/diff$i.csv"
       awk -f cpu.awk "$out/time$i.csv" > "$out/cpu$i.csv"
     done;;
 50) for i in 1 2;do
       awk -f verdict.awk "$out/summary$i.csv" "$out/cpu$i.csv" > "$out/verdict$i.csv"
       cat "$out/verdict$i.csv"
     done
     (cd "$out";sha256sum ./*.csv > results.sha256);;
 esac
 log "$1 tamamlandı"
}
stage 41 'Kaynak denetimi ve C çekirdeği'
stage 42 'Sıra, adres, kopuk ağlar ve derleme eşliği'
stage 43 'İlk uzak temas ve büyüyen ağlar'
stage 44 'Zayıf ve geçici kanıt'
stage 45 'Ana ağ, ilk 192 dünya'
stage 46 'Ana ağ, yeni 192 dünya'
stage 47 'Kırmızı takım ve kopyalar'
stage 48 'İşlem süresi ve durum boyutu'
stage 49 'Eşleştirilmiş farklar ve özetler'
stage 50 'Karar ve kayıt'
