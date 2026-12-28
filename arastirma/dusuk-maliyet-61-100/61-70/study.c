#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "trace.h"
enum {REPEAT,WEAK,SHIFT,BLIND,FRESH,NOISE,FLASH,SHORT,SCENES,TRAIN=512,TEST=256,T=TRAIN+TEST};
static const char *const scene[]={"repeat","weak","shift","blind","fresh","noise","flash","short"};
static const char *const arm[]={"self","local","full","uniform","loud","one","static","slow","fast","trace","traceall"};
typedef struct {U x[4],y[4],remote[16];} Frame;
typedef struct {Frame past,next;unsigned rnd[4];B here[2],want,valid,hint[16];} Round;
typedef struct {Round step[T];B ring[16];} World;
static U draw(U *r){U x=*r;x^=x>>12;x^=x<<25;x^=x>>27;*r=x;return x*2685821657736338717ull;}
static U pair(U *s){U a=draw(s);return a&draw(s);}
static U flip(U *s,int weak){U a=pair(s);U b=draw(s);return weak?a:a&b;}
static void shuffle(B *p,int n,U *s){
    for(int i=n-1;i>0;i--){int k=draw(s)%(i+1);B v=p[i];p[i]=p[k];p[k]=v;}
}
static void make(World *w,unsigned seed,int sc){
    U g=seed*2862933555777941757ull+3037000493ull;
    for(int i=0;i<16;i++)w->ring[i]=i;
    shuffle(w->ring+1,15,&g);
    B perm[]={0,1,2,3,4,5};shuffle(perm,6,&g);
    unsigned polarity=draw(&g)&15;
    for(int i=0;i<T;i++){
        Round *r=w->step+i;
        unsigned raw=draw(&g)%8,k=perm[raw%6];
        B left[]={0,0,0,1,1,2},right[]={1,2,3,2,3,3};
        r->here[0]=left[k];r->here[1]=right[k];
        int random_id=1+draw(&g)%15;
        int idx=3+raw%4+((sc==SHIFT&&i>=TRAIN)?4:0);
        int id=sc==FRESH?random_id:w->ring[idx];
        int valid=raw<4&&sc!=NOISE;
        r->valid=valid&&sc!=FLASH;
        r->want=r->valid?id:0;
        for(int j=0;j<4;j++)r->rnd[j]=(unsigned)draw(&g);
        for(int j=0;j<16;j++)r->hint[w->ring[j]]=w->ring[(j+((draw(&g)&1)?1:15))%16];
        for(int z=0;z<2;z++){
            Frame *f=z?&r->next:&r->past;
            for(int j=0;j<16;j++)f->remote[j]=pair(&g);
            int linked=raw<4;
            U common=linked?f->remote[id]:f->remote[0];
            for(int j=0;j<4;j++){
                f->x[j]=draw(&g);
                U source=pair(&g);
                if(raw<6&&(j==left[k]||(j==right[k]&&sc!=BLIND)))source=common;
                f->y[j]=f->x[j]^(0ull-((polarity>>j)&1))^source^flip(&g,sc==WEAK);
            }
            /* Exact local twins. Disconnect the useful sender, preserve labels. */
            if(linked&&(sc==NOISE||(sc==FLASH&&z)))f->remote[id]=f->remote[0];
            if(linked&&sc==SHORT&&z){
                unsigned duration=(r->rnd[3]>>12)%65;
                U mask=duration==64?~0ull:(1ull<<duration)-1;
                f->remote[id]=(f->remote[id]&mask)|(f->remote[0]&~mask);
            }
        }
    }
}
typedef struct {
    unsigned need,gate,waste,first,hit,used,wins,base,netcalls,rand_first,rand_hit,rand_gain,early,late,early_n,late_n,fast,known,distinct,requests,earned,matched_n;
} Metrics;
static inline int benefit(const U err[4],B mask,U remote){
    int h=0;
    for(int j=0;j<4;j++)if(mask&(1<<j))h+=bits(err[j])-bits(err[j]^remote);
    return h;
}
static inline void calc(const Book *book,const Round *r,Metrics *o,Action a,Match b,const U e[4],const U next[4],int base,int delta,int i,unsigned *seen){
    o->need+=r->valid;o->gate+=r->valid&&a.n;o->waste+=!r->valid&&a.n;
    o->base+=base;o->wins+=base+delta;o->netcalls+=a.n;o->fast+=a.change&&a.n;
    o->known+=book->count;
    if(r->valid){o->early_n+=i<TRAIN+64;o->late_n+=i>=T-64;}
    if(!a.n)return;
    int ok=r->valid&&a.peer[0]==r->want;
    o->first+=ok;o->early+=ok&&i<TRAIN+64;o->late+=ok&&i>=T-64;
    o->hit+=ok||(r->valid&&a.peer[1]==r->want);
    o->used+=b.choice>=0&&r->valid&&a.peer[b.choice]==r->want;
    o->earned+=delta>0;
    for(int j=0;j<2;j++)*seen|=1u<<a.peer[j];
    /* Only the scorer sees this alternative. No learning, no extra live traffic. */
    int u=r->rnd[1]%book->count,v=(u+1+r->rnd[2]%(book->count-1))%book->count;
    B id[2]={book->addr[u],book->addr[v]};
    U hist[2]={r->past.remote[id[0]],r->past.remote[id[1]]};
    Match alt=match(e,hist,2);
    o->rand_first+=r->valid&&id[0]==r->want;
    o->rand_hit+=r->valid&&(id[0]==r->want||id[1]==r->want);
    int gain=alt.choice>=0?benefit(next,alt.mask[alt.choice],r->next.remote[id[alt.choice]]):0;
    o->rand_gain+=base+gain;o->matched_n+=base;
}
static unsigned run(const World *w,int m,Metrics *o){
    union {Agent s;Trace tr;} mem={0};int alt=m==TRACE||m==TRACEALL;
    if(alt)mem.tr.book=(Book){{w->ring[1],w->ring[15]},2};
    else begin(&mem.s,w->ring[1],w->ring[15]);
    unsigned h=0,seen=0;
    for(int i=0;i<T;i++){
        const Round *r=w->step+i;
        U err[4],pol[4],next[4];
        for(int j=0;j<4;j++){
            U xy=r->past.x[j]^r->past.y[j];
            pol[j]=0ull-(bits(xy)>32);
            err[j]=xy^pol[j];
        }
        Query q={0};Action a;
        if(alt){q=request70(&mem.tr,err,r->rnd,m);a=q.a;}
        else a=ask(&mem.s,err,r->rnd,m);
        U hist[2]={0};B hints[2]={0};
        for(int k=0;k<a.n;k++){
            int id=a.peer[k];hist[k]=r->past.remote[id];hints[k]=r->hint[id];
        }
        Match b=match(err,hist,a.n);
        /* Predictions are fixed before next labels. Compute the next loss
           from the XOR of prediction and observation in packed form. */
        int base=256;
        for(int j=0;j<4;j++){
            next[j]=r->next.x[j]^pol[j]^r->next.y[j];
            base-=bits(next[j]);
        }
        int gain[2]={0};
        for(int k=0;k<a.n;k++)gain[k]=benefit(next,b.mask[k],r->next.remote[a.peer[k]]);
        int delta=b.choice<0?0:gain[b.choice];
        h=33*h+(unsigned)(base+delta)+a.peer[0]*257u+a.peer[1]*65537u;
        if(o&&i>=TRAIN)calc(alt?&mem.tr.book:&mem.s.book,r,o,a,b,err,next,base,delta,i,&seen);
        if(alt)reinforce70(&mem.tr,&q,gain,hints);else learn(&mem.s,a,b,gain,hints,m);
        if(o)o->requests+=a.n;
    }
    if(o)o->distinct=bits(seen);
    return h;
}
static volatile unsigned sink;
static void timing(unsigned start){
    static World w[8];
    for(int j=0;j<8;j++)make(w+j,start+j,REPEAT);
    puts("rep,arm,ns,checksum,bytes");
    for(int rep=-1;rep<11;rep++)for(int j=0;j<7;j++){
        int m=(int[]){SELF,LOCAL,FULL,UNIFORM,SLOW,TRACE,TRACEALL}[(j+rep+7)%7];
        clock_t t=clock();unsigned c=0;
        for(int loop=0;loop<10;loop++)for(int z=0;z<8;z++)c=c*33u+run(&w[(z+loop)%8],m,NULL);
        sink=c;
        if(rep>=0)printf("%d,%s,%.6f,%u,%zu\n",rep,arm[m],1e9*(clock()-t)/CLOCKS_PER_SEC/(80.*T),c,m==SELF?(size_t)0:m>=TRACE?sizeof(Trace):sizeof(Agent));
    }
}
int main(int argc,char **argv){
    if(argc!=3)return 1;
    unsigned seed=strtoul(argv[1],0,10);
    if(!strcmp(argv[2],"time")){timing(seed);return 0;}
    static World w;
    puts("seed,scene,arm,need,gate,waste,first,hit,used,wins,base,calls,shadow_first,shadow_hit,shadow_win,early,late,early_n,late_n,fast,known,distinct,all_calls,positive,checksum");
    for(int n=0;n<atoi(argv[2]);n++)for(int sc=0;sc<SCENES;sc++){
        make(&w,seed+n,sc);
        for(int m=0;m<ARMS;m++){
            Metrics o={0};unsigned h=run(&w,m,&o);
            if(!n&&h!=run(&w,m,NULL))return 2;
            printf("%u,%s,%s,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",seed+n,scene[sc],arm[m],o.need,o.gate,o.waste,o.first,o.hit,o.used,o.wins,o.base,o.netcalls,o.rand_first,o.rand_hit,o.rand_gain+o.base-o.matched_n,o.early,o.late,o.early_n,o.late_n,o.fast,o.known,o.distinct,o.requests,o.earned,h);
        }
    }
    return 0;
}
