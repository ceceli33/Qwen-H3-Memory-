#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "weave.h"
enum {WIRE,RESET,HERE,NEXT,FULL,BLIND,NOCHECK,COVER,ALLPAIRS,WEAVE,ARMS40};
static const char *const armname[]={"WIRE","RESET","HERE","NEXT","FULL","BLIND","NOCHECK","COVER","ALLPAIRS","WEAVE"};
enum {HOME,REWIRE,SILENT,WEAK,NOISE,FAR,MOVE,TESTS};
static const char *const scenario[]={"home","rewire","silent","weak","noise","far","move"};
typedef struct {BWord x[2];signed char y[2];unsigned char coin,ex,draw,blind;} Row;
enum {N=12288,COUNT=192};
typedef struct {Row row[N];int id[3],cut[4];} Tape;
typedef struct {Bridge s;unsigned ext[56];Queue40 checks;} Wide;
static BWord take(BWord *s){
    BWord x=*s;
    x^=x>>12;x^=x<<25;x^=x>>27;
    *s=x;return x*2685821657736338717ull;
}
static int item(BWord x,int t){return ((x>>t)&1u)?1:-1;}
static int truth(BWord x,int id){
    int z=abs(id)-1;return (id>0?1:-1)*item(x,z/64)*item(x,z%64);
}
static void generate(Tape *d,unsigned seed,int m){
    BWord r=seed*6364136223846793005ull+1442695040888963407ull;
    int a=take(&r)%4,b=take(&r)%4,ga=1+take(&r)%15,gb=1+(ga-1+1+take(&r)%14)%15;
    int u=(int)(take(&r)%4),v=(int)(take(&r)%4);
    int sa=(take(&r)&1)?1:-1,sb=(take(&r)&1)?1:-1;
    int A=sa*(1+64*a+4*ga+u),B=sb*(1+64*b+4*gb+v);
    int h=(a+1+(int)(take(&r)%3))%4;
    int local=sa*(1+(a<h?64*a+h:64*h+a));
    int f=4*ga+u,g=4*gb+v;
    int far=sb*(1+64*(f<g?f:g)+(f<g?g:f));
    BWord other=r^0x12f8e31eb9857413ull;
    int j1,j2;
    do j1=4+(int)(take(&other)%60);while(j1/4==ga||j1/4==gb);
    do j2=4+(int)(take(&other)%60);while(j2/4==ga||j2/4==gb||j2/4==j1/4);
    int far2=sa*(1+64*(j1<j2?j1:j2)+(j1<j2?j2:j1));
    d->id[0]=m==HOME?local:A;d->id[1]=m==SILENT?0:B;d->id[2]=d->id[0];
    if(m==FAR||m==NOISE)for(int k=0;k<3;k++)d->id[k]=m==FAR?far:0;
    if(m==MOVE){d->id[0]=far;d->id[1]=far2;d->id[2]=far;}
    d->cut[0]=0;d->cut[1]=3872+take(&r)%449;d->cut[2]=7968+take(&r)%449;d->cut[3]=N;
    int rem=1229,z=0;
    for(int i=0;i<N;i++){
        Row *t=d->row+i;
        if(i==d->cut[z+1])z++;
        t->ex=take(&r)%(unsigned)(N-i)<(unsigned)rem;rem-=t->ex;
        t->draw=take(&r)>>63;t->coin=take(&r)>>63;t->blind=take(&r)>>63;
        for(int j=0;j<2;j++){
            BWord x=t->x[j]=take(&r);
            int p=50+(d->id[z]?truth(x,d->id[z])*(m==WEAK?14:28):0);
            t->y[j]=(int)(take(&r)%100)<p?1:-1;
        }
    }
    if(rem)abort();
}
static inline void train40(Wide *w,int arm,BWord x,int y){
    Bridge *s=&w->s;
    if(arm==WEAVE){pipeline(s,w->ext,&w->checks,x,y);return;}
    if(arm==RESET)s->recent=s->older=0;
    if((arm==HERE||arm==NEXT||arm==FULL||arm==COVER||arm==ALLPAIRS)&&!s->live&&!s->pending&&!b_memory(s))
        search40(s,w->ext,arm==HERE?4:arm==NEXT?8:arm==COVER?16:64,arm==FULL,x,y);
    else b_train(s,x,y);
    if(arm==NOCHECK&&s->pending)b_commit(s);
}
static int pairs_seen(int arm,const Bridge *s){
    if(s->live||s->pending||b_memory(s))return 1;
    return arm==ALLPAIRS?2016:arm==COVER?120:arm==FULL?246:arm==HERE?6:22;
}
static void run(const Tape *d,int m,unsigned seed,int arm){
    Wide w={0};Bridge *s=&w.s;
    for(int z=0;z<3;z++){
        int L=d->cut[z],R=d->cut[z+1],goal=d->id[z];
        int got=0,wrong=0,wins=0,tail=0,early=0,cost=0,opens=0,first=R-L;
        int probes=0,remote=0,explore=0,cutwins=0,cutchanges=0,ret=0;
        for(int i=L;i<R;i++){
            const Row *r=d->row+i;
            int id=b_link(s),hit=goal&&id==goal;
            if(hit&&first==R-L)first=i-L;
            got+=hit;wrong+=id&&!hit;remote+=id&&(abs(id)-1)%64>=4;
            int a=b_pick(s,r->x[0],r->x[1],r->coin,r->ex,r->draw);
            int y=r->y[a],win=y>0;
            wins+=win;explore+=r->ex;
            if(i-L<512)early+=win;
            if(i>=R-1024){
                tail+=win;
                int blocked=id&&(abs(id)-1)%64>=4;
                int alt=blocked&&!r->ex?r->coin:a;
                cutwins+=r->y[alt]>0;cutchanges+=a!=alt;
            }
            if(arm==WEAVE&&!s->live){
                probes++;
                if(s->n==31)cost+=120+!!b_memory(s)+!!w.checks.id[0]+!!w.checks.id[1]+!!w.checks.id[2];
            }else if(!s->live&&!s->pending&&!b_memory(s))probes++;
            if(s->n==31&&(arm!=WEAVE||s->live))cost+=pairs_seen(arm,s);
            int cached=arm==WEAVE?(w.checks.id[2]&&(w.checks.id[2]==s->recent||w.checks.id[2]==s->older)):s->warm;
            train40(&w,arm,r->x[a],arm==BLIND?(r->blind?1:-1):y);
            if(!id&&s->live){opens++;ret+=cached;}
        }
        int n=R-L;
        printf("%u,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
            seed,scenario[m],armname[arm],z,n,goal,s->live,goal?s->live==goal:!s->live,got,wrong,remote,
            wins,early,tail,first,opens,ret,probes,cost,explore,cutwins,cutchanges,goal?((abs(goal)-1)%64)/4:-1);
    }
}
static inline unsigned timed(const Tape *d,int arm){
    Wide w={0};unsigned h=1;
    for(int i=0;i<N;i++){
        const Row *r=d->row+i;
        int a=b_pick(&w.s,r->x[0],r->x[1],r->coin,r->ex,r->draw);
        train40(&w,arm,r->x[a],r->y[a]);h=(h*1664525u)^(unsigned)(a+1);
    }
    return h+(unsigned)w.s.live;
}
static inline unsigned dispatch40(const Tape *p,int arm){
    switch(arm){
#define ROUTE(M) case M:return timed(p,M)
        ROUTE(WIRE);ROUTE(RESET);ROUTE(HERE);ROUTE(NEXT);
        ROUTE(FULL);ROUTE(COVER);ROUTE(ALLPAIRS);ROUTE(WEAVE);
#undef ROUTE
        default:abort();
    }
}
static volatile unsigned sink40;
static void speed(unsigned start,int mode){
    static Tape d[14];
    for(int i=0;i<14;i++)generate(&d[i],start+i,mode<0?i%TESTS:mode);
    /* Off the clock, compare against the requested arm on each input. */
    for(int i=0;i<14;i++)for(int arm=0;arm<ARMS40;arm++){
        if(arm==BLIND||arm==NOCHECK)continue;
        if(dispatch40(d+i,arm)!=timed(d+i,arm))abort();
    }
    puts("pass,arm,ns,allocated,checksum");
    for(int j=-1;j<11;j++)for(int k=0;k<8;k++){
        int arm=(int[]){WIRE,RESET,HERE,NEXT,FULL,COVER,ALLPAIRS,WEAVE}[(j+8+k)%8];unsigned h=0;
        clock_t t=clock();
        for(int n=0;n<2;n++)for(int i=0;i<14;i++){
            const Tape *p=d+((i+n)%14);
            h+=dispatch40(p,arm);
        }
        sink40=h;
        if(j>=0)printf("%d,%s,%.6f,%zu,%u\n",j,armname[arm],1.e9*(clock()-t)/CLOCKS_PER_SEC/(28.*N),arm==WEAVE?sizeof(Weave):arm==COVER?sizeof(Cover):arm==FULL||arm==ALLPAIRS?sizeof(Dense40):sizeof(Bridge),h);
    }
}
int main(int argc,char **argv){
    if(argc!=3)return 1;
    unsigned start=(unsigned)strtoul(argv[1],0,10);
    if(!strcmp(argv[2],"time")){speed(start,-1);return 0;}
    if(!strcmp(argv[2],"moving")){speed(start,MOVE);return 0;}
    int cnt=atoi(argv[2]);static Tape d;
    puts("seed,scene,arm,phase,n,goal,last,correct,hit,wrong,remote,wins,early512,tail1024,delay,opens,cached,scan_steps,pair_blocks,explore,cutwins,cutchanges,group");
    for(int i=0;i<cnt;i++)for(int m=0;m<TESTS;m++){
        generate(&d,start+i,m);
        for(int j=0;j<ARMS40;j++)run(&d,m,start+i,j);
    }
    return 0;
}
