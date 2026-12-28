#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include "adapt.h"
enum {N=4096, ROOTS=192, NC=4, NA=8, RUNS=11, TAPES=16};
enum {FIXED,SPEED,LEVEL,BOTH,FASTHIGH,SLOWLOW,FASTLOW,MIDDLE};
static const char *name[NA]={"fixed","speed","level","both","fast_high","slow_low","fast_low","middle"};
static const char *scene[NC]={"stable","weak","switch","noise"};
typedef struct {signed char tie,sign,early; unsigned char u[2];} Row;
typedef struct {Row t[N];} World;
typedef struct {int wins,open,wrong,early,first,quick,lo; unsigned digest;} Stat;
static unsigned rnd(unsigned *s){
    unsigned v=*s; v^=v<<13; v^=v>>17;v^=v<<5;return *s=v;
}
static void prepare(World *w,unsigned seed,int mode){
    unsigned r=seed*2654435761u,t=r^0x892d61bdu;
    if(!t)t=1;
    int sign=(rnd(&t)&1)?1:-1,at=96+(int)(rnd(&t)%129),left=0;
    for(int i=0;i<N;i++){
        if(mode==2&&i==at){
            sign=-sign;at+=96+(int)(rnd(&t)%129);left=32;
        }
        Row *p=w->t+i;
        p->sign=(signed char)sign;
        p->early=(signed char)(left>0);
        if(left)left--;
        p->tie=(signed char)((rnd(&r)>>31)?1:-1);
        p->u[0]=(unsigned char)(rnd(&r)%100);
        p->u[1]=(unsigned char)(rnd(&r)%100);
    }
}
static inline int outcome(const Row *p,int x,int effect){
    return (int)p->u[x>0]<50+effect*x*p->sign?1:-1;
}
/* Compile a specialized runner for each arm. No trace of the evaluator's
   sign, change flags, alternative outcome or clock enters the model. */
static inline Stat run(const World *w,int mode,int a,int audit){
    ABase s={0};ASpeed hs={0};ALevel ls={0};
    ASpeed *h=a==BOTH||a==SPEED?&hs:NULL;
    ALevel *l=a==BOTH||a==LEVEL?&ls:NULL;
    int d=a==FASTLOW||a==FASTHIGH?2:a==MIDDLE?4:8;
    int c=a==FASTLOW||a==SLOWLOW?5:a==MIDDLE?12:18;
    int effect=mode==3?0:mode==1?10:26;
    Stat m={0};
    for(int i=0;i<N;i++){
        const Row *p=w->t+i;
        int x=a_pick(&s,p->tie),y=outcome(p,x,effect);
        if(audit){
            m.wins+=y>0;m.open+=s.opinion!=0;
            m.wrong+=s.opinion&&x!=p->sign;
            m.early+=p->early;m.first+=p->early&&(y>0);
            m.quick+=h?a_fast(h):d==2;m.lo+=l?a_threshold(l)==5:c==5;
        }
        a_update(&s,h,l,d,c,x,y);
        m.digest=m.digest*33u+(unsigned)(3*x+y+4);
    }
    return m;
}
static Stat execute(const World *w,int mode,int a,int audit){
#define CASE(j) case j: return audit ? run(w,mode,j,1) : run(w,mode,j,0)
    switch(a){
        CASE(FIXED);CASE(SPEED);CASE(LEVEL);CASE(BOTH);CASE(FASTHIGH);
        CASE(SLOWLOW);CASE(FASTLOW);CASE(MIDDLE);
        default:abort();
    }
#undef CASE
}
static size_t bytes(int a){
    return sizeof(ABase)+(a==SPEED||a==BOTH?sizeof(ASpeed):0)
                        +(a==LEVEL||a==BOTH?sizeof(ALevel):0);
}
static volatile unsigned sink;
static void bench(unsigned seed,double *ns){
    static World w[TAPES];double times[NA][RUNS];
    for(int i=0;i<TAPES;i++)prepare(w+i,seed+(unsigned)i,i%NC);
    for(int pass=-1;pass<RUNS;pass++)for(int j=0;j<NA;j++){
        int a=(j+pass+NA)%NA;
        unsigned acc=0;clock_t start=clock();
        for(int k=0;k<8;k++)for(int i=0;i<TAPES;i++){
            int z=(i+k)%TAPES;
            acc+=execute(w+z,z%NC,a,0).digest;
        }
        sink=acc;
        clock_t dt=clock()-start;
        if(pass>=0)times[a][pass]=1.e9*dt/(CLOCKS_PER_SEC*8.*TAPES*N);
    }
    for(int a=0;a<NA;a++){
        for(int i=1;i<RUNS;i++)for(int j=i;j>0&&times[a][j]<times[a][j-1];j--){
            double t=times[a][j];times[a][j]=times[a][j-1];times[a][j-1]=t;
        }
        ns[a]=times[a][RUNS/2];
    }
}
int main(int argc,char **argv){
    if(argc!=2)return 2;
    char *end;unsigned long start=strtoul(argv[1],&end,10);
    if(!start||*end||start>4294967295UL-ROOTS)return 2;
    double ns[NA];bench((unsigned)start,ns);
    puts("seed,scene,arm,reward,open,net,wrong,first32,early_n,fast_rate,low_rate,bytes,ns_per_step,checksum");
    static World w;
    for(unsigned z=0;z<ROOTS;z++)for(int m=0;m<NC;m++){
        unsigned seed=(unsigned)start+z;prepare(&w,seed,m);
        for(int a=0;a<NA;a++){
            Stat v=execute(&w,m,a,1);
            if(!z&&v.digest!=execute(&w,m,a,0).digest)return 3;
            printf("%u,%s,%s,%.7f,%.7f,%.7f,%.7f,%.7f,%d,%.7f,%.7f,%zu,%.5f,%u\n",
                seed,scene[m],name[a],100.*v.wins/N,100.*v.open/N,
                100.*(v.wins-v.open/16.)/N,m==3?-1.:100.*v.wrong/N,
                v.early?100.*v.first/v.early:-1.,v.early,100.*v.quick/N,
                100.*v.lo/N,bytes(a),ns[a],v.digest);
        }
    }
    return 0;
}
