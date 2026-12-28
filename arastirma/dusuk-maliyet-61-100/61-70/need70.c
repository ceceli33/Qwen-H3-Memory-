/* Independent channel selection diagnostic. No need ID reaches choose().
   Each 1 means a local mistake, observed AFTER the request. */
#include <stdio.h>
typedef unsigned long long Word;
_Static_assert(sizeof(Word)==8,"64-bit words required");
enum {K=8,HORIZON=1024,ROOTS=256,SEG=128};
enum {STABLE,SHIFT,WEAK,BLIND,FRESH,TWIN,SCENES};
enum {RANDOM,SIZE,LAST,DEPEND,ARMS};
typedef struct { Word history[K]; unsigned fill; } Local;
static inline unsigned ones(Word x){
    x-=(x>>1)&0x5555555555555555ULL;
    x=(x&0x3333333333333333ULL)+((x>>2)&0x3333333333333333ULL);
    return (unsigned)((((x+(x>>4))&0x0F0F0F0F0F0F0F0FULL)*0x0101010101010101ULL)>>56);
}
static int choose(const Local *s,unsigned tie,int arm){
    int best=-10000,ans=(int)tie;
    if(arm==RANDOM||s->fill<2)return ans;
    Word m=(1ULL<<(s->fill-1))-1;
    for(int j=0;j<K;j++){
        int k=(tie+j)&7;
        Word x=s->history[k],a=x&m,b=(x>>1)&m;
        int v;
        if(arm==SIZE)v=(int)ones(x);
        else if(arm==LAST)v=(int)(x&1);
        else v=((int)s->fill-1)*(int)ones(a&b)-(int)ones(a)*(int)ones(b);
        if(v>best){best=v;ans=k;}
    }
    return ans;
}
static void observe(Local *s,const unsigned e[K]){
    for(int i=0;i<K;i++)s->history[i]=(s->history[i]<<1)|e[i];
    if(s->fill<64)s->fill++;
}
static unsigned rnd(Word *s){
    Word x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;
    return (unsigned)((x*2685821657736338717ULL)>>32);
}
typedef struct {unsigned hits,early,late,decoy,gains,losses;} Stat;
static void run(unsigned seed,int scene){
    const char *names[]={"stable","shift","weak","blind","fresh","twin"};
    const char *arms[]={"random","size","last","depend"};
    Local s={0};
    Stat stats[ARMS]={{0}};
    Word w=6364136223846793005ULL*seed+1442695040888963407ULL;
    Word tie=w^0x9e3779b97f4a7c15ULL,help=w^0xc2b2ae3d27d4eb4fULL;
    int target=(int)(rnd(&w)%K),decoy=(target+1+(int)(rnd(&w)%7))%K;
    int signal=target;
    /* The twins receive the same temporal mechanism. A hidden fair bit
       assigns usefulness without changing either observed history. */
    if(scene==TWIN&&(rnd(&help)&1))target=decoy;
    for(int t=0;t<HORIZON;t++){
        int req[ARMS];
        unsigned coin=rnd(&tie)%K;
        for(int j=0;j<ARMS;j++)req[j]=choose(&s,coin,j);
        if(scene==FRESH)target=(int)(rnd(&w)%K);
        if(t&&t%SEG==0&&(scene==SHIFT||scene==WEAK)){
            int new_id;
            do new_id=(int)(rnd(&w)%K);while(new_id==target||new_id==decoy);
            target=signal=new_id;
        }
        unsigned e[K];
        for(int k=0;k<K;k++){
            unsigned keep=rnd(&w)%100,base=rnd(&w)%100;
            int noisy=k==decoy&&scene!=TWIN&&scene!=BLIND&&scene!=FRESH;
            int correlated=scene!=BLIND&&scene!=FRESH&&(k==signal||(scene==TWIN&&k==decoy));
            e[k]=base<(noisy?50u:40u);
            if(t&&correlated&&keep<(scene==WEAK?25u:70u))
                e[k]=(unsigned)(s.history[k]&1);
        }
        unsigned helper_error=(rnd(&help)%100)<10;
        for(int j=0;j<ARMS;j++){
            Stat *r=stats+j;
            int hit=req[j]==target;
            r->hits+=hit;
            r->early+=hit&&(t%SEG<32);
            r->late+=hit&&(t%SEG>=64);
            r->decoy+=req[j]==decoy;
            if(hit){
                r->gains+=e[target]&&!helper_error;
                r->losses+=!e[target]&&helper_error;
            }
        }
        observe(&s,e);
    }
    for(int j=0;j<ARMS;j++){
        Stat *r=stats+j;
        printf("%u,%s,%s,%d,%u,%u,%u,%u,%u,%u,%zu\n",seed,names[scene],arms[j],
            HORIZON,r->hits,r->early,r->late,r->decoy,r->gains,r->losses,sizeof s);
    }
}
int main(void){
    puts("seed,scene,arm,requests,hits,early_hits,late_hits,designated_decoy_requests,gains,losses,local_state_bytes");
    for(unsigned panel=0;panel<2;panel++)for(unsigned i=0;i<ROOTS;i++)
        for(int scene=0;scene<SCENES;scene++)run(61701701+1000000*panel+i,scene);
    return 0;
}
