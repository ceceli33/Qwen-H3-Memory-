#include "bridge.h"
#include "patch40.h"
#include "compare40.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long Word;
enum {WARM=4096,CUT=8192,N40=16384,ROOT40=64,BUDGET=1638};
enum {CLEAN40,SPLIT40,RARE40,OLD40,TWIN40,BIAS40,FAR40,NOISE40,THREE40,COUNT40};
static const char *const scenes40[]={"clean","split","rare_switch","rare_stay","twins","biased_null","remote_remote","noise","triple"};
typedef struct {Word x[2]; int p[2],y[2],tie,ex,draw;} Event40;
typedef struct {Event40 event[N40]; int stale,true_id,answer;} Stream40;
static unsigned rand40(unsigned *p){
    unsigned x=*p;
    x^=x<<13;x^=x>>17;x^=x<<5;return *p=x;
}
static int spin40(Word x,int i){return ((x>>i)&1u)?1:-1;}
static void build40(Stream40 *w,unsigned seed,int scene,int i){
    unsigned rng=(seed+(unsigned)i)*2654435761u;
    int a=i%4,b=4+(int)(rand40(&rng)%60u);
    int c=4+((b-4+4*(1+(int)(rand40(&rng)%14u)))%60);
    c=(c&~3)+(int)(rand40(&rng)&3u);
    if(scene==THREE40&&c<8)c+=(b/4==2?8:4);
    int d=i&4?1:-1,h=i&8?1:-1;
    w->stale=d*(1+a*64+b);w->true_id=d*h*(1+a*64+c);
    w->answer=scene>=TWIN40&&scene!=THREE40?0:scene==OLD40?w->stale:w->true_id;
    int budget=BUDGET;
    for(int t=0;t<N40;t++){
        Event40 *u=w->event+t;
        u->tie=rand40(&rng)&1u;u->draw=rand40(&rng)&1u;
        u->ex=rand40(&rng)%(N40-t)<(unsigned)budget;budget-=u->ex;
        for(int k=0;k<2;k++){
            Word x=rand40(&rng);x=(x<<32)|rand40(&rng);
            unsigned coin=rand40(&rng);
            int old=d*spin40(x,a)*spin40(x,b);
            int next=d*h*spin40(x,a)*spin40(x,c);
            if(((scene>=SPLIT40&&scene<=TWIN40)||scene==THREE40)&&t>=WARM){
                int disagree=t<CUT||scene==TWIN40?0:scene==SPLIT40?!!(coin&1u):!(coin&63u);
                if((next!=old)!=disagree){x^=1ull<<c;next=-next;}
                int extra=b==4?5:4;
                if(scene==THREE40&&spin40(x,extra)!=spin40(x,b))x^=1ull<<extra;
            }
            int val=t<WARM&&scene!=CLEAN40?old:scene==OLD40?old:next;
            int p=50+28*val;
            if(scene==BIAS40){
                if((old<0)!=(!(coin&15u)))x^=1ull<<b;
                p=84;
            }
            if(scene==FAR40)p=50+28*d*spin40(x,b)*spin40(x,c);
            if(scene==NOISE40)p=50;
            u->x[k]=x;u->p[k]=p;u->y[k]=(int)(rand40(&rng)%100u)<p?1:-1;
        }
    }
}
static int choose40(const Check40 *s,int arm,const Event40 *u){
    return arm?pick40(s,u->x[0],u->x[1],u->tie,u->ex,u->draw):
            b_pick(s,u->x[0],u->x[1],u->tie,u->ex,u->draw);
}
static void feed40(Check40 *s,int arm,const Event40 *u,int k){
    if(arm==2)compare_train(s,u->x[k],u->y[k]);else if(arm)train40(s,u->x[k],u->y[k]);
    else b_train(s,u->x[k],u->y[k]);
}
static int id40(const Check40 *s,int arm){
    return arm?claim40(s):b_link(s);
}
static int audit40(const Stream40 *w,int arm){
    Check40 s={0},mirror={0},alt={0},copy={0};
    int count=0;
    for(int t=0;t<N40;t++){
        const Event40 *u=w->event+t;
        int k=choose40(&s,arm,u);
        if(k<0||k>1||(u->ex&&k!=u->draw))return 1;
        count+=u->ex;
        Event40 rev={{u->x[1],u->x[0]},{u->p[1],u->p[0]},{u->y[1],u->y[0]},1-u->tie,u->ex,1-u->draw};
        Event40 other=*u;other.y[1-k]*=-1;
        if(t==31||t==32||t==WARM+13||t==CUT+39)memcpy(&copy,&s,sizeof s);
        int j=choose40(&mirror,arm,&rev),l=choose40(&alt,arm,&other),m=choose40(&copy,arm,u);
        if(j!=1-k||l!=k||m!=k)return 2;
        feed40(&s,arm,u,k);feed40(&mirror,arm,&rev,j);feed40(&alt,arm,&other,l);feed40(&copy,arm,u,m);
        if(memcmp(&s,&mirror,sizeof s)||memcmp(&s,&copy,sizeof s)||memcmp(&s,&alt,sizeof s))return 3;
        int id=id40(&s,arm);
        if(id&&b_sign(id,u->x[k])!=predict40(id,u->x[k]))return 4;
    }
    return count==BUDGET?0:5;
}
typedef struct {int warm,mid,known,correct,wrong,asserted,seen,wait,stale,unknown,wins,gain,early,internal;} Sum40;
static void play40(const Stream40 *w,int arm,Sum40 *v){
    Check40 s={0};
    int any=0,wrong=0,streak=0,found=0,wait=N40-CUT;
    for(int t=0;t<N40;t++){
        const Event40 *u=w->event+t;
        int id=id40(&s,arm),k=choose40(&s,arm,u);
        if(t==WARM)v->warm+=id==w->stale;
        if(t==CUT){v->mid+=id==w->stale;v->known+=id!=0;}
        if(t>=CUT){
            v->unknown+=id==0;
            v->stale+=id==w->stale;
            any|=id!=0;wrong|=id&&id!=w->answer;
            v->wins+=u->y[k]>0;
            v->gain+=u->p[k]-50;
            v->early+=(t<CUT+1024)*(u->p[k]-50);
        }
        feed40(&s,arm,u,k);
        if(t>=CUT&&(t+1)%32==0){
            streak=id40(&s,arm)==w->answer?streak+1:0;
            if(streak==4&&!found){wait=t-CUT+1;found=1;}
        }
    }
    int end=id40(&s,arm);
    v->correct+=end==w->answer;v->wrong+=wrong;v->asserted+=any;
    v->seen+=found;v->wait+=wait;v->internal+=b_link(&s)==w->stale;
}
int main(int argc,char **argv){
    if(argc!=2)return 11;
    char *tail;unsigned long seed=strtoul(argv[1],&tail,10);
    if(!seed||seed>4294967295ul||*tail)return 12;
    static Stream40 w;
    puts("seed,scene,arm,n,warm_old,mid_old,mid_claim,any_claim,any_wrong,final_expected,stable4,wait_cap,old_steps,unknown_steps,reward_pct,expected_pct,first1024_pct,internal_old_final,bytes,audit");
    for(int c=0;c<COUNT40;c++){
        Sum40 v[3]={{0}};
        for(int i=0;i<ROOT40;i++){
            build40(&w,(unsigned)seed,c,i);
            for(int a=0;a<3;a++){
                if(i<8){int e=audit40(&w,a);if(e)return 20+e;}
                play40(&w,a,&v[a]);
            }
        }
        for(int a=0;a<3;a++){
            Sum40 t=v[a];double z=ROOT40*(N40-CUT);
            printf("%lu,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%.2f,%.2f,%.2f,%.4f,%.4f,%.4f,%d,%zu,PASS\n",seed,scenes40[c],
                a==2?"compare":a?"check":"bridge",ROOT40,t.warm,t.mid,t.known,t.asserted,t.wrong,t.correct,t.seen,
                (double)t.wait/ROOT40,(double)t.stale/ROOT40,(double)t.unknown/ROOT40,
                100.*t.wins/z,50.+t.gain/z,50.+t.early/(ROOT40*1024.),t.internal,a?sizeof(Check40):sizeof(Bridge));
        }
    }
    return 0;
}
