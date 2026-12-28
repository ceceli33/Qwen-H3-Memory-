#define main red_original
#include "red30.c"
#undef main
#include "evidence.h"
#include <time.h>
/* Harder proxy distribution: independently turn half of the rare disagreements
   into agreements. Generate a new matched post-change outcome for each option. */
static void rarer(Stream *w,int c,unsigned seed){
    if(c!=PROXY&&c!=TRUE_PROXY)return;
    unsigned r=seed*1664525u+1013904223u;
    for(int t=w->hi;t<N;t++)for(int i=0;i<2;i++){
        Row *u=w->row+t;
        unsigned x=u->x[i];
        int q=truth(x,w->q)*w->h,z=truth(x,w->r)*w->s;
        int hide=(int)(rnd(&r)>>31);
        if(q!=z&&hide)x^=1u<<pairs[w->r-4][0];
        int p=50+19*q+(c==TRUE_PROXY?22*truth(x,w->r)*w->s:0);
        u->x[i]=(U)x;u->p[i]=(U)p;
        u->y[i]=rnd(&r)%100<(unsigned)p?1:-1;
    }
}
typedef struct {int ready,any,right,flip,final,kept,wins,steps,open,changed;} Trace;
static void measure(const Stream *w,int clocked,Trace *v){
    Gate g={0};Fast *f=&g.f;
    int ready=0,ever=0,right=0,flip=0,kept=1;
    for(int t=0;t<N;t++){
        const Row *u=w->row+t;
        int k=pick(&g,u);
        int z=rankdir(f,w->r)*w->s;
        if(t==w->lo)ready=z==1;
        if(t==w->hi)ready=ready&&f->link[w->r]==w->s&&(f->asleep&(1u<<w->r));
        if(t>=w->hi){
            ever|=z!=0;right|=z>0;flip|=z<0;
            kept&=rankdir(f,w->q)==w->h;
            v->wins+=u->y[k]>0;v->steps++;
            v->open+=g_open(&g)&&!u->ex;
            v->changed+=k!=g_choose(f,u->x[0],u->x[1],u->tie,u->ex,u->draw,0);
        }
        if(clocked)evidence_step(&g,u->x[k],u->y[k]);else corrected(&g,u->x[k],u->y[k],2);
    }
    v->ready+=ready;v->any+=ever;v->right+=right;v->flip+=flip;
    v->final+=rankdir(f,w->r)==w->s;v->kept+=kept&&rankdir(f,w->q)==w->h;
}
int main(void){
    if(information(0,~0u)!=0||information(0xaaaaaaaau,~0u)!=32)return 1;
    puts("set,coincidence,scene,arm,n,ready,ever,same,reverse,final_same,qkeep,reward_pct,changes_per_root,bytes");
    for(int b=0;b<2;b++)for(int rare=0;rare<2;rare++)for(int c=0;c<SCENES;c++){
        if(rare&&c!=PROXY&&c!=TRUE_PROXY)continue;
        Trace v[2]={{0}};
        for(int i=0;i<ROOTS;i++){
            int seed=b?11211001:10211001;
            Stream w;generate(&w,c,seed,i);
            if(rare)rarer(&w,c,(unsigned)(seed+i));
            for(int a=0;a<2;a++)measure(&w,a,v+a);
        }
        for(int a=0;a<2;a++){
            Trace t=v[a];
            printf("%d,%s,%s,%s,%d,%d,%d,%d,%d,%d,%d,%.6f,%.4f,%zu\n",b+1,
            c<PROXY?"na":rare?"15/16":"7/8",names[c],a?"CLOCK":"LOCAL",ROOTS,t.ready,t.any,t.right,t.flip,t.final,t.kept,
            100.*t.wins/t.steps,(double)t.changed/ROOTS,sizeof(Gate));
        }
    }
}
