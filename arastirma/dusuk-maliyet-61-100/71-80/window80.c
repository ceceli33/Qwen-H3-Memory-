/* Standalone horizon selection test. Only learn() updates state from the chosen outcome.
   The evaluator and its hidden values are outside the learner. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
enum { W64, W256, W1024, LEARNED, SHUFFLED, ARMS };
enum { WEAK, MEDIUM, FAST, MIXED, NULLWORLD, SCENES };
enum { ROOTS=256, WARM=1024, TEST=8192, FIRST=78100101 };
typedef struct { unsigned char bits[8]; int16_t sum; uint16_t n; } Short;
typedef struct { unsigned char bits[32]; int16_t sum; uint16_t n; } Mid;
typedef struct { unsigned char bits[128]; int16_t sum; uint16_t n; } Long;
typedef struct {unsigned char bits[128];int16_t sum[3];uint16_t n;int32_t gain[2];} State;
typedef struct {int p[3],k,x;} Decision;
static const int width[3]={64,256,1024};
static const char *const arms[ARMS]={"w64","w256","w1024","learn","shuffle"};
static const char *const scenes[SCENES]={"weak","medium","fast","mixed","noise"};
/* Track 256 and 1024 differential gains against 64. Scale is 1024^2. */
static Decision decide(const State *s,int arm,unsigned r){
    Decision d={{0},0,0};
    for(int i=0;i<3;i++){
        int n=s->n<width[i]?s->n:width[i];
        d.p[i]=n?1024*s->sum[i]/n:0;
    }
    int32_t top=0;
    for(int i=1;i<3;i++)if(s->gain[i-1]>=top){
        d.k=i;top=s->gain[i-1];
    }
    int offset=(int)(((uint64_t)r*3)>>32);
    d.k=(d.k+offset*(arm==SHUFFLED))%3;
    if(arm<LEARNED)d.k=arm;
    d.x=d.p[d.k]?(d.p[d.k]>0?1:-1):((r&1)?1:-1);
    return d;
}
static void learn(State *s,const Decision *d,int reward){
    int z=d->x*reward,err[3];
    for(int i=0;i<3;i++){
        int e=1024*z-d->p[i];err[i]=e*e;
    }
    for(int i=0;i<2;i++){
        int32_t g=s->gain[i];
        s->gain[i]=g-g/256+(err[0]-err[i+1]);
    }
    for(int i=0;i<3;i++){
        int j=((int)s->n+1024-width[i])&1023;
        int old=s->n>=width[i]?2*((s->bits[j>>3]>>(j&7))&1)-1:0;
        s->sum[i]=(int16_t)(s->sum[i]+z-old);
    }
    unsigned pos=s->n&1023,mask=1u<<(pos&7);
    s->bits[pos>>3]=(unsigned char)((s->bits[pos>>3]&~mask)|(z>0?mask:0u));
    ++s->n;
}
static uint64_t draw(uint64_t *x){
    *x^=*x>>12;*x^=*x<<25;*x^=*x>>27;return *x*2685821657736338717ull;
}
typedef struct {double v,v2;} Stat;
static void add(Stat *a,double x){a->v+=x;a->v2+=x*x;}
static double ci(Stat a){
    double v=(a.v2-a.v*a.v/ROOTS)/((ROOTS-1.)*ROOTS);
    if(v<=0)return 0;
    double s=1+v;
    for(int i=0;i<32;i++)s=(s+v/s)/2;
    return 1.96*s;
}
typedef struct {unsigned hits,wins,uses[3];double loss;Stat diff;} Scores;
static void run(int world,unsigned seed,Scores *scores){
    uint64_t tape=seed*6364136223846793005ull+1442695040888963407ull;
    uint64_t clock=tape^0xc222812b70a6d9d3ull;
    int direction=(draw(&clock)>>63)?1:-1;
    int next=0,kind=0,mag=0;
    State a[ARMS]={0};int won[ARMS]={0};
    signed char ref[WARM+TEST];
    for(int t=0;t<WARM+TEST;t++){
        if(t==next){
            kind=world==MIXED?((t/2048)%2?FAST:WEAK):world;
            direction=-direction;
            if(kind==FAST){mag=25;next=t+128+(int)(draw(&clock)%129);}
            else if(kind==MEDIUM){mag=10;next=t+640+(int)(draw(&clock)%385);}
            else {mag=kind==NULLWORLD?0:4;next=WARM+TEST;}
            if(world==MIXED&&next>(t/2048+1)*2048)next=(t/2048+1)*2048;
        }
        unsigned r=(unsigned)(draw(&tape)>>32);
        int lottery[2];lottery[0]=(int)(draw(&tape)%100);lottery[1]=(int)(draw(&tape)%100);
        for(int k=0;k<ARMS;k++){
            Decision d=decide(&a[k],k,r);
            int y=lottery[d.x>0]<(50+direction*mag*d.x)?1:-1;
            if(t>=WARM){
                int e=d.p[d.k]-1024*d.x*y;
                scores[k].loss+=(double)(e*e)/(4.*1024*1024);
                won[k]+=y>0;scores[k].hits+=d.x==direction;
                scores[k].uses[d.k]++;
            }
            learn(&a[k],&d,y);
            if(k==LEARNED&&seed==FIRST){
                ref[t]=(signed char)(d.x*y);
                for(int i=0;i<3;i++){
                    int v=0;
                    for(int j=t;j>=0&&j>t-width[i];j--)v+=ref[j];
                    if(v!=a[k].sum[i])abort();
                }
            }
        }
    }
    for(int k=0;k<ARMS;k++){
        scores[k].wins+=won[k];
        add(&scores[k].diff,100.*(won[LEARNED]-won[k])/TEST);
    }
}
int main(void){
    const size_t bytes[]={sizeof(Short),sizeof(Mid),sizeof(Long),sizeof(State),sizeof(State)};
    puts("scene,arm,seed0,roots,warm,test_per_root,win_pct,correct_direction_pct,brier,share64,share256,share1024,learn_minus_win_pp,lo95,hi95,standalone_bytes,driver_state_bytes");
    for(int w=0;w<SCENES;w++){
        Scores scores[ARMS]={0};
        for(unsigned j=0;j<ROOTS;j++)run(w,FIRST+j,scores);
        for(int k=0;k<ARMS;k++){
            Scores v=scores[k];double n=ROOTS*TEST,z=v.diff.v/ROOTS,b=ci(v.diff);
            if(v.uses[0]+v.uses[1]+v.uses[2]!=ROOTS*TEST)return 2;
            printf("%s,%s,%d,%d,%d,%d,%.6f,%.6f,%.7f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%zu,%zu\n",
                scenes[w],arms[k],FIRST,ROOTS,WARM,TEST,100.*v.wins/n,
                w==NULLWORLD?-1.:100.*v.hits/n,v.loss/n,
                100.*v.uses[0]/n,100.*v.uses[1]/n,100.*v.uses[2]/n,z,z-b,z+b,bytes[k],sizeof(State));
        }
    }
    return 0;
}
