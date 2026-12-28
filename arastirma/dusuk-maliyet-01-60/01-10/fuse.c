/* gcc -O3 -std=c11 -Wall -Wextra -Werror -march=native fuse.c -o fuse */
#include <stdio.h>
#include <time.h>
#include "fuse.h"
/* Akış üretiminin süresi iki tarafa da dahil. Bir satırın üstüne yazılır.
   Derleyicinin tüketiciyi üretici ile birleştirmemesi için ayrı çağrı. */
typedef struct {unsigned state;} source;
typedef void (*provider)(source *,fsign *,unsigned);
static void next(source *s,fsign *x,unsigned n){
    unsigned r=s->state;
    for(unsigned i=0;i<=n;i++){
        r^=r<<13;r^=r>>17;r^=r<<5;
        x[i]=(fsign)(2*(int)(r>>31)-1);
    }
    s->state=r;
}
static provider volatile read_row=next;
/* Skaler ve paket kolu yalnız tek satır ve kendi boyutuna göre ayrılmış
   bir çalışma alanı kullanır. Çıktı, adres ve işaretli puandan ibarettir. */
typedef winner (*runner)(source *,unsigned);
static winner scalar(source *s,unsigned n){
    fsign v[fcount(n)],x[n+1];
    for(unsigned i=0;i<fcount(n);i++)v[i]=0;
    for(unsigned r=0;r<32;r++){
        read_row(s,x,n);
        fscalar_row(v,x,n);
    }
    return fscalar_end(v,n);
}
static winner packed(source *s,unsigned n){
    unsigned v[n+1];
    fsign x[n+1];
    for(unsigned i=0;i<=n;i++)v[i]=0;
    for(unsigned r=0;r<32;r++){
        read_row(s,x,n);
        fpacked_row(v,x,n);
    }
    return fpacked_end(v,n);
}
static runner volatile run[2]={scalar,packed};
static volatile unsigned sink;
/* Süre dışında her iki kolda aynı akışın her blok sonucunu doğrudan karşılaştır.
   Süre içinde iki kol da bu akışı aynı tohumla birbirinden bağımsız üretir. */
static unsigned verify(unsigned n,unsigned blocks,unsigned seed,unsigned *tag){
    source a={seed},b={seed};
    unsigned mismatch=0,h=0;
    for(unsigned i=0;i<blocks;i++){
        winner u=run[0](&a,n),v=run[1](&b,n);
        mismatch+=(u.index!=v.index || u.score!=v.score || a.state!=b.state);
        h=65599u*h+u.index*65u+(unsigned)(u.score+32);
    }
    *tag=h;
    return mismatch;
}
static int ties(unsigned n){
    /* Tüm sütunlar -1. Tüm mutlak puanlar 32, ilk puan +32. */
    source a={0},b={0};
    winner u=run[0](&a,n),v=run[1](&b,n);
    if(u.index || v.index || u.score!=32 || v.score!=32)return 0;
    /* Sabit x ve dengeli y ile bütün puanlar sıfır. */
    fsign x[n+1],s[fcount(n)];
    unsigned p[n+1];
    for(unsigned i=0;i<fcount(n);i++)s[i]=0;
    for(unsigned i=0;i<=n;i++){x[i]=1;p[i]=0;}
    for(unsigned i=0;i<32;i++){
        x[n]=(i<16)?1:-1;
        fscalar_row(s,x,n);fpacked_row(p,x,n);
    }
    u=fscalar_end(s,n);v=fpacked_end(p,n);
    return !(u.index||v.index||u.score||v.score);
}
int main(void){
    puts("n,repeat,position,arm,blocks,features,work_bytes,output_bytes,ns_block,checksum,row_bytes,mismatch");
    for(unsigned n=4;n<=64;n*=2){
        if(!ties(n))return 1;
        unsigned m=fcount(n),blocks=64*((18000000u/(32*m)+63)/64);
        for(unsigned r=0;r<8;r++){
            unsigned seed=0x319ef1c1u+n*421u+r*7157u,expected;
            unsigned bad=verify(n,blocks,seed,&expected);
            if(bad)return 2;
            for(unsigned pos=0;pos<2;pos++){
                unsigned arm=(pos+r)&1u;
                source stream={seed};
                unsigned h=0;
                clock_t start=clock();
                for(unsigned i=0;i<blocks;i++){
                    winner u=run[arm](&stream,n);
                    h=65599u*h+u.index*65u+(unsigned)(u.score+32);
                }
                clock_t end=clock();
                sink=h;
                if(h!=expected || start==(clock_t)-1 || end<=start)return 3;
                double ns=1.e9*(double)(end-start)/CLOCKS_PER_SEC/blocks;
                printf("%u,%u,%u,%s,%u,%u,%zu,%zu,%.4f,%u,%zu,%u\n",n,r+1,pos+1,
                     arm?"packed":"scalar",blocks,m,
                     arm?sizeof(unsigned[n+1]):sizeof(fsign[m]),sizeof(winner),
                     ns,h,sizeof(fsign[n+1]),bad);
            }
        }
    }
    return 0;
}
