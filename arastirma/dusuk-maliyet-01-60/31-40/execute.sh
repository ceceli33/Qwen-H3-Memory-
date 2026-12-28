#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LC_ALL=C
out=${1:-"run_$$"}
mkdir "$out"
b="$out/bin";mkdir "$b"
log(){ printf '%s\n' "$*" | tee -a "$out/flow.log"; }
stage(){
 log "$1 başladı • $2"
 case "$1" in
 31) sed 's@  worlds.c$@  worlds.pre@' plan.sha256 | sha256sum -c - > "$out/source.log"
     sha256sum -c scripts.sha256 >> "$out/source.log"
     gcc --version > "$out/compiler.txt"
     gcc -O3 -std=c11 -ffreestanding -fno-builtin -fno-stack-protector -nostdinc -nostdlib -c kernel40.c -o "$b/k.o"
     nm -u "$b/k.o" > "$out/imports.txt";test ! -s "$out/imports.txt"
     size "$b/k.o" > "$out/size.txt"
     for app in worlds check40 adapt red40 benchclock;do gcc -std=c11 -O3 -Wall -Wextra -Werror "$app.c" -o "$b/$app";done
     gcc -std=c11 -O3 -march=native -Wall -Wextra -Werror benchclock.c -o "$b/native";;
 32) "$b/check40" > "$out/unit.csv"
     for app in worlds red40;do gcc -std=c11 -O2 -fsanitize=undefined -fno-sanitize-recover=all "$app.c" -o "$b/check$app";done
     "$b/checkworlds" 18591 5 > "$b/a"
     "$b/worlds" 18591 5 > "$b/b";cmp "$b/a" "$b/b"
     "$b/checkred40" 470144 > "$b/a"
     "$b/red40" 470144 > "$b/b";cmp "$b/a" "$b/b"
     echo PASS > "$out/ubsan.txt";;
 33) "$b/worlds" 11311001 192 > "$out/raw1.csv";;
 34) "$b/worlds" 12311001 192 > "$out/raw2.csv";;
 35) for i in 1 2;do "$b/red40" "$((16311001+i*1000000))" > "$out/red$i.csv";done;;
 36) for i in 1 2;do "$b/adapt" "$((14311001+i*1000000))" > "$out/adapt$i.csv";done;;
 37) for i in 1 2;do
        "$b/benchclock" "$((12311001+i*1000000))" > "$out/clock$i.csv"
        "$b/native" "$((12311001+i*1000000))" > "$out/native$i.csv"
        for f in clock native;do cut -d, -f1-11,15-16 "$out/$f$i.csv" > "$b/$f.cols";done
        cmp "$b/clock.cols" "$b/native.cols"
     done;;
 38) for i in 1 2;do for m in time moving;do
        "$b/worlds" "$((10311001+i*1000000))" "$m" > "$out/$m$i.csv"
     done;done;;
 39) for i in 1 2;do
      awk -f summary.awk "$out/raw$i.csv" > "$out/bridge$i.csv"
      awk -f paired.awk "$out/raw$i.csv" > "$out/effects$i.csv"
      awk -f adapt.awk "$out/adapt$i.csv" > "$out/learn$i.csv"
      awk -f cpu.awk "$out/time$i.csv" "$out/moving$i.csv" > "$out/cpu$i.csv"
     done;;
 40) for i in 1 2;do
      awk -f verdict.awk "$out/bridge$i.csv" "$out/cpu$i.csv" "$out/red$i.csv" "$out/learn$i.csv" "$out/clock$i.csv" "$out/native$i.csv" > "$out/verdict$i.csv"
      cat "$out/verdict$i.csv"
     done
     (cd "$out";sha256sum ./*.csv > results.sha256);;
 esac
 log "$1 tamamlandı"
}
stage 31 'Kaynak denetimi ve bağımsız çekirdek'
stage 32 '2.016 işaret çifti, sızma ve eşlik'
stage 33 'Gizli uzak bağlantılar, birinci küme'
stage 34 'Bağımsız ikinci küme'
stage 35 'Yanlış inanç ve kopya işaretler'
stage 36 'Unutma hızı ile güven eşiği'
stage 37 'CLOCK ile QUICK işlem süreleri'
stage 38 'Bağlantı arama maliyeti'
stage 39 'Aynı dünyalarda farklar ve özetler'
stage 40 'Kabul ölçütleri ve kayıt'
