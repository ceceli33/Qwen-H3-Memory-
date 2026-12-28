/* Separate routing stress test. Four previously known peers, one paid call
   per step. No phase/identity is passed to the selector or update rule. */
#include <stdio.h>
#include <stdint.h>

enum {STABLE,SHIFT,WEAK,DECOY,HIDDEN,FLAT,SCENES};
enum {RANDOM,HISTORY,FAST,REOPEN,HYBRID,ARMS};
enum {P=4,L=2048,ROOTS=512};
typedef struct {unsigned n[P],s[P],uses,alarm;} Memory;
typedef struct {unsigned cue,truth,tie,random,ticket[P];} Offer;
typedef struct {unsigned win,hit,stale,early,wrong_run,longest,clear,explore;} Audit;
static uint32_t get32(uint64_t *r){
    uint64_t x=*r;x^=x>>12;x^=x<<25;x^=x>>27;*r=x;
    return (uint32_t)((x*2685821657736338717ull)>>32);
}
static unsigned pick(const Memory *m,int mode,unsigned tie,unsigned lottery){
    if(mode==RANDOM || m->uses%16==15)return lottery;
    unsigned a=tie;
    for(unsigned i=1;i<P;i++){
        unsigned b=(i+tie)%P;
        if((m->s[b]+1)*(m->n[a]+2)>(m->s[a]+1)*(m->n[b]+2))a=b;
    }
    return a;
}
static unsigned update(Memory *m,int mode,unsigned a,unsigned win){
    unsigned regular=m->uses%16!=15;
    m->uses++;
    if(mode==RANDOM)return 0;
    if((mode==REOPEN||mode==HYBRID) && regular && m->n[a]>=16 && 3*m->s[a]>=2*m->n[a]){
        if(win)m->alarm=m->alarm>=2?m->alarm-2:0;
        else m->alarm++;
        if(m->alarm>=6){
            *m=(Memory){.uses=m->uses};
            return 1;
        }
    }
    m->n[a]++;m->s[a]+=win;
    if((mode==FAST||mode==HYBRID)&&m->n[a]==32){m->n[a]=16;m->s[a]=(m->s[a]+1)/2;}
    return 0;
}
static void world(Offer *offers,unsigned map[P],unsigned root){
    uint64_t r=(uint64_t)root*0xd1342543de82ef95ull+0x517cc1b727220a95ull;
    if(!r)r=1;
    for(unsigned i=0;i<P;i++)map[i]=i;
    for(unsigned i=P-1;i;i--){
        unsigned j=get32(&r)%(i+1),tmp=map[i];map[i]=map[j];map[j]=tmp;
    }
    for(int t=0;t<3*L;t++){
        Offer *o=offers+t;
        o->cue=get32(&r)%P;o->truth=get32(&r)%P;
        o->tie=get32(&r)%P;o->random=get32(&r)%P;
        for(int j=0;j<P;j++)o->ticket[j]=get32(&r)%100;
    }
}
int main(void){
    static Offer offers[3*L];
    static uint64_t totals[SCENES][ARMS][3][8];
    const char *names[]={"stable","shift","weak","decoy","hidden","flat"};
    const char *arms[]={"random","history","fast","reopen","hybrid"};
    for(unsigned root=0;root<ROOTS;root++){
        unsigned map[P];world(offers,map,60510101u+root);
        for(int s=0;s<SCENES;s++)for(int m=0;m<ARMS;m++){
            Memory mem[P]={0};
            for(int z=0;z<3;z++){
                Audit a={0};
                for(int t=0;t<L;t++){
                    const Offer *o=offers+z*L+t;
                    unsigned cue=o->cue;
                    unsigned actual=(s==HIDDEN||s==FLAT||(s==DECOY&&z==1))?o->truth:cue;
                    unsigned sw=(s==SHIFT||s==WEAK)&&z==1;
                    unsigned truth=map[(actual+sw)%P];
                    unsigned old=map[(cue+((s==SHIFT||s==WEAK)&&z==2))%P];
                    Memory *row=mem+cue;
                    int explore=m==RANDOM||row->uses%16==15;
                    unsigned action=pick(row,m,o->tie,o->random);
                    if(action>=P)return 1;
                    unsigned hit=action==truth;
                    unsigned power=s==WEAK?14:s==FLAT?0:30;
                    unsigned win=o->ticket[action]<(hit?50+power:50-power);
                    a.explore+=explore;a.win+=win;a.hit+=hit;
                    a.stale+=action==old;
                    a.early+=t<128&&hit;
                    a.wrong_run=hit?0:a.wrong_run+1;
                    if(a.wrong_run>a.longest)a.longest=a.wrong_run;
                    a.clear+=update(row,m,action,win);
                }
                uint64_t *v=totals[s][m][z];
                v[0]+=a.win;v[1]+=a.hit;v[2]+=a.stale;v[3]+=a.early;
                v[4]+=a.longest;v[5]+=a.clear;v[6]+=a.clear>0;v[7]+=a.explore;
            }
        }
    }
    puts("scene,arm,phase,roots,calls_per_root,reward_pct,hit_pct,previous_pct,first128_hit_pct,mean_longest_miss_run,mean_clears,roots_cleared,explore_pct,state_bytes");
    for(int s=0;s<SCENES;s++)for(int m=0;m<ARMS;m++)for(int z=0;z<3;z++){
        uint64_t *v=totals[s][m][z];double k=100.0/(ROOTS*L);
        if(m!=RANDOM&&v[7]!=totals[s][HISTORY][z][7])return 2;
        printf("%s,%s,%d,%d,%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%u,%.5f,%zu\n",
            names[s],arms[m],z,ROOTS,L,v[0]*k,s==FLAT?-1:v[1]*k,
            ((s==SHIFT||s==WEAK)&&z>0)||(s==DECOY&&z==1)?v[2]*k:-1,
            s==FLAT?-1:v[3]*100.0/(ROOTS*128),s==FLAT?-1:v[4]/(double)ROOTS,
            v[5]/(double)ROOTS,(unsigned)v[6],v[7]*k,m==RANDOM?0:P*sizeof(Memory));
    }
    return 0;
}
