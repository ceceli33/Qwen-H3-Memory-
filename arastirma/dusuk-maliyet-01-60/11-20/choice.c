#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "cache.h"
enum {N=1024};
typedef struct {U x[2],e,draw,tie;I y[2];} Row;
typedef struct {Row a[N]; int i,j,h,dir,sig;} World;
static unsigned rng(unsigned *s){
    unsigned v=*s; v^=v<<13;v^=v>>17;v^=v<<5;return *s=v;
}
static const char *scene[]={"locked1","locked2","rare1","rare2","bias1","bias2","fair1","fair2","weak1","weak2","noise"};
static const char *name[]={"PACK","RANDOM","ACTIVE","CACHED","GUARD","GUARD_RND"};
static int signbit4(unsigned x,int j){return (x&(1u<<j))?1:-1;}
static void make(World *w,unsigned seed,int m){
    unsigned r=seed*2654435761u;
    int comb=(seed/2)%12;
    w->i=comb/3;w->j=comb%3;if(w->j>=w->i)w->j++;
    int l=w->i<w->j?w->i:w->j, u=w->i+w->j-l;
    w->h=4+(int[]){0,3,5}[l]+u-l-1;
    w->dir=seed%2?1:-1; w->sig=(seed/24)%2?1:-1;
    int p=(int[]){0,1,8,32,8,32}[m/2],ok=m==10?50:m>=8?60:72;
    int budget=102;
    for(int t=0;t<N;t++){
        Row *a=&w->a[t];
        a->e=rng(&r)%(N-t)<(unsigned)budget;budget-=a->e;
        a->draw=(U)(rng(&r)>>31);a->tie=(U)(rng(&r)>>31);
        for(int k=0;k<2;k++){
            unsigned x=(rng(&r)>>28)&~(1u<<w->j);
            int b=(int)(rng(&r)>>26)<p?-w->sig:w->sig;
            if(b>0)x|=1u<<w->j;
            a->x[k]=(U)x;
            int truth=w->dir*signbit4(x,w->i)*((m&1)?b*w->sig:1);
            a->y[k]=(I)(truth*((int)(rng(&r)%100)<ok?1:-1));
        }
    }
    if(budget)abort();
}
static inline int choose(const Packed *p,const Cache *c,int arm,const Row *r){
    const Active *a=&c->base;
    if(arm>=3)return cache_pick(c,r->x[0],r->x[1],r->e,r->draw,r->tie,arm!=5);
    if(arm)return act_pick(a,r->x[0],r->x[1],r->e,r->draw,r->tie,arm==2);
    if(r->e)return r->draw;
    int d=score(&p->c,r->x[1])-score(&p->c,r->x[0]);return d?d>0:r->tie;
}
static inline int has(const Packed *p,const Active *a,int arm,int j){
    if(arm)return absq(act_link(a))==j+1?(act_link(a)>0?1:-1):0;
    return (p->c.asleep&(1u<<j))?0:p->c.link[j];
}
static void play(const World *w,unsigned seed,int m,int arm){
    Packed p={0};Cache c={0};
    int total=0,early=0,exp=0,ex=0,got=0,offer=0,all=0,first=0,right=0,wrong=0,any=0,everpair=0,changed=0,miss=0;
    int target=m&1?w->h:w->i, dir=w->dir*((m&1)?w->sig:1);
    for(int t=0;t<N;t++){
        const Row *r=&w->a[t];int k=choose(&p,&c,arm,r);
        unsigned x=r->x[k];int y=r->y[k];
        total+=y>0; early+=(t<128&&y>0);
        int rare=signbit4(x,w->j)!=w->sig;
        all+=rare;
        if(r->e){
            int available=rare||signbit4(r->x[1-k],w->j)!=w->sig;
            offer+=available;got+=rare;ex++;exp+=y>0;
            changed+=k!=r->draw;miss+=available&&!rare;
        }
        if(arm>=3)cache_train(&c,x,y,arm>=4);else if(arm)act_train(&c.base,x,y);else packed_update(&p,x,y,0);
        if((t+1)%32)continue;
        right=m!=10&&has(&p,&c.base,arm,target)==dir;
        if(right&&!first)first=t+1;
        for(int j=0;j<10;j++){
            int z=has(&p,&c.base,arm,j);
            if(z){
                any=1;if(j>=4)everpair=1;
                if(m==10||j!=target||z!=dir)wrong=1;
            }
        }
    }
    int test2=0;
    for(int x=0;x<16;x++){
        int v=arm?act_score(&c.base,(unsigned)x):score(&p.c,(unsigned)x);
        int truev=signbit4(x,w->i)*w->dir*((m&1)?w->sig*signbit4(x,w->j):1);
        test2+=1+(v>0?1:v<0?-1:0)*truev;
    }
    if(ex!=102)abort();
    printf("%u,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
      seed,scene[m],name[arm],ex,offer,got,miss,changed,all,first,first?first:1056,
      right,everpair,wrong,any,total,early,exp,total-exp,m==10?-1:test2,has(&p,&c.base,arm,w->h)!=0);
}
static inline unsigned bench(const World *w,int arm){
    Packed p={0};Cache c={0};unsigned check=0;
    for(int t=0;t<N;t++){
        const Row *r=&w->a[t];int k=choose(&p,&c,arm,r);
        if(arm>=3)cache_train(&c,r->x[k],r->y[k],arm>=4);else if(arm)act_train(&c.base,r->x[k],r->y[k]);else packed_update(&p,r->x[k],r->y[k],0);
        check=check*33u+(unsigned)k;
    }
    return check+(unsigned)(arm?act_link(&c.base):score(&p.c,15));
}
static volatile unsigned sink;
static void timeit(unsigned start){
    static World w[33];
    for(int i=0;i<33;i++)make(w+i,start+i,i%11);
    puts("round,arm,ns,bytes,checksum");
    for(int t=-1;t<15;t++)for(int i=0;i<6;i++){
        int arm=(t+i+6)%6;unsigned s=0;clock_t st=clock();
        for(int j=0;j<20;j++)for(int z=0;z<33;z++){
            const World *d=w+((z+j)%33);
            switch(arm){
            case 0:s+=bench(d,0);break;
            case 1:s+=bench(d,1);break;
            case 2:s+=bench(d,2);break;
            case 3:s+=bench(d,3);break;
            case 4:s+=bench(d,4);break;
            default:s+=bench(d,5);break;
            }
        }
        sink=s;double ns=1e9*(clock()-st)/CLOCKS_PER_SEC/20/33/N;
        if(t>=0)printf("%d,%s,%.6f,%zu,%u\n",t,name[arm],ns,arm>=3?sizeof(Cache):arm?sizeof(Active):sizeof(Packed),s);
    }
}
int main(int argc,char **argv){
    if(argc<3)return 2;
    unsigned start=(unsigned)strtoul(argv[1],0,10);
    if(!strcmp(argv[2],"time")){timeit(start);return 0;}
    int count=atoi(argv[2]);World w;
    puts("seed,scene,arm,explore,offered,taken,missed,changed,allrare,first,penalized,final,everpair,wrong,any,wins,early,expwins,restwins,test2,focus");
    for(int i=0;i<count;i++)for(int m=0;m<11;m++){
        make(&w,start+i,m);
        for(int a=0;a<6;a++)play(&w,start+i,m,a);
    }
    return 0;
}
