/* Red team. Twin worlds share every local forecast and every outcome.
   Each packet contains the prediction for the next tick, before its label.
   Only requested packets are delivered to the learner. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum {HELP,NOISE,ON,OFF,SCENES};
enum {NEVER,ALWAYS,ERROR,PROBE,PAIRED,SHADOW,ARMS};
enum {L=2048,R=512};
typedef struct {unsigned loss8;int score;} Agent;
typedef struct {unsigned target,local,useful,noise;} Tick;
typedef struct {unsigned calls,wins,base,help,harm,early,late,changed;} Total;
static uint32_t rand32(uint64_t *r){
    uint64_t x=*r;x^=x>>12;x^=x<<25;x^=x>>27;*r=x;
    return (uint32_t)((x*2685821657736338717ull)>>32);
}
static unsigned ask(const Agent *p,int arm,unsigned t){
    if(arm==NEVER)return 0;
    if(arm==ALWAYS)return 1;
    if(arm==ERROR){
        unsigned n=0;
        for(unsigned k=0;k<8;k++)n+=(p->loss8>>k)&1u;
        return n>=3;
    }
    return t%8==0||(arm>=PAIRED&&p->score>=8);
}
static void learn(Agent *p,int arm,unsigned local,unsigned request,
                  unsigned reply,unsigned observed){
    p->loss8=((p->loss8<<1)|(local!=observed))&255u;
    if(arm>=PAIRED&&request){
        int delta=(reply==observed)-(local==observed);
        p->score+=delta;
        if(p->score>14)p->score=14;
        if(p->score<0)p->score=0;
    }
}
static void generate(Tick *t,unsigned seed){
    uint64_t r=0x6a09e667f3bcc909ull+0x9e3779b97f4a7c15ull*seed;
    if(!r)r=7;
    for(unsigned i=0;i<3*L;i++){
        /* Hidden predictive sign now, label one tick later.
           Independent noise peer has the same marginal sign frequency. */
        unsigned signal=rand32(&r)&1,flip=rand32(&r)%100<15;
        unsigned y=signal^flip;
        t[i]=(Tick){y,y^(rand32(&r)%100<35),signal,0};
        t[i].noise=rand32(&r)&1;
    }
}
int main(void){
    static Total sum[SCENES][ARMS][3];
    static Tick t[3*L];
    static unsigned twin[ARMS][3*L];
    const char *scene[]={"help","noise","on","off"};
    const char *arms[]={"never","always","error","probe","paired","shadow"};
    for(unsigned root=0;root<R;root++){
        generate(t,71560101u+root);
        for(int s=0;s<SCENES;s++)for(int a=0;a<ARMS;a++){
            Agent p={0};
            for(unsigned i=0;i<3*L;i++){
                unsigned phase=i/L,k=i%L;
                int useful=s==HELP||(s==ON&&phase>0)||(s==OFF&&phase==0);
                Total *v=&sum[s][a][phase];
                unsigned call=ask(&p,a,i);
                if(s==HELP)twin[a][i]=call;
                else if(a<PAIRED&&twin[a][i]!=call)return 2;
                if(s==NOISE)v->changed+=twin[a][i]!=call;
                unsigned local=t[i].local;
                unsigned reply=call?(useful?t[i].useful:t[i].noise):local;
                unsigned predicted=call&&(a!=SHADOW||p.score>=8)?reply:local;
                unsigned y=t[i].target;
                v->base+=local==y;v->calls+=call;v->wins+=predicted==y;
                v->help+=predicted==y&&local!=y;
                v->harm+=predicted!=y&&local==y;
                if(k<256)v->early+=call;
                if(k>=L-256)v->late+=call;
                learn(&p,a,local,call,reply,y);
            }
        }
    }
    puts("scene,arm,phase,roots,steps,local_pct,calls_pct,accuracy_pct,rescue_pct,harm_pct,net08_pct,net_gain08_pp,first256_calls_pct,last256_calls_pct,twin_diff_pct,state_bytes");
    for(int s=0;s<SCENES;s++)for(int a=0;a<ARMS;a++)for(int z=0;z<3;z++){
        Total v=sum[s][a][z];
        if(v.wins+v.harm!=v.base+v.help)return 3;
        double k=100.0/(R*L),net=k*(v.wins-.08*v.calls);
        printf("%s,%s,%d,%d,%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%zu\n",
            scene[s],arms[a],z,R,L,k*v.base,k*v.calls,k*v.wins,k*v.help,k*v.harm,
            net,net-k*v.base,8*k*v.early,8*k*v.late,s==NOISE?k*v.changed:-1,sizeof(Agent));
    }
    return 0;
}
