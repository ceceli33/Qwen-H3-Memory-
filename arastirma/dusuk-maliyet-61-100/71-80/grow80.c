/* Independent structural diagnostic. Only the harness knows the target.
   Candidate histories use retrospective local inputs and outcomes. */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned long long U;
typedef unsigned char B;
_Static_assert(sizeof(U)==8,"need 64-bit word");
enum {K=8, BLOCK=64, LEN=1536, STAGES=4, ROOTS=128};
enum {STRONG,WEAK,NOISE,FLASH,THREE,CASES};
enum {GROW,RANDOM,STATIC,SLOT,BASE,METHODS};
typedef struct {B a,b,flip;} Gate;
typedef struct {U x[K],y;Gate pending; B strength,n,live;} Core;
typedef struct {Core c;Gate *g;} Heap;
typedef struct {Core c;Gate g;} Fixed;
typedef struct {unsigned wins,tail,calls,probes,tests,added,removed,bytes,ever;} Stats;
static unsigned draw(U *s){
    U x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;
    return (unsigned)((x*2685821657736338717ULL)>>32);
}
static int pop(U x){
    x-=(x>>1)&0x5555555555555555ULL;
    x=(x&0x3333333333333333ULL)+((x>>2)&0x3333333333333333ULL);
    return (int)((((x+(x>>4))&0x0F0F0F0F0F0F0F0FULL)*0x0101010101010101ULL)>>56);
}
static Gate pair(unsigned z){
    int i=0;
    while(z>=7u-(unsigned)i){z-=7u-(unsigned)i;i++;}
    return (Gate){(B)i,(B)(z+i+1),0};
}
static int eval(const Gate *g,unsigned x){
    return (int)(1u^(((x>>g->a)^(x>>g->b)^g->flip)&1u));
}
static int score(const Core *s,Gate g){
    int raw=2*pop(s->x[g.a]^s->x[g.b]^s->y)-64;
    return g.flip?-raw:raw;
}
static int same(Gate a,Gate b){
    return a.a==b.a&&a.b==b.b&&a.flip==b.flip;
}
/* Return +1 to install the supplied gate, -1 to remove the old one. */
static int learn(Core *s,const Gate *live,unsigned x,int y,
                 const B options[4],unsigned coin,int mode,Gate *out,Stats *m){
    for(int j=0;j<K;j++)s->x[j]=(s->x[j]<<1)|((x>>j)&1u);
    s->y=(s->y<<1)|(U)y;
    if(++s->n!=BLOCK)return 0;
    s->n=0;
    int base=64-2*pop(s->x[0]^s->y);
    Gate choices[4]; int val[4],best=0;
    for(int j=0;j<4;j++){
        choices[j]=pair(options[j]);
        int h=score(s,choices[j]);
        if(h<0){choices[j].flip=1;h=-h;}
        val[j]=h;
        if(h>val[best])best=j;
        m->probes++;
    }
    if(s->live){
        int h=score(s,*live);m->tests++;
        if(h<4||h+4<base){s->live=0;return -1;}
        return 0;
    }
    if(s->strength){
        int h=score(s,s->pending);m->tests++;
        int confirmed=h>=18&&h+s->strength>=48&&h>=base+8;
        s->strength=0;
        if(confirmed){*out=s->pending;s->live=1;return 1;}
    }
    int pick=mode==STATIC?0:mode==RANDOM?(int)coin:best;
    if(val[pick]>=18&&val[pick]>=base+8){
        s->pending=choices[pick];s->strength=(B)val[pick];
    }
    return 0;
}
static int predict(const Core *s,const Gate *g,unsigned x){
    return s->live?eval(g,x):(int)(x&1u);
}
static void run(unsigned seed,int scene){
    const char *cases[]={"strong","weak","noise","flash","triple"};
    const char *arms[]={"grow","random","static","slot","base"};
    U e=6364136223846793005ULL*seed+1442695040888963407ULL;
    U q=e^0x9e3779b97f4a7c15ULL;
    Gate hidden[2];
    unsigned id=draw(&e)%28;
    hidden[0]=pair(id);hidden[1]=pair((id+1+draw(&e)%27)%28);
    hidden[0].flip=draw(&e)&1;hidden[1].flip=draw(&e)&1;
    B proposal[4]={(B)(draw(&q)%28),0,0,0};unsigned coin=0;
    Heap d[2]={0};Fixed f[2]={0};
    for(int z=0;z<STAGES;z++){
        Stats m[METHODS]={0};
        Gate target=hidden[z==2];
        int middle=z==1||z==2;
        int real=middle&&(scene==STRONG||scene==WEAK);
        for(int t=0;t<LEN;t++){
            if(t%BLOCK==0){
                for(int j=1;j<4;j++){
                    int dup;
                    do{
                        proposal[j]=(B)(draw(&q)%28);dup=0;
                        for(int k=0;k<j;k++)dup|=proposal[k]==proposal[j];
                    }while(dup);
                }
                coin=draw(&q)%4;
            }
            unsigned x=draw(&e)%256;
            int pred[METHODS];
            for(int a=0;a<METHODS;a++){
                if(a==BASE){pred[a]=(int)(x&1);continue;}
                Core *s=a<2?&d[a].c:&f[a-2].c;
                Gate *g=a<2?d[a].g:&f[a-2].g;
                pred[a]=predict(s,g,x);
                m[a].calls+=s->live;
                m[a].bytes+=(a<2?sizeof(Heap)+(s->live?sizeof(Gate):0):sizeof(Fixed));
            }
            int truth=(int)(x&1u),p=78;
            if(scene==NOISE)p=50;
            else if(middle){
                truth=eval(&target,x);
                if(scene==WEAK)p=64;
                if(scene==FLASH&&t>=192)p=50;
                if(scene==THREE){
                    int j=0;while(j==target.a||j==target.b)j++;
                    truth^=(int)((x>>j)&1u);
                }
            }
            int y=truth^((int)(draw(&e)%100)>=p);
            for(int a=0;a<METHODS;a++){
                Stats *v=m+a;
                v->wins+=pred[a]==y;
                v->tail+=t>=LEN-512&&pred[a]==y;
                if(a==BASE)continue;
                Core *s=a<2?&d[a].c:&f[a-2].c;
                Gate *g=a<2?d[a].g:&f[a-2].g;
                Gate out={0};
                int change=learn(s,g,x,y,proposal,coin,a,&out,v);
                if(change>0){
                    if(a<2){
                        if(g)abort();
                        d[a].g=malloc(sizeof(Gate));g=d[a].g;
                        if(!g)abort();
                    }
                    *g=out;v->added++;
                }else if(change<0){
                    if(a<2){if(!g)abort();free(g);d[a].g=NULL;}
                    v->removed++;
                }
                v->ever|=s->live;
            }
            if(pred[GROW]!=pred[SLOT]||d[GROW].c.live!=f[SLOT-2].c.live||
                (d[GROW].g&&!same(*d[GROW].g,f[SLOT-2].g)))abort();
        }
        for(int a=0;a<METHODS;a++){
            Stats *v=m+a;
            Gate *g=a<2?d[a].g:a==BASE?NULL:&f[a-2].g;
            int active=a<2?d[a].c.live:a==BASE?0:f[a-2].c.live;
            int correct=real?active&&same(*g,target):!active;
            printf("%u,%s,%s,%d,%d,%u,%u,%u,%u,%u,%u,%u,%u,%d,%d,%.4f,%zu,%zu\n",
                seed,cases[scene],arms[a],z,LEN,v->wins,v->tail,v->probes,v->tests,v->calls,
                v->added,v->removed,v->ever,active,correct,(double)v->bytes/LEN,
                a==BASE?0:a<2?sizeof(Heap):sizeof(Fixed),a<2?sizeof(Gate):0);
        }
    }
    free(d[0].g);free(d[1].g);
}
int main(void){
    puts("seed,scene,arm,phase,n,wins,tail512,probes,tests,calls,opens,prunes,ever,live,end_match,mean_bytes,fixed_bytes,heap_per_node");
    for(unsigned panel=0;panel<2;panel++)for(unsigned i=0;i<ROOTS;i++)
        for(int s=0;s<CASES;s++)run(71800101+panel*1000000+i,s);
    return 0;
}
