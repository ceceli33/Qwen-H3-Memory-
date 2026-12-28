#!/bin/sh
# Post hoc. Only change the strength of MOVE's reward, keep the same draws.
set -eu
cd "$(dirname "$0")"
export LC_ALL=C
out=${1:-extra_$$}
mkdir "$out"
mkdir "$out/bin"
for d in 14 21 28;do
    sed "s/(m==WEAK?14:28)/(m==MOVE?$d:(m==WEAK?14:28))/" worlds.c > "$out/bin/stream.c"
    grep -Fq "m==MOVE?$d" "$out/bin/stream.c"
    cat > "$out/bin/test.c" <<'C'
#define main disabled_main
#include "stream.c"
#undef main
int main(void){
    static Tape tape;
    for(unsigned i=19311001;i<19311193;i++){
        generate(&tape,i,MOVE);
        run(&tape,MOVE,i,WEAVE);
        run(&tape,MOVE,i,ALLPAIRS);
    }
    return 0;
}
C
    gcc -I. -O3 -std=c11 -Wall -Wextra -Werror "$out/bin/test.c" -o "$out/bin/test"
    f="$out/move$((d+50)).csv"
    sed -n 's/^ *puts("\(seed,scene,.*\)");$/\1/p' worlds.c > "$f"
    "$out/bin/test" >> "$f"
    test "$(wc -l < "$f")" = 1153
done
awk -F, 'BEGIN{OFS=",";print "file,arm,n,a,b,return,all,tail_b_pct,mean_delay_b"}
FNR==1{next}
{key=FILENAME OFS $3;if($4==0){ok=1;n[key]++}ok=ok&&$8;c[key,$4]+=$8
if($4==1){tail[key]+=$14;delay[key]+=$15}
if($4==2)all[key]+=ok}
END{for(k in n){if(n[k]!=192)exit 2;print k,n[k],c[k,0],c[k,1],c[k,2],all[k],tail[k]/n[k]/10.24,delay[k]/n[k]}}' "$out"/move*.csv > "$out/extra.csv"
cat "$out/extra.csv"
(cd "$out";sha256sum ./*.csv > results.sha256)
