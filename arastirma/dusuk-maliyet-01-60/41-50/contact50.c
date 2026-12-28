/* Contact-only test. No learning. Each request is an actual directed probe.
   The two hidden endpoints are known only to the passive scorer. */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned short Addr;
typedef unsigned Rand;
_Static_assert(sizeof(Addr)==2 && sizeof(Rand)==4, "16/32 bits needed");
enum {RING,PULL,REPLY,DIRECT, M=256, SAMPLES=256, LIMIT=4*M};
typedef struct {Rand rng; Addr book[8]; Addr count;} Node;
typedef struct {Addr ask,answer;} Port;
/* Disperse adjacent experiment keys and prevent shifted copies of
   one xorshift stream across neighbouring nodes. */
static Rand mix(Rand x) {
    x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;
    return x;
}
static Rand next(Rand *s) {
    Rand x=*s;
    x^=x<<13; x^=x>>17; x^=x<<5;
    return *s=x;
}
/* Bounded draw, using the high bits of a product. For a fixed bound
   the probabilities differ from uniform by less than 2/2^32. */
static unsigned pick(Rand *s,unsigned n) {
    return (unsigned)(((unsigned long long)next(s)*n)>>32);
}
static void check(int ok) {if(!ok)abort();}
/* No network size, hidden target or global list in the PULL routines. */
static Port prepare(Node *a) {
    Port p={a->book[pick(&a->rng,a->count)],a->book[pick(&a->rng,a->count)]};
    return p;
}
static void accept(Node *a,Addr me,Addr hint) {
    if(hint==me)return;
    for(int j=0;j<a->count;j++)if(a->book[j]==hint)return;
    if(a->count<8)a->book[a->count++]=hint;
    else a->book[2+pick(&a->rng,6)]=hint;
}
static unsigned run(unsigned n,int arm,Rand seed) {
    Addr ids[M],incoming[M],seen[M]; Node nodes[M]; Port ports[M];
    seed=mix(seed);
    for(unsigned i=0;i<n;i++)ids[i]=(Addr)i;
    for(unsigned i=n-1;i>0;i--){
        unsigned j=pick(&seed,i+1);
        Addr tmp=ids[j];ids[j]=ids[i];ids[i]=tmp;
    }
    /* Simulation initializes the ring. The two neighbours never expire. */
    for(unsigned i=0;i<n;i++){
        Node *a=&nodes[ids[i]];
        a->book[0]=ids[(i+n-1)%n];a->book[1]=ids[(i+1)%n];a->count=2;
        a->rng=mix(next(&seed));
    }
    Addr u=ids[0],v=ids[n/2];
    for(unsigned t=1;t<=4*n;t++){
        for(unsigned i=0;i<n;i++){
            Node *a=&nodes[i];
            if(arm==PULL||arm==REPLY){ports[i]=prepare(a);seen[i]=0;}
            else if(arm==RING)ports[i].ask=a->book[pick(&a->rng,2)];
            else{
                unsigned j=pick(&a->rng,n-1);
                ports[i].ask=(Addr)(j+(j>=i));
            }
            check(ports[i].ask<n && ports[i].ask!=i);
        }
        /* Route a read to the requested peer only. All replies were
           locally sampled before the first write of this round. */
        if(arm==PULL||arm==REPLY)for(unsigned i=0;i<n;i++){
            Addr peer=ports[i].ask;
            accept(&nodes[i],(Addr)i,ports[peer].answer);
            if(arm==REPLY && !pick(&nodes[peer].rng,++seen[peer]))
                incoming[peer]=(Addr)i;
        }
        if(arm==REPLY)for(unsigned i=0;i<n;i++)
            if(seen[i])accept(&nodes[i],(Addr)i,incoming[i]);
        if(ports[u].ask==v||ports[v].ask==u){
            check(arm!=RING);
            /* In PULL the maximum reachable ring distance at t is 2^(t-1). */
            if((arm==PULL||arm==REPLY)&&t<10)check((1u<<(t-1))>=n/2);
            return t;
        }
    }
    return 4*n+1;
}
static int quantile(const unsigned hist[],unsigned cap,unsigned pct){
    unsigned count=0;
    for(unsigned i=1;i<=cap;i++){
        count+=hist[i];
        if(100*count>=SAMPLES*pct)return (int)i;
    }
    return -1;
}
int main(void){
    const char *name[]={"ring","pull","reply","direct"};
    puts("seed0,n,arm,roots,cap,met,by_n,capped_mean,p50,p90,mean_requests,mean_hint_bytes");
    for(unsigned n=16;n<=M;n*=4)for(int arm=RING;arm<=DIRECT;arm++){
        unsigned cap=4*n,met=0,hist[LIMIT+2]={0},total=0,by=0;
        Rand seed0=86150001u+1000*n;
        for(unsigned j=0;j<SAMPLES;j++){
            unsigned hit=run(n,arm,seed0+j);
            hist[hit]++;
            total+=hit>cap?cap:hit;
            met+=hit<=cap;by+=hit<=n;
        }
        double mean=(double)total/SAMPLES;
        printf("%u,%u,%s,%d,%u,%u,%u,%.4f,%d,%d,%.2f,%.2f\n",
            seed0,n,name[arm],SAMPLES,cap,met,by,mean,quantile(hist,cap,50),
            quantile(hist,cap,90),mean*n,(arm==PULL||arm==REPLY)?mean*n*sizeof(Addr):0.0);
    }
    return 0;
}
