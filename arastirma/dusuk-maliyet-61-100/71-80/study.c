#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "learn.h"
enum {PAIR,SHIFT,WEAK,TRIPLE,HIDDEN,NULLCASE,SHRINK,SCENES,TRAIN=4096,N=1536,T=TRAIN+N};
static const char *const env[]={"pair","shift","weak","triple","hidden","none","shrink"};
static const char *const policy[]={"self","random","ask","give","joint","gate","single","fixed","short","mid","long","onlyA","onlyB","sham","listen","blind","guard","frozen","split"};
typedef struct {unsigned req,send,sham;unsigned short sensor;B base,y,need,port[4];} Input;
typedef struct {Input in[2];} Step;
typedef struct {Step t[T];B mask[2][2],port[2][4];} World;
typedef struct {int ask,port,bit,accept;} Trade;
static U next(U *s){U x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;return x*2685821657736338717ull;}
static int parity(unsigned v){v^=v>>4;v^=v>>2;return (v^(v>>1))&1;}
static void make(World *w,unsigned seed,int sc){
    U rng=seed*2862933555777941757ull+3037000493ull;
    B hist[2][4]={{0}},bias[2];
    for(int d=0;d<2;d++){
        int a[8]={0,1,2,3,4,5,6,7};
        for(int i=7;i>0;i--){int j=next(&rng)%(i+1),q=a[i];a[i]=a[j];a[j]=q;}
        w->mask[d][0]=(1<<a[0])|(1<<a[1]);
        if(sc==TRIPLE)w->mask[d][0]|=1<<a[2];
        w->mask[d][1]=sc==SHIFT?(1<<a[3])|(1<<a[4]):sc==SHRINK?0:w->mask[d][0];
        bias[d]=next(&rng)&1;
        for(int c=0;c<4;c++)w->port[d][c]=next(&rng)%4;
    }
    for(int i=0;i<T;i++){
        Step *t=&w->t[i];
        for(int d=0;d<2;d++){
            Input *r=t->in+d;
            r->req=(unsigned)next(&rng);r->send=(unsigned)next(&rng);r->sham=(unsigned)next(&rng);
            U a=next(&rng);r->sensor=(unsigned short)(a&next(&rng));
            r->base=next(&rng)&15;r->need=0;r->y=r->base;
        }
        for(int d=0;d<2;d++){
            Input *r=t->in+d;
            for(int c=0;c<4;c++){
                int need=parity(hist[d][c]&w->mask[d][i>=TRAIN])^bias[d];
                int coin=next(&rng)&1;
                if(sc==HIDDEN)need=coin;
                if(sc==NULLCASE||(sc==SHRINK&&i>=TRAIN))need=0;
                int p=(w->port[d][c]+(sc==SHIFT&&i>=TRAIN))%4;
                r->port[c]=p;r->need|=need<<c;
                int remote=(t->in[1-d].sensor>>(4*c+p))&1;
                int noise=(next(&rng)&3)==0,copy=(int)(next(&rng)%100)<(sc==WEAK?60:92);
                int err=need&&copy?remote:noise;
                r->y^=err<<c;hist[d][c]=(B)(hist[d][c]*2+err);
            }
        }
    }
}
/* Neither label nor other side's answer is an argument of request/channel. */
static inline void exchange(const Unit *s,const Step *t,int arm,Trade *tr,int reverse,int i){
    if(arm==SPLIT&&i<TRAIN/2)arm=GIVE;
    for(int d=0;d<2;d++)tr[d]=(Trade){request(s+d,t->in[d].req,arm,d),-1,0,1};
    for(int z=0;z<2;z++){
        int d=z^reverse,c=tr[d].ask;
        if(c<0)continue;
        if(arm>=LISTEN){
            const Need *a=&s[d].learner;
            tr[d].accept=value(a->rule[window(a,arm)],s[d].history[c])>0;
            if(arm==GUARD&&s[d].count>=16&&pop(s[d].recent)<8)tr[d].accept=0;
        }
        const Input *src=t->in+(1-d);
        int p=channel(s+1-d,c,src->send,arm,1-d);
        tr[d].port=p;tr[d].bit=(src->sensor>>(4*c+p))&1;
    }
}
static inline int benefit(B err,Trade q){
    if(!q.bit)return 0;
    return ((err>>q.ask)&1)?1:-1;
}
static inline void finish(Unit *s,const Step *t,int arm,const Trade *tr,int reverse,int i){
    int update=(arm!=FROZEN&&arm!=SPLIT)||i<TRAIN;
    if(arm==SPLIT)arm=i<TRAIN/2?GIVE:ASK;
    for(int z=0;z<2;z++){
        int d=z^reverse;const Input *r=t->in+d;
        B err=r->base^r->y;Trade q=tr[d];int c=q.ask;
        int gain=benefit(err,q);
        if(arm==SHAM&&gain)gain=(r->sham&3)==0?1:-1;
        if(c>=0&&update){
            if(arm==GUARD&&gain&&value(s[d].learner.rule[window(&s[d].learner,arm)],s[d].history[c])>0){
                s[d].recent=(unsigned short)(s[d].recent*2+(gain>0));
                if(s[d].count<16)s[d].count++;
            }
            if(active(arm,d)&&arm!=GIVE)add(&s[d].learner,s[d].history[c],gain,arm);
            if(active(arm,1-d)&&arm!=ASK)reward(&s[1-d].sender,c,q.port,gain);
        }
        for(int k=0;k<4;k++)s[d].history[k]=(B)(s[d].history[k]*2+((err>>k)&1));
    }
}
typedef struct {int sent,need,served,port,both,win,loss,local,early,late,deg2,live,right,sz[3],test,applied; } Count;
static inline void record(Count *a,const Unit *s,const Input *r,Trade q,int arm,int d,int i){
    int n=q.ask>=0,found=n&&((r->need>>q.ask)&1),p=n&&q.port==r->port[q.ask];
    int gain=q.accept*benefit(r->base^r->y,q);
    a->test++;a->applied+=n&&q.accept;a->sent+=n;a->need+=!!r->need;a->served+=found;a->port+=p;a->both+=p&&found;
    a->win+=gain>0;a->loss+=gain<0;a->local+=4-pop(r->base^r->y);
    a->early+=(i<TRAIN+256)*gain;a->late+=(i>=T-256)*gain;
    if(active(arm,d)&&arm!=GIVE){
        int k=window(&s->learner,arm);Rule b=s->learner.rule[k];
        a->sz[k]++;a->live+=b.degree>0;a->deg2+=b.degree==2;
    }
}
static unsigned run(const World *w,int arm,Count *out){
    Unit s[2]={0};unsigned h=0;
    for(int i=0;i<T;i++){
        const Step *t=w->t+i;Trade q[2];
        exchange(s,t,arm,q,0,i);
        for(int d=0;d<2;d++){
            h=h*33u+(unsigned)(q[d].ask+1+8*(q[d].port+1)+64*q[d].bit+128*q[d].accept);
            if(out&&i>=TRAIN){
                record(out+d,s+d,t->in+d,q[d],arm,d,i);
                int k=window(&s[d].learner,arm);Rule b=s[d].learner.rule[k];
                out[d].right+=b.degree==2&&((1<<b.a)|(1<<b.b))==w->mask[d][1];
            }
        }
        finish(s,t,arm,q,0,i);
    }
    return h;
}
static volatile unsigned sink;
static void bench(unsigned seed){
    static World w[4];for(int i=0;i<4;i++)make(w+i,seed+i,PAIR);
    puts("rep,method,ns_per_step,checksum,unit_bytes");
    for(int j=-1;j<9;j++)for(int l=0;l<9;l++){
        int m=(int[]){DICE,GIVE,JOINT,GATE,SHORT,FIXED,LISTEN,SELF,GUARD}[(j+l+9)%9];unsigned hash=0;
        clock_t start=clock();
        for(int k=0;k<4;k++)hash+=run(w+((k+j+4)%4),m,NULL);
        sink=hash;
        if(j>=0)printf("%d,%s,%.6f,%u,%zu\n",j,policy[m],1e9*(clock()-start)/CLOCKS_PER_SEC/(4.*T),hash,sizeof(Unit));
    }
}
int main(int argc,char **argv){
    if(argc!=3)return 1;
    unsigned seed=strtoul(argv[1],0,10);
    if(!strcmp(argv[2],"time")){bench(seed);return 0;}
    static World w;
    puts("seed,scene,method,side,steps,sent,possible,needed,port,joint,rescue,harm,local,early,late,live,two,exact,short,mid,long,checksum,accepted");
    for(int i=0;i<atoi(argv[2]);i++)for(int sc=0;sc<SCENES;sc++){
        make(&w,seed+i,sc);
        for(int m=0;m<ARMS;m++){
            Count c[2]={0};unsigned h=run(&w,m,c);
            if(!i&&h!=run(&w,m,NULL))return 2;
            for(int d=0;d<2;d++){
                Count a=c[d];
                printf("%u,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%u,%d\n",seed+i,env[sc],policy[m],d,a.test,a.sent,a.need,a.served,a.port,a.both,a.win,a.loss,a.local,a.early,a.late,a.live,a.deg2,a.right,a.sz[0],a.sz[1],a.sz[2],h,a.applied);
            }
        }
    }
    return 0;
}
