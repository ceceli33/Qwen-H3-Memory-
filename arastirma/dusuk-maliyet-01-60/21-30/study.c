#define main old_main
#include "arena.c"
#undef main
#define QHM30_EMBED
#include "center.h"
#include "evidence.h"
enum {MUTE,ALL,LEARN,COIN8,COIN4,COIN2,PERIOD,TRACE,SHAM,BLOCK8,CENTER,LOCAL,INFO,ARMS};
static const char *names[]={"OFF","FAST","LEARN","COIN8","COIN4","COIN2","PERIOD","TRACE","SHAM","BLOCK8","CENTER","LOCAL","CLOCK"};
static const char *worlds[]={"long","dual","never","dualnever","flip","short","dualshort","trap","dualtrap","burst"};
static const int base[]={2,4,6,7,9,3,5,6,7,6};
static void make30(Tape *d,unsigned seed,int m){
    prepare(d,seed,base[m]);
    if(m<7)return;
    /* Replace only post-boundary rewards on the same options.
       trap: weak opposite relation. burst: two short misleading episodes. */
    unsigned r=seed*747796405u+2891336453u;
    for(int i=d->hi;i<N;i++)for(int a=0;a<2;a++){
        unsigned x=d->t[i].x[a];int t=i-d->hi;
        int v[4];for(int j=0;j<4;j++)v[j]=2*(int)((x>>j)&1)-1;
        int k=d->r-7;
        int old=d->rs*v[k==2?2:1]*v[k==0?2:3];
        int steady=d->qs*v[0]*v[3-k];
        int amp=m==9?(t<32|| (t>=480&&t<512)?22:0):-12;
        int p=50+amp*old+(m==8?17*steady:0)+6*v[0]*((t/77)%2?1:-1);
        d->t[i].y[a]=(int)(next(&r)%100)<p?1:-1;
    }
}
static int is_live(const Fast *f,int j,int sign){
    return f->link[j]==sign&&(f->primary==j+1||f->secondary==j+1);
}
static int policy(const Gate *g,int arm,unsigned rnd,int phase,int i){
    if(arm==ALL)return 1;
    if(arm==MUTE)return 0;
    if(arm==LEARN||arm==SHAM||arm==INFO||arm==CENTER||arm==LOCAL)return g_open(g);
    if(arm==BLOCK8)return (rnd>>29)==0;
    if(arm==PERIOD)return (i+phase)%8==0;
    if(arm==TRACE){
        int j=(int)g->f.transient-1;
        return j>=0&&absq(g->f.trace[j])>=12;
    }
    return (rnd>>29)<(1u<<(arm-COIN8));
}
static void run30(const Tape *d,unsigned seed,int m,int arm){
    Gate g={0}; Fast *f=&g.f;
    int early=0,wins=0,late=0,gap=0,op=0,changed=0,op128=0,change128=0,delta=0;
    int learn=0,sleep=0,once=0,lost=0,id=1,q=1,ever=0,reversed=0,first=-1,post=0,ex=0;
    int positive=0,negative=0,pass=0,wrongdir=0;
    unsigned r=seed*1664525u+1013904223u,blockcoin=0;
    for(int i=0;i<N;i++){
        const Trial *t=d->t+i;
        int relative=i-d->hi,after=relative>=0,start=after&&relative<128;
        int live=is_live(f,d->r,d->rs);
        if(i==d->lo)learn=live;
        if(i>=d->lo){if(!is_live(f,d->q,d->qs))q=0;if(f->link[d->r]!=d->rs)id=0;}
        if(i==d->hi)sleep=learn&&id&&(f->asleep&(1u<<d->r));
        if(after){
            if(live){if(sleep)once=1;if(first<0)first=relative;}
            if(!live&&once)lost=1;
            if(f->link[d->r]&&!(f->asleep&(1u<<d->r)))ever=1;
            if(is_live(f,d->r,-d->rs))reversed=1;
        }
        unsigned u=next(&r);
        if(i%8==0)blockcoin=u;
        int allow=policy(&g,arm,arm==BLOCK8?blockcoin:u,(int)(seed%8),i);
        int off=g_choose(f,t->x[0],t->x[1],t->tie,t->explore,t->draw,0);
        int on=g_choose(f,t->x[0],t->x[1],t->tie,t->explore,t->draw,1);
        int a=allow?on:off;
        if(arm==LEARN&&a!=g_pick(&g,t->x[0],t->x[1],t->tie,t->explore,t->draw))abort();
        int y=t->y[a],win=y>0;
        wins+=win;ex+=t->explore;
        if(after){
            late+=win;post++;
            op+=on!=off;changed+=a!=off;
            if(start){early+=win;op128+=on!=off;change128+=a!=off;}
            /* Only evaluator sees the unchosen reward. No learner input. */
            if(a!=off){
                int v=win-(t->y[off]>0);delta+=v;positive+=v>0;negative+=v<0;
                wrongdir+=(f->transient==d->r+1&&f->lo==route(d->r,d->rs));
            }
            pass+=f->transient&&allow;
        }else if(i>=d->lo)gap+=a!=off;
        if(arm==LEARN)g_train(&g,t->x[a],y);
        else if(arm==INFO)evidence_step(&g,t->x[a],y);
        else if(arm==CENTER||arm==LOCAL)corrected(&g,t->x[a],y,arm==CENTER?1:2);
        else if(arm==SHAM){
            /* Placebo: give the credit learner independent fair agreement bits.
               The canonical FAST learner always gets the actual outcome. */
            unsigned identity=f->transient,mask=f->lo;
            if(identity&&(f->n&7)==7)
                g.credit=(I)(3*g.credit/4+8-2*(int)pop(u&255u));
            fast_update(f,t->x[a],y,1);
            if(identity!=f->transient||mask!=f->lo)g.credit=0;
        }else fast_update(f,t->x[a],y,1);
    }
    q=q&&is_live(f,d->q,d->qs);
    int cycle=id&&once&&!lost&&is_live(f,d->r,d->rs);
    printf("%u,%s,%s,%.9f,%.9f,%.9f,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
        seed,worlds[m],names[arm],100.*wins/N,100.*early/128,100.*late/post,
        op,changed,op128,change128,gap,cycle,q,cycle&&q,ever,reversed,first,ex,delta,positive,negative,pass,wrongdir,post,learn);
}
static unsigned timed30(const Tape *d,int a){
    Gate g={0};unsigned h=1;
    for(int i=0;i<N;i++){
        const Trial *t=&d->t[i];
        int j=(a==LEARN||a==CENTER||a==LOCAL||a==INFO)?g_pick(&g,t->x[0],t->x[1],t->tie,t->explore,t->draw):
            g_choose(&g.f,t->x[0],t->x[1],t->tie,t->explore,t->draw,a==ALL);
        int y=t->y[j];if(a==LEARN)g_train(&g,t->x[j],y);
        else if(a==INFO)evidence_step(&g,t->x[j],y);
        else if(a==CENTER||a==LOCAL)corrected(&g,t->x[j],y,a==CENTER?1:2);
        else fast_update(&g.f,t->x[j],y,1);
        h=h*33u+(unsigned)j;
    }
    return h+g.f.lo;
}
static void speed30(unsigned start){
    static Tape d[20];
    for(int i=0;i<20;i++)make30(d+i,start+i,i%10);
    puts("round,arm,ns,bytes,checksum");
    int ids[]={MUTE,ALL,LEARN,CENTER,LOCAL,INFO};
    for(int k=-1;k<15;k++)for(int j=0;j<6;j++){
        int a=ids[(j+k+6)%6];unsigned h=0;
        clock_t t=clock();
        for(int b=0;b<7;b++)for(int i=0;i<20;i++){
            const Tape *p=d+(i+b)%20;
            h+=a==MUTE?timed30(p,MUTE):a==ALL?timed30(p,ALL):a==CENTER?timed30(p,CENTER):a==LOCAL?timed30(p,LOCAL):a==INFO?timed30(p,INFO):timed30(p,LEARN);
        }
        sink=h;
        if(k>=0)printf("%d,%s,%.6f,%zu,%u\n",k,names[a],1.e9*(clock()-t)/CLOCKS_PER_SEC/(140.*N),a>=LEARN?sizeof(Gate):sizeof(Fast),h);
    }
}
#ifdef UNIT_CHECK
#define main study30_main
#endif
int main(int argc,char **argv){
    if(argc!=3)return 1;
    unsigned seed=(unsigned)strtoul(argv[1],0,10);
    if(!strcmp(argv[2],"time")){speed30(seed);return 0;}
    static Tape d;
    puts("seed,scene,arm,reward,early,post,opp,changes,opp128,change128,gapchange,cycle,qkeep,both,anylive,reverse,delay,explore,instant,help,harm,allowed,oldchanges,horizon,learned");
    for(int i=0;i<atoi(argv[2]);i++)for(int m=0;m<10;m++){
        make30(&d,seed+i,m);
        for(int j=0;j<ARMS;j++)run30(&d,seed+i,m,j);
    }
    return 0;
}
