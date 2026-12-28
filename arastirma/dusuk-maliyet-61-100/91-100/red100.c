/* Sleep watchdog. No scene, phase clock, counterfactual, target or remote
   answer is available to the scheduling policy before the decision. */
#include <stdint.h>
#include <stdio.h>
#include <assert.h>

enum {SILENT, ALIGNED, SHORT, LONG, NOISE, NOISY, VISIBLE, SCENES};
enum {OFF,ALL,PERIOD,LOCAL,JITTER,MODES};
enum {ROOT=100031001, RUNS=512, BLOCK=256, EVENTS=16, T=EVENTS*BLOCK, LEVELS=3};
static const char *const scene[]={"silent","aligned","short","long","noise","noisy","visible"};
static const char *const mode[]={"off","all","period","local","jitter"};
static const int width[]={0,4,8,64,0,64,64};
static const int stride[]={8,32,128};
typedef struct {unsigned char y,local,reply,need;uint32_t rnd;} Item;
typedef struct {unsigned char credit,recent,slot,used;} Agent;
typedef struct {int opportunity,call,apply;} Action;
typedef struct {
    int opportunities,calls,uses,bg_calls,bg_steps,local,win,harm;
    int missed_slot,missed_call,missed_use,possible,saved,need_steps;
} Counts;
typedef struct {Counts c;double utility,utility2;} Total;
static Total sums[SCENES][LEVELS][MODES];

static uint32_t random32(uint64_t *state){
    uint64_t x=*state;x^=x>>12;x^=x<<25;x^=x>>27;*state=x;
    return (uint32_t)((x*2685821657736338717ull)>>32);
}
static void make(Item *d,unsigned seed,int sc){
    uint64_t u=(uint64_t)seed*0x9e3779b97f4a7c15ull;
    for(int e=0;e<EVENTS;e++){
        unsigned a=random32(&u);
        int start=sc==ALIGNED?0:(int)(a%(unsigned)(BLOCK-width[sc]+1));
        for(int j=0;j<BLOCK;j++){
            Item *p=d+e*BLOCK+j;
            p->need=j>=start&&j<start+width[sc];
            p->y=random32(&u)&1;
            unsigned v=random32(&u)%100;
            p->local=p->y^(v<(sc==VISIBLE&&p->need?60u:25u));
            unsigned r=random32(&u)%100;
            p->reply=p->need?(p->y^(r>=95)):(sc==NOISE||sc==NOISY)?(p->y^(r>=50)):p->local;
            p->rnd=random32(&u);
        }
    }
}
static Action choose(Agent *a,int p,int k,int t,uint32_t coin){
    if(p==OFF)return (Action){0,0,0};
    if(p==ALL)return (Action){1,1,1};
    int pos=t%k;
    if(!pos){a->used=0;a->slot=coin%(unsigned)k;}
    int due=pos==k-1;
    if(p==JITTER)due=pos==a->slot;
    if(p==LOCAL)due=!a->used&&(due||a->recent==3);
    a->used|=due;
    return (Action){due,due||a->credit>0,a->credit>=5};
}
static void observe(Agent *a,Action act,int wrong,int gain){
    a->recent=(2*a->recent+wrong)&3;
    if(!act.call)return;
    int next=a->credit+(gain>0?6:gain<0?-5:-1);
    a->credit=(unsigned char)(next<0?0:next>16?16:next);
}
static Counts run(const Item *d,int k,int p){
    Counts n={0};Agent a={0};
    for(int e=0;e<EVENTS;e++){
        int opportunity=0,call=0,use=0,any=0;
        for(int j=0;j<BLOCK;j++){
            int t=e*BLOCK+j;
            const Item *x=d+t;
            Action q=choose(&a,p,k,t,x->rnd);
            assert(!q.apply||q.call);
            int wrong=x->local!=x->y;
            int seen=q.call?wrong-(x->reply!=x->y):0;
            observe(&a,q,wrong,seen);
            /* Only the evaluator can inspect an unrequested reply. */
            int rescue=wrong&&x->reply==x->y;
            n.opportunities+=q.opportunity;n.calls+=q.call;n.uses+=q.apply;
            n.local+=!wrong;n.win+=q.apply&&seen>0;n.harm+=q.apply&&seen<0;
            if(x->need){
                any=1;n.need_steps++;opportunity|=q.opportunity;call|=q.call;use|=q.apply;
                n.possible+=rescue;n.saved+=rescue&&q.apply;
            }else{n.bg_steps++;n.bg_calls+=q.call;}
        }
        n.missed_slot+=any&&!opportunity;n.missed_call+=any&&!call;n.missed_use+=any&&!use;
    }
    if(p>=PERIOD)assert(n.opportunities==T/k);
    return n;
}
static void add(Total *z,Counts n){
#define PLUS(f) z->c.f+=n.f
    PLUS(opportunities);PLUS(calls);PLUS(uses);PLUS(bg_calls);PLUS(bg_steps);PLUS(local);
    PLUS(win);PLUS(harm);PLUS(missed_slot);PLUS(missed_call);PLUS(missed_use);
    PLUS(possible);PLUS(saved);PLUS(need_steps);
#undef PLUS
    double x=100.*(n.win-n.harm-n.calls/32.)/T;
    z->utility+=x;z->utility2+=x*x;
}
static double root(double x){
    if(x<=0)return 0.;
    double v=1.+x;
    for(int i=0;i<48;i++)v=(v+x/v)*.5;
    return v;
}
static double rate(int n,int d){return d?100.*n/d:-1.;}

int main(void){
    Item d[T],base[T];
    for(unsigned r=ROOT;r<ROOT+RUNS;r++){
        make(base,r,SILENT);
        for(int s=0;s<SCENES;s++){
            make(d,r,s);
            if(s!=VISIBLE)for(int t=0;t<T;t++){
                assert(base[t].y==d[t].y&&base[t].local==d[t].local&&base[t].rnd==d[t].rnd);
                if(s==ALIGNED&&t%8==7)assert(d[t].reply==base[t].reply);
            }
            for(int h=0;h<LEVELS;h++)for(int p=0;p<MODES;p++){
                if(h&&p<PERIOD)continue;
                Counts n=run(d,stride[h],p);
                if(s==ALIGNED&&p==PERIOD)assert(n.calls==T/stride[h]&&n.missed_call==EVENTS&&n.win+n.harm==0);
                add(&sums[s][h][p],n);
            }
        }
    }
    puts("scene,arm,k,seeds,steps,intervals,slots,calls,one_way_messages,traffic_pct,bg_calls_pct,apply_pct,no_slot_pct,no_call_pct,no_apply_pct,rescue_possible,rescue_used,rescue_missed_pct,local_pct,final_pct,gain_pp,utility_pp,lo95,hi95,state_B");
    for(int s=0;s<SCENES;s++)for(int h=0;h<LEVELS;h++)for(int p=0;p<MODES;p++){
        if(h&&p<PERIOD)continue;
        Total z=sums[s][h][p];Counts c=z.c;
        int periods=width[s]?EVENTS*RUNS:0,steps=T*RUNS;
        double m=z.utility/RUNS,hw=1.96*root((z.utility2-m*z.utility)/(RUNS-1)/RUNS);
        printf("%s,%s,%d,%d,%d,%d,%d,%d,%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%d,%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%zu\n",
               scene[s],mode[p],p<PERIOD?0:stride[h],RUNS,steps,periods,c.opportunities,c.calls,2*c.calls,
               rate(c.calls,steps),rate(c.bg_calls,c.bg_steps),rate(c.uses,steps),
               rate(c.missed_slot,periods),rate(c.missed_call,periods),rate(c.missed_use,periods),
               c.possible,c.saved,rate(c.possible-c.saved,c.possible),rate(c.local,steps),
               rate(c.local+c.win-c.harm,steps),rate(c.win-c.harm,steps),m,m-hw,m+hw,sizeof(Agent));
    }
    return 0;
}
