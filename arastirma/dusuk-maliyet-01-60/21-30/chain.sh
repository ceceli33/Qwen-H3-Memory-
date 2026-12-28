#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LC_ALL=C
out=${1:-"run_$$"}
mkdir "$out"
b="$out/bin";mkdir "$b"
log(){ printf '%s\n' "$*"|tee -a "$out/flow.log"; }
stage(){
 log "$1 başladı • $2"
 case "$1" in
 21) sha256sum -c plan.sha256 code.sha256 > "$out/source.log"
     gcc --version > "$out/compiler.txt"
     gcc -std=c11 -O3 -nostdinc -nostdlib -ffreestanding -fno-builtin -fno-stack-protector -c core30.c -o "$b/core.o"
     nm -u "$b/core.o" > "$out/imports.txt";test ! -s "$out/imports.txt"
     size "$b/core.o" > "$out/size.txt"
     for app in study unit red30 evidence scale30 return;do gcc -std=c11 -O3 -Wall -Wextra -Werror "$app.c" -o "$b/$app";done;;
 22) "$b/unit" > "$out/unit.csv"
     "$b/return" eval 193351 12 > "$b/reference"
     "$b/study" 193351 12 > "$b/replay"
     awk -F, 'NR==FNR{if($3=="fast"||$3=="off"){k=$1","$2","toupper($3);x[k]=$4;e[k]=$5;p[k]=$6}next}
        ($3=="FAST"||$3=="OFF")&&$2!~/trap|burst/{
          k=$1","$2","$3;if(!(k in x)||($4-x[k])^2+($5-e[k])^2+($6-p[k])^2>1e-14)exit 1
          m++}END{if(m!=168)exit 2;print "rows";print m}' "$b/reference" "$b/replay" > "$out/replay.csv";;
 23) "$b/study" 6211001 192 > "$out/raw1.csv";;
 24) "$b/study" 7211001 192 > "$out/raw2.csv";;
 25) for i in 1 2;do
     awk -f summary.awk "$out/raw$i.csv" > "$out/summary$i.csv"
     test "$(wc -l < "$out/summary$i.csv")" -eq 131
     awk -f pairs.awk "$out/raw$i.csv" > "$out/diff$i.csv"
     done;;
 26) "$b/red30" > "$out/red_dev.csv"
     "$b/red30" new > "$out/red.csv"
     "$b/evidence" > "$out/evidence.csv"
     test "$(wc -l < "$out/evidence.csv")" -eq 33
     awk -f red.awk "$out/red.csv" > "$out/stress.csv";;
 27) gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all red30.c -o "$b/redcheck"
     "$b/redcheck" new > "$b/checked"
     cmp "$out/red.csv" "$b/checked"
     gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all study.c -o "$b/check"
     "$b/check" 193351 12 > "$b/test"
     cmp "$b/replay" "$b/test"
     gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all evidence.c -o "$b/evcheck"
     "$b/evcheck" > "$b/ev"
     cmp "$out/evidence.csv" "$b/ev"
     echo PASS > "$out/ubsan.txt";;
 28) "$b/scale30" 8301201 > "$out/scale.csv"
     test "$(wc -l < "$out/scale.csv")" -eq 55;;
 29) for i in 1 2;do
      "$b/study" "$((5211001+i*1000000))" time > "$out/clock$i.csv"
      awk -f cpu.awk "$out/clock$i.csv" > "$out/cpu$i.csv"
     done;;
 30) for i in 1 2;do
      awk -f verdict.awk "$out/summary$i.csv" "$out/cpu$i.csv" > "$out/verdict$i.csv"
      cat "$out/verdict$i.csv"
      sed -e 's/,LEARN,/,ORIGINAL,/' -e 's/,CLOCK,/,LEARN,/' "$out/summary$i.csv" > "$b/alt"
      sed -e 's/^LEARN,/ORIGINAL,/' -e 's/^CLOCK,/LEARN,/' "$out/cpu$i.csv" > "$b/time"
      awk -f verdict.awk "$b/alt" "$b/time" > "$out/extra_verdict$i.csv"
     done
     cat "$out/stress.csv"
     (cd "$out";sha256sum ./*.csv > results.sha256);;
 esac
 log "$1 tamamlandı"
}
stage 21 'Dondurulmuş kaynaklar ve bağımsız C çekirdeği'
stage 22 'Önceki sürüm ve eşli dünya denetimleri'
stage 23 'İlk 192 dünya'
stage 24 'İkinci 192 dünya'
stage 25 'Ödül, müdahale ve kör karşılaştırmalar'
stage 26 'Kırmızı takım ve iki katmanlı düzeltme'
stage 27 'Ayrı derleme ve tanımsız davranış denetimi'
stage 28 '4–256 işarette yerel bellek ve adresleme'
stage 29 'Seçim ve güncelleme süreleri'
stage 30 'Önceden belirlenen kararlar ve arşiv denetimi'
