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
 81) sha256sum -c plan.sha256 scripts.sha256 > "$out/source.log"
     gcc --version > "$out/compiler.txt"
     gcc -std=c11 -O3 -ffreestanding -fno-builtin -fno-stack-protector -nostdinc -nostdlib -c core.c -o "$b/core.o"
     nm -u "$b/core.o" > "$out/imports.txt";test ! -s "$out/imports.txt"
     size "$b/core.o" > "$out/size.txt"
     for a in study red90 route90 retain90;do gcc -std=c11 -O3 -Wall -Wextra -Werror "$a.c" -o "$b/$a";done;;
 82) "$b/study" 903001 check > "$out/checks.csv"
     test "$(wc -l < "$out/checks.csv")" -eq 183
     gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all study.c -o "$b/safe"
     "$b/safe" 903002 2 > "$b/s";"$b/study" 903002 2 > "$b/t";cmp "$b/s" "$b/t";echo OK > "$out/ubsan.txt";;
 83) "$b/red90" > "$out/red.csv";test "$(wc -l < "$out/red.csv")" -eq 241;;
 84) "$b/retain90" > "$out/retain.csv";test "$(wc -l < "$out/retain.csv")" -eq 20481;;
 85) "$b/route90" > "$out/route.csv";test "$(wc -l < "$out/route.csv")" -eq 36865;;
 86|87) i=$(($1-85));seed=$((80910001+i*1000000))
     "$b/study" "$seed" gates > "$out/gates$i.csv"
     "$b/study" "$seed" 48 > "$out/raw$i.csv";;
 88) for i in 1 2;do
      "$b/study" "$((80910001+i*1000000))" time > "$out/time$i.csv" 2> "$out/cal$i.txt"
      awk -f cpu.awk "$out/time$i.csv" > "$out/cpu$i.csv"
     done;;
 89) for i in 1 2;do
       awk -f summary.awk "$out/raw$i.csv" > "$out/summary$i.csv"
       awk -f paired.awk "$out/raw$i.csv" > "$out/diff$i.csv"
     done;;
 90) for i in 1 2;do
       awk -f verdict.awk "$out/diff$i.csv" "$out/cpu$i.csv" > "$out/verdict$i.csv"
       cat "$out/verdict$i.csv"
     done
     (cd "$out";sha256sum ./*.csv ./*.txt > results.sha256);;
 esac
 log "$1 tamamlandı"
}
stage 81 'Kaynak bütünlüğü ve bağımsız C çekirdeği'
stage 82 'Karar öncesi bilgi ve sıra etkisi'
stage 83 'Kırmızı takım • hangi taraf bozuldu?'
stage 84 'Beceri koruma ve geri dönüş'
stage 85 'Merkezi taramasız uzak eş arama'
stage 86 '16 ve 64 grup • ilk 48 dünya'
stage 87 '16 ve 64 grup • yeni 48 dünya'
stage 88 'İşlemci süresi ve yerel durum boyutu'
stage 89 'Eşli farklar, bütçe ve belirsizlik'
stage 90 'Karar ölçütleri ve kayıt'
