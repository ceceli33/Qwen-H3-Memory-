/* QHM 51-60. Independent wake-up diagnostic. No dependency on the main model. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>

enum { MAXN=256, SLOTS=16, WINDOWS=24, WORLDS=128, BITS=4 };
enum { FIXED, RANDOM, WATCH, ALL, ARMS };
enum { SIGNAL, LOST, SILENT, INVERT, SCENES };
static const char *const arm[ARMS]={"fixed","random","watch","always"};
static const char *const scene[SCENES]={"signal","half_lost","silent","inverted"};
typedef struct { unsigned char used; } Watch;
typedef struct { unsigned long long need,wake,hit,reads,draws,peak; } Stats;
typedef struct { double sum,sq; } Pair;
static uint64_t step(uint64_t *s) {
    uint64_t x=*s;
    x^=x>>12;x^=x<<25;x^=x>>27;*s=x;
    return x*2685821657736338717ull;
}
/* Listener sees only its local four-bit sample and its local time slot. */
static int listen(Watch *w,int t,unsigned bits,Stats *v) {
    if(w->used)return 0;
    if(t==SLOTS-1){w->used=1;return 1;}
    v->reads+=BITS;
    unsigned score=0;
    for(int i=0;i<BITS;i++)score+=(bits>>i)&1;
    if(score>=(t<8?4u:3u))w->used=1;
    return w->used;
}
static double root(double x){
    if(x<=0)return 0;
    double r=x>1?x:1;
    for(int i=0;i<32;i++)r=(r+x/r)*.5;
    return r;
}
static void trial(int n,int scenario,unsigned seed,Stats *tot,Pair *delta) {
    uint64_t r=seed*6364136223846793005ull+1442695040888963407ull;
    uint64_t u=r^0x35263f7c6d2b19a7ull;
    Stats local[ARMS]={{0}};
    for(int win=0;win<WINDOWS;win++){
        unsigned burst[ARMS][SLOTS]={{0}};
        for(int node=0;node<n;node++){
            Watch w={0};
            int slot=(int)(step(&u)>>60);
            local[RANDOM].draws++;
            for(int t=0;t<SLOTS;t++){
                int need=(step(&r)>>59)==0;
                int lost=(int)(step(&r)>>63);
                /* P(high bit): 41/64 when needed, 23/64 otherwise. */
                int on=need;
                if(scenario==INVERT)on=!need;
                if(scenario==SILENT||(scenario==LOST&&lost))on=0;
                unsigned bits=0;
                for(int b=0;b<BITS;b++)
                    bits|=(unsigned)((step(&r)>>58)<(on?41u:23u))<<b;
                int fire[ARMS]={t==node%SLOTS,t==slot,listen(&w,t,bits,&local[WATCH]),1};
                for(int a=0;a<ARMS;a++){
                    local[a].need+=need;
                    local[a].wake+=fire[a];
                    local[a].hit+=need&&fire[a];
                    burst[a][t]+=(unsigned)fire[a];
                }
            }
            if(!w.used)abort();
        }
        for(int a=0;a<ARMS;a++)for(int t=0;t<SLOTS;t++)
            if(local[a].peak<burst[a][t])local[a].peak=burst[a][t];
    }
    for(int a=0;a<ARMS;a++){
        Stats l=local[a];
        if(!l.need||l.wake!=(unsigned)(n*WINDOWS*(a==ALL?SLOTS:1))||
           l.hit>l.need||l.hit>l.wake||l.need!=local[ALL].hit)abort();
        tot[a].need+=l.need;tot[a].wake+=l.wake;tot[a].hit+=l.hit;
        tot[a].reads+=l.reads;tot[a].draws+=l.draws;tot[a].peak+=l.peak;
        double d=100.*((double)l.hit-(double)local[RANDOM].hit)/l.need;
        delta[a].sum+=d;delta[a].sq+=d*d;
    }
}
int main(void) {
    puts("n,scene,arm,first_seed,worlds,steps_per_node,needs,wakes,hits,missed,false_wakes,recall_pct,precision_pct,mean_peak,bit_reads,rng_draws,proxy_cost_pct,paired_pp,lo95,hi95");
    for(int n=16;n<=MAXN;n*=4)for(int sc=0;sc<SCENES;sc++){
        Stats s[ARMS]={{0}};Pair d[ARMS]={{0}};
        unsigned first=56130001u+n*1000u;
        for(int j=0;j<WORLDS;j++)trial(n,sc,first+j,s,d);
        for(int a=0;a<ARMS;a++){
            Stats x=s[a];double mean=d[a].sum/WORLDS;
            double ci=1.96*root((d[a].sq-d[a].sum*mean)/(WORLDS*(WORLDS-1)));
            double ticks=(double)n*WINDOWS*SLOTS*WORLDS;
            double cost=(64.*x.wake+x.reads+x.draws+(a==ALL?0:ticks))/(64.*ticks);
            printf("%d,%s,%s,%u,%d,%d,%llu,%llu,%llu,%llu,%llu,%.5f,%.5f,%.3f,%llu,%llu,%.5f,%.5f,%.5f,%.5f\n",
                n,scene[sc],arm[a],first,WORLDS,WINDOWS*SLOTS,x.need,x.wake,x.hit,
                x.need-x.hit,x.wake-x.hit,100.*x.hit/x.need,100.*x.hit/x.wake,
                (double)x.peak/WORLDS,x.reads,x.draws,100.*cost,mean,mean-ci,mean+ci);
        }
    }
    return 0;
}
