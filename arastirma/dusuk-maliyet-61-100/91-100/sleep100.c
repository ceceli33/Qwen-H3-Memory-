/* Incremental evaluation of a fixed integer layer. All arms consume the same
   sensor stream. ready alone gets a free, precomputed list of changes. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
typedef unsigned int U;
typedef unsigned char B;
typedef signed char S;
_Static_assert(sizeof(U)==4 && sizeof(B)==1 && sizeof(S)==1,"32/8");
enum {MAX=256,CELLS=262144,FRAMES=CELLS/16,REPS=9};
enum {DENSE,READY,DETECT,FUSED,ARMS};
static const char *const names[]={"dense","ready","detect","fused"};
typedef struct {B index[4]; S w[4];} Row;
typedef struct {B source; S delta;} Event;
typedef struct {int y[MAX];Event q[MAX];} State;
typedef struct {Row incoming[MAX],outgoing[MAX];int bias[MAX];} Graph;
typedef struct {
    Graph g;
    B x[CELLS+MAX],read[FRAMES];
    Event events[CELLS];
    int end[FRAMES+1];
} World;
static World world;
static volatile U sink;
static U next(U *p){
    U x=*p;x^=x<<13;x^=x>>17;x^=x<<5;*p=x;return x;
}
static void shuffle(B p[],int n,U *s){
    for(int j=0;j<n;j++)p[j]=(B)j;
    for(int j=n-1;j>0;j--){
        int k=(int)(next(s)%(j+1));B a=p[k];p[k]=p[j];p[j]=a;
    }
}
static void generate(World *w,int n,int pct){
    U seed=91810003u+n;
    B in[MAX],out[MAX];int off[]={0,1,3,7};
    shuffle(in,n,&seed);shuffle(out,n,&seed);
    for(int j=0;j<n;j++){
        int z=out[j];Row *r=&w->g.incoming[z];int bias=0;
        for(int k=0;k<4;k++){
            int source=in[(j+off[k])%n],wt=1+(next(&seed)&7);
            if(next(&seed)&1)wt=-wt;
            r->index[k]=(B)source;r->w[k]=(S)wt;bias-=64*wt;
            Row *a=&w->g.outgoing[source];a->index[k]=(B)z;a->w[k]=(S)wt;
        }
        w->g.bias[z]=bias;
    }
    memset(w->x,0,MAX);w->end[0]=0;
    int count=0;
    for(int t=0;t<CELLS/n;t++){
        B *x=w->x+(t+1)*n;
        w->read[t]=(B)(next(&seed)%n);
        for(int j=0;j<n;j++){
            int v=x[j-n],changed=(int)(next(&seed)%100)<pct;
            int fresh=(v+1+next(&seed)%127)&127;
            x[j]=(B)(changed?fresh:v);
            if(changed)w->events[count++]=(Event){(B)j,(S)(fresh-v)};
        }
        w->end[t+1]=count;
    }
}
static inline void apply(int *y,const Row *a,int d){
    for(int k=0;k<4;k++)y[a->index[k]]+=a->w[k]*d;
}
static inline void update(State *s,const World *w,int n,int t,int arm){
    const B *x=w->x+(t+1)*n;
    const Graph *g=&w->g;
    if(arm==DENSE){
        for(int j=0;j<n;j++){
            const Row *r=&g->incoming[j];
            int y=g->bias[j];
            for(int k=0;k<4;k++)y+=r->w[k]*x[r->index[k]];
            s->y[j]=y;
        }
    }else if(arm==FUSED){
        for(int j=0;j<n;j++){
            int d=x[j]-x[j-n];
            if(d)apply(s->y,&g->outgoing[j],d);
        }
    }else{
        int count;
        const Event *q;
        if(arm==READY){
            q=w->events+w->end[t];count=w->end[t+1]-w->end[t];
        }else{
            count=0;q=s->q;
            for(int j=0;j<n;j++){
                int d=x[j]-x[j-n];
                if(d)s->q[count++]=(Event){(B)j,(S)d};
            }
        }
        for(int k=0;k<count;k++)apply(s->y,&g->outgoing[q[k].source],q[k].delta);
    }
}
/* Benchmark just one downstream read per frame. Full element-by-element
   equality is checked independently and outside the clocked region. */
static inline U readout(U h,const State *s,const World *w,int t){
    int a=s->y[w->read[t]];
    return (h*16777619u)^((U)a*2u+(a>=0));
}
static U verify(const World *w,int n){
    State v[ARMS];U h=17;
    for(int m=0;m<ARMS;m++)memcpy(v[m].y,w->g.bias,n*sizeof(int));
    for(int t=0;t<CELLS/n;t++){
        for(int m=0;m<ARMS;m++){
            update(v+m,w,n,t,m);
            if(m)assert(!memcmp(v[0].y,v[m].y,n*sizeof(int)));
        }
        h=readout(h,v,w,t);
    }
    return h;
}
static U run(const World *w,int n,int m){
    State s;U h=17;
    memcpy(s.y,w->g.bias,n*sizeof(int));
    for(int t=0;t<CELLS/n;t++){
        update(&s,w,n,t,m);
        h=readout(h,&s,w,t);
    }
    return h;
}
int main(void){
    int rates[]={0,1,2,4,8,12,16,20,24,32,50,75,100};
    puts("n,rate,rep,arm,frames,sensors,events,updates,signature,ns_per_group");
    for(int n=16;n<=MAX;n*=4)for(U k=0;k<sizeof rates/sizeof *rates;k++){
        int rate=rates[k],frames=CELLS/n;
        generate(&world,n,rate);
        int events=world.end[frames];U expected=verify(&world,n);
        for(int rep=-1;rep<REPS;rep++)for(int j=0;j<ARMS;j++){
            int m=(j+rep+ARMS+k)%ARMS;
            clock_t start=clock();
            U h=run(&world,n,m);sink=h;
            clock_t stop=clock();
            assert(start!=(clock_t)-1&&stop>start&&expected==h);
            if(rep>=0)printf("%d,%d,%d,%s,%d,%d,%d,%d,%u,%.6f\n",
                n,rate,rep,names[m],frames,CELLS,events,4*(m==DENSE?CELLS:events),h,
                (double)(stop-start)*1e9/CLOCKS_PER_SEC/CELLS);
        }
    }
    return 0;
}
