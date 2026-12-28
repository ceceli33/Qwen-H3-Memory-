/* Two simultaneous recipients. A response can be a reflection of an
   explicitly sent hint, or the sender's own local forecast. No use of
   the outcome before both actions have been committed. */
#include <stdio.h>
#include <stdint.h>
enum {COPY,EQUAL,ONE,DUAL,CHANGE,FLAT,SCENES};
enum {LOCAL,RAW,AGREE,LABEL,GAIN,ARMS};
enum {R=512,L=2048};
typedef struct {unsigned c,x[2],y;} Trial;
typedef struct {int total[2];unsigned n[2],t;} Trace;
typedef struct {unsigned base,win,echo,own,trust,wrong,rescue,harm,same,first,last;} Log;
static uint32_t rnd(uint64_t *r){
    uint64_t x=*r;x^=x>>12;x^=x<<25;x^=x>>27;*r=x;
    return (uint32_t)((x*2685821657736338717ull)>>32);
}
static Trial make(uint64_t *rng,int scene,int phase){
    unsigned c=rnd(rng)&1u;
    unsigned y=rnd(rng)&1u;
    unsigned a=rnd(rng)%100u,b=rnd(rng)%100u;
    unsigned pa=65,pb=65;
    if(scene==ONE){pa=60;pb=90;}
    if(scene==DUAL||scene==CHANGE){pa=c?90:60;pb=c?60:90;}
    if(scene==FLAT)pa=pb=50;
    Trial t={c,{y^(a>=pa),y^(b>=pb)},y};
    if(scene==COPY||(scene==CHANGE&&phase==1)){
        t.x[0]=y^(a>=65);
        t.x[1]=t.x[0];
    }
    return t;
}
/* The same scheduled probes apply to all learning rules. A probe buys
   information but does not override the local decision. */
static int choose(const Trace *q,int arm,unsigned *probe){
    *probe=0;
    if(arm==LOCAL)return -1;
    if(arm==RAW)return 1;
    if((q->t%8)<2){*probe=1;return (int)(q->t%8);}
    int best=-1;
    for(int j=0;j<2;j++)if(q->n[j]>=16&&q->total[j]>0){
        if(best<0||q->total[j]*(int)q->n[best]>q->total[best]*(int)q->n[j])best=j;
    }
    return best;
}
static void feedback(Trace *q,int arm,int choice,unsigned local,unsigned packet,unsigned y){
    q->t++;
    if(choice<0||arm==RAW)return;
    int score;
    if(arm==AGREE)score=2*(packet==local)-1;
    else if(arm==LABEL)score=2*(packet==y)-1;
    else score=8*((packet==y)-(local==y))-1;
    q->total[choice]+=score;
    q->n[choice]++;
    if(q->n[choice]==96){q->n[choice]=48;q->total[choice]/=2;}
}
int main(void){
    const char *scenes[]={"copy","equal","one","dual","change","flat"};
    const char *arms[]={"local","raw","agree","label","gain"};
    static Log logs[SCENES][ARMS][3][2];
    for(unsigned r=0;r<R;r++)for(int s=0;s<SCENES;s++){
        uint64_t rng=(uint64_t)(80530101u+r)*0xd1342543de82ef95ull+0x9e3779b97f4a7c15ull;
        Trace q[ARMS][2][2]={0};
        for(int z=0;z<3;z++)for(int k=0;k<L;k++){
            Trial t=make(&rng,s,z);
            for(int m=0;m<ARMS;m++){
                int ch[2];unsigned probe[2],packet[2],used[2],pred[2];
                for(int i=0;i<2;i++)ch[i]=choose(&q[m][i][t.c],m,probe+i);
                for(int i=0;i<2;i++){
                    packet[i]=ch[i]==1?t.x[1-i]:t.x[i];
                    used[i]=ch[i]>=0&&!probe[i];
                    pred[i]=used[i]?packet[i]:t.x[i];
                }
                for(int i=0;i<2;i++){
                    Log *v=&logs[s][m][z][i];
                    unsigned win=pred[i]==t.y,base=t.x[i]==t.y;
                    v->win+=win;v->base+=base;v->own+=ch[i]==1;v->echo+=ch[i]==0;
                    v->trust+=used[i];v->wrong+=used[i]&&!win;
                    v->rescue+=win&&!base;v->harm+=!win&&base;
                    v->same+=pred[i]==pred[1-i];
                    v->first+=k<256&&used[i];v->last+=k>=L-256&&used[i];
                    feedback(&q[m][i][t.c],m,ch[i],t.x[i],packet[i],t.y);
                }
            }
        }
    }
    puts("scene,arm,phase,receiver,roots,steps,local_pct,accuracy_pct,calls_pct,reflected_pct,peer_pct,trust_pct,wrong_trust_pct,rescue_pct,harm_pct,consensus_pct,net_gain_pp,early_trust_pct,late_trust_pct,state_bytes");
    for(int s=0;s<SCENES;s++)for(int m=0;m<ARMS;m++)for(int z=0;z<3;z++)for(int i=0;i<2;i++){
        Log v=logs[s][m][z][i];
        if(v.win+v.harm!=v.base+v.rescue)return 1;
        if(s==COPY&&(v.rescue||v.harm||(m==GAIN&&v.trust)))return 2;
        if(m>=AGREE&&v.own+v.echo<v.trust)return 3;
        double k=100.0/(R*L);
        printf("%s,%s,%d,%c,%d,%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%zu\n",
            scenes[s],arms[m],z,'A'+i,R,L,k*v.base,k*v.win,k*(v.own+v.echo),k*v.echo,k*v.own,
            k*v.trust,k*v.wrong,k*v.rescue,k*v.harm,k*v.same,
            k*((double)v.win-v.base-0.125*(v.own+v.echo)),8*k*v.first,8*k*v.last,
            m>=AGREE?2*sizeof(Trace):0);
    }
    return 0;
}
