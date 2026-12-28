/* QHM 81-90 adversarial diagnostic. A trial reveals only the selected
   transmission and its later target. No phase or fault flags in policy. */
#include <stdint.h>
#include <stdio.h>
#include <assert.h>

enum {OLD, R, S, RS, CHOICES};
enum {FIX, RECV, SEND, BOTH, FAINT, FAINT_R, FAINT_S, NOISE, TWIN_R, TWIN_S, SCENES};
enum {HOLD, GUESS, SINGLE, PROBE, CAUTIOUS, SWAP, ARMS};
enum {ROOT=90131001, SEEDS=2048, TEST=128, MAX_BUDGET=1024, LEVELS=4};
static const char *const scene[]={"fixed","recv","send","both","faint","faintR","faintS","noise","twinR","twinS"};
static const char *const arm[]={"hold","guess","single","probe","cautious","swap"};
static const int budget[]={16,64,256,1024};
static const int price[]={0,1,1,2};
static const int quality[SCENES][CHOICES]={
    {85,50,50,50},{50,85,50,50},{50,50,85,50},{50,50,50,85},
    {56,50,50,50},{50,56,50,50},{50,50,56,50},{50,50,50,50},
    {50,85,85,50},{50,85,85,50}
};
typedef struct {int y,u,schedule;} Draw;
typedef struct {int wins[CHOICES],n[CHOICES];} Evidence;
typedef struct {int action,learn,test,extra;} Result;
typedef struct {long count[CHOICES],learn,test,extra,good,heads;double sum,sq;} Stats;
static Stats stats[LEVELS][SCENES][ARMS];

static uint32_t random32(uint64_t *state){
    uint64_t x=*state;x^=x>>12;x^=x<<25;x^=x>>27;*state=x;
    return (uint32_t)((x*2685821657736338717ull)>>32);
}
static void generate(Draw *d,unsigned seed){
    uint64_t u=(uint64_t)seed*0x9e3779b97f4a7c15ull;
    for(int j=0;j<MAX_BUDGET+TEST;j+=4){
        int order[]={OLD,R,S,RS};
        for(int k=3;k>0;k--){
            int i=(int)(random32(&u)%(unsigned)(k+1));
            int temp=order[i];order[i]=order[k];order[k]=temp;
        }
        for(int k=0;k<4;k++){
            d[j+k].y=(int)(random32(&u)&1u);
            d[j+k].u=(int)(random32(&u)%100u);
            d[j+k].schedule=order[k];
        }
    }
}
static int packet(const Draw *d,int sc,int action){
    return d->y^(d->u>=quality[sc][action]);
}
static int query(int policy,int slot){
    if(policy<=GUESS)return OLD;
    if(policy==SINGLE)return 1+(slot&1);
    return slot;
}
static void update(Evidence *e,int policy,int q,int bit,int target){
    if(policy==SWAP&&(q==R||q==S))q=3-q;
    e->wins[q]+=bit==target;
    e->n[q]++;
}
static int decide(const Evidence *e,int policy,int first){
    if(policy==HOLD)return OLD;
    if(policy==GUESS)return e->wins[OLD]*2>=e->n[OLD]?R:S;
    if(policy==SINGLE)return e->wins[first]>=e->wins[3-first]?first:3-first;
    int n=e->n[OLD],result=OLD,best=0;
    int rank[]={first,3-first,RS};
    for(int j=0;j<3;j++){
        int a=rank[j];
        assert(e->n[a]==n);
        /* Expected extra test hits minus four per committed endpoint.
           Compare to zero. Optional guard sqrt(4.10/n) on the margin. */
        int margin=TEST*(e->wins[a]-e->wins[OLD])-4*n*price[a];
        if(margin<=best)continue;
        if(policy==CAUTIOUS&&10LL*margin*margin<=41LL*n*TEST*TEST)continue;
        result=a;best=margin;
    }
    return result;
}
static Result run(const Draw *d,int sc,int policy,int b,int first){
    Evidence e={{0},{0}};
    Result r={0};
    for(int t=0;t<b;t++){
        int q=query(policy,d[t].schedule);
        int bit=packet(d+t,sc,q);
        update(&e,policy,q,bit,d[t].y);
        r.learn+=bit==d[t].y;
        r.extra+=price[q];
    }
    r.action=decide(&e,policy,first);
    for(int t=MAX_BUDGET;t<MAX_BUDGET+TEST;t++)
        r.test+=packet(d+t,sc,r.action)==d[t].y;
    return r;
}
static double root(double x){
    if(x<=0)return 0.;
    double q=x+1.;
    for(int j=0;j<48;j++)q=(q+x/q)*.5;
    return q;
}
int main(void){
    Draw d[MAX_BUDGET+TEST];
    for(int i=0;i<SEEDS;i++){
        generate(d,ROOT+i);
        for(int t=0;t<MAX_BUDGET;t++){
            assert(packet(d+t,RECV,OLD)==packet(d+t,SEND,OLD));
            for(int a=0;a<CHOICES;a++)assert(packet(d+t,TWIN_R,a)==packet(d+t,TWIN_S,a));
        }
        for(int k=0;k<LEVELS;k++){
            Result all[SCENES][ARMS];
            for(int sc=0;sc<SCENES;sc++){
                int best=0;
                for(int a=1;a<CHOICES;a++)if(TEST*(quality[sc][a]-quality[sc][best])>400*(price[a]-price[best]))best=a;
                for(int p=0;p<ARMS;p++){
                    Result v=run(d,sc,p,budget[k],1+(i&1));
                    all[sc][p]=v;
                    Stats *z=&stats[k][sc][p];
                    z->count[v.action]++;z->learn+=v.learn;z->test+=v.test;
                    z->extra+=v.extra;z->heads+=price[v.action];
                    z->good+=quality[sc][v.action]==quality[sc][best] && price[v.action]==price[best];
                    double x=100.*(v.test-all[sc][HOLD].test-4*price[v.action])/TEST;
                    z->sum+=x;z->sq+=x*x;
                }
            }
            for(int p=0;p<ARMS;p++){
                assert(all[TWIN_R][p].action==all[TWIN_S][p].action);
                if(p<=GUESS)assert(all[RECV][p].action==all[SEND][p].action);
            }
        }
    }
    puts("scene,arm,budget,n,hold_n,R_n,S_n,RS_n,best_net_route_pct,probe_acc_pct,test_acc_pct,probed_sides,changed_sides,net_test_over_hold_pp,low95,high95,total_over_hold_pp,state_B");
    for(int k=0;k<LEVELS;k++)for(int sc=0;sc<SCENES;sc++)for(int p=0;p<ARMS;p++){
        Stats *z=&stats[k][sc][p],*base=&stats[k][sc][HOLD];
        double x=z->sum/SEEDS;
        double h=1.96*root((z->sq-x*z->sum)/(SEEDS-1)/SEEDS);
        double total=100.*(z->learn+z->test-base->learn-base->test-4*z->heads)/SEEDS/(TEST+budget[k]);
        printf("%s,%s,%d,%d",scene[sc],arm[p],budget[k],SEEDS);
        for(int i=0;i<CHOICES;i++)printf(",%ld",z->count[i]);
        printf(",%.5f,%.5f,%.5f,%.3f,%.5f,%.5f,%.5f,%.5f,%.5f,%zu\n",
               z->good*100./SEEDS,z->learn*100./SEEDS/budget[k],z->test*100./SEEDS/TEST,
               (double)z->extra/SEEDS,(double)z->heads/SEEDS,x,x-h,x+h,total,sizeof(Evidence));
    }
    return 0;
}
