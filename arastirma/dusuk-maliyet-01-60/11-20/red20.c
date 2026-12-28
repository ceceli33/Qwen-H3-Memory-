/* Additional red-team controls. No label for the other action in this interface. */
#include "active.h"
typedef struct {Active base; short offset;} Guard;
static void guarded_train(Guard *g,unsigned x,int y,int guard){
    act_train(&g->base,x,y);
    if(!guard||g->base.n)return;
    /* One constant-prediction competitor and exactly the original 16 margin. */
    g->offset+=(short)(2*(int)pop(g->base.plane[4])-32);
    int j=absq(act_link(&g->base))-1;
    if(j>=0&&absq(g->base.votes[j])-absq(g->offset)<16)g->base.accepted=0;
}
/* Everything below this line is evaluator-only. */
#include <stdio.h>
enum {LENGTH=1024,EXPL=102,ROOTS=96};
enum {HIDDEN1,HIDDEN2,RARE1,RARE2,OFFSET,BIASED,BALANCED,FAIR,SCENES};
static const char *names[SCENES]={"hidden_single","hidden_pair","rare_single","rare_pair","constant","biased_pair","balanced_pair","fair"};
static const char *arms[]={"random","directed","directed_guard"};
static const int pair[6][3]={{0,1,2},{0,2,3},{0,3,1},{1,2,0},{1,3,2},{2,3,1}};
typedef struct {U x[2],exp,draw,tie; I y[2];} Step;
typedef struct {Step row[LENGTH];int j,sgn,a,b,c,target;} World;
typedef struct {int right,wrong,abstain,everbad,pairs,flips,active,success,points,shift,known;} Totals;
static unsigned rnd(unsigned *s){
    unsigned x=*s;
    x^=x<<13;x^=x>>17;x^=x<<5;
    return *s=x;
}
static int spin(unsigned x,int i){return x&(1u<<i)?1:-1;}
static int evalsign(const World *w,unsigned x){
    if(w->target==0)return w->sgn;
    return w->sgn*(absq(w->target)<5?spin(x,w->c):spin(x,w->a)*spin(x,w->b));
}
static int separates(const World *w,unsigned x){
    return spin(x,w->a)*spin(x,w->b)!=spin(x,w->c);
}
static void setup(World *w,int scenario,int i,unsigned seed){
    unsigned s=2654435761u*(seed+(unsigned)i);
    int k=i%6;
    w->a=pair[k][0];w->b=pair[k][1];w->c=pair[k][2];w->j=5+k;w->sgn=i/6%2?1:-1;
    w->target=scenario==OFFSET||scenario==FAIR?0:
        (scenario==HIDDEN1||scenario==RARE1?w->c+1:w->j)*w->sgn;
    int left=EXPL;
    for(int t=0;t<LENGTH;t++){
        Step *u=&w->row[t];
        u->exp=rnd(&s)%(LENGTH-t)<(unsigned)left; left-=u->exp;
        u->draw=rnd(&s)&1u; u->tie=rnd(&s)&1u;
        for(int q=0;q<2;q++){
            unsigned x=rnd(&s)>>28,z=rnd(&s);
            if(scenario<=RARE2){
                int broken=(scenario==RARE1||scenario==RARE2)&&((z&31u)==0);
                if(separates(w,x)!=broken)x^=1u<<w->c;
            }else if(scenario==OFFSET||scenario==BIASED){
                int desired=(z&7u)==0?-1:1;
                if(spin(x,w->a)*spin(x,w->b)!=desired)x^=1u<<w->b;
            }
            int noise=rnd(&s)%100<(scenario==FAIR?50u:72u)?1:-1;
            u->x[q]=(U)x;u->y[q]=(I)(noise*evalsign(w,x));
        }
    }
}
static int same(const Guard *a,const Guard *b){
    if(a->offset!=b->offset||a->base.n!=b->base.n||
       a->base.best!=b->base.best||a->base.rival!=b->base.rival||
       act_link(&a->base)!=act_link(&b->base))return 0;
    for(int j=0;j<5;j++)if(a->base.plane[j]!=b->base.plane[j])return 0;
    for(int j=0;j<10;j++)if(a->base.votes[j]!=b->base.votes[j])return 0;
    return 1;
}
static int choose(const Guard *g,const Step *u,int arm){
    return act_pick(&g->base,u->x[0],u->x[1],u->exp,u->draw,u->tie,arm!=0);
}
static int audit(const World *w,int arm){
    Guard a={0},b={0},copy={0},mirror={0};
    int expected[10]={0},bias=0,count=0;
    for(int t=0;t<LENGTH;t++){
        const Step *u=&w->row[t];
        int pick=choose(&a,u,arm);
        if(pick<0||pick>1)return 1;
        if(u->exp)count++;
        if(u->exp&&!arm&&pick!=u->draw)return 2;
        if(!u->exp&&pick!=choose(&a,u,0))return 3;
        Step opposite={{u->x[1],u->x[0]},u->exp,1-u->draw,1-u->tie,{u->y[1],u->y[0]}};
        Step diff=*u;
        diff.y[1-pick]*=-1;
        if(t==17||t==31||t==32||t==700)copy=a;
        int rev=choose(&mirror,&opposite,arm),alt=choose(&b,&diff,arm),ct=choose(&copy,u,arm);
        if(rev!=1-pick||alt!=pick||ct!=pick)return 4;
        guarded_train(&a,u->x[pick],u->y[pick],arm==2);
        guarded_train(&b,diff.x[alt],diff.y[alt],arm==2);
        guarded_train(&mirror,opposite.x[rev],opposite.y[rev],arm==2);
        guarded_train(&copy,u->x[ct],u->y[ct],arm==2);
        if(!same(&a,&b)||!same(&a,&copy)||!same(&a,&mirror))return 5;
        for(int j=0;j<10;j++){
            int v=j<4?spin(u->x[pick],j):spin(u->x[pick],pair[j-4][0])*spin(u->x[pick],pair[j-4][1]);
            expected[j]+=v*u->y[pick];
        }
        bias+=u->y[pick];
        if((t+1)%32==0){
            for(int j=0;j<10;j++)if(a.base.votes[j]!=expected[j])return 6;
            if(arm==2&&a.offset!=bias)return 7;
        }
    }
    return count!=EXPL?8:0;
}
static void trial(const World *w,int scene,int arm,Totals *r){
    Guard g={0};int wrong=0,pairs=0;
    for(int t=0;t<LENGTH;t++){
        const Step *u=&w->row[t];int k=choose(&g,u,arm);
        r->success+=u->y[k]>0;
        r->flips+=u->exp&&k!=u->draw;
        if(scene<=RARE2)r->active+=u->exp&&separates(w,u->x[k]);
        guarded_train(&g,u->x[k],u->y[k],arm==2);
        int id=act_link(&g.base);
        wrong|=id!=0&&id!=w->target;
        pairs|=absq(id)==w->j;
    }
    int last=act_link(&g.base);
    r->right+=last!=0&&last==w->target;
    r->wrong+=last!=0&&last!=w->target;
    r->abstain+=last==0;
    r->everbad+=wrong;r->pairs+=pairs;
    for(unsigned x=0;x<16;x++){
        int p=act_score(&g.base,x)*evalsign(w,x);
        int point=p>0?2:p==0?1:0;
        r->points+=point;
        if(separates(w,x))r->shift+=point;
        else r->known+=point;
    }
}
int main(void){
    puts("set,scene,arm,roots,correct_final,wrong_final,abstain_final,wrong_ever,focus_pair_ever,explore_flip,explore_separate,selected_reward_pct,score16_pct,score_aliased_pct,score_separate_pct,model_bytes");
    for(int set=0;set<2;set++){
        unsigned seed=set?830047u:430019u;
        World w,other;
        for(int scene=0;scene<SCENES;scene++){
            Totals values[3]={{0}};
            for(int i=0;i<ROOTS;i++){
                setup(&w,scene,i,seed);
                if(scene==HIDDEN1){
                    setup(&other,HIDDEN2,i,seed);
                    for(int t=0;t<LENGTH;t++)for(int q=0;q<2;q++)
                        if(w.row[t].x[q]!=other.row[t].x[q]||w.row[t].y[q]!=other.row[t].y[q])return 11;
                }
                for(int a=0;a<3;a++){
                    if(i<12){int err=audit(&w,a);if(err)return err;}
                    trial(&w,scene,a,&values[a]);
                }
            }
            for(int a=0;a<3;a++){
                Totals r=values[a];
                if(r.right+r.wrong+r.abstain!=ROOTS)return 9;
                printf("%d,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%.4f,%.4f,%.4f,%.4f,%zu\n",
                       set+1,names[scene],arms[a],ROOTS,r.right,r.wrong,r.abstain,r.everbad,r.pairs,r.flips,
                       scene<=RARE2?r.active:-1,100.*r.success/(ROOTS*LENGTH),scene==FAIR?-1.:100.*r.points/(ROOTS*32),
                       scene<=RARE2?100.*r.known/(ROOTS*16):-1.,scene<=RARE2?100.*r.shift/(ROOTS*16):-1.,
                       a==2?sizeof(Guard):sizeof(Active));
            }
        }
    }
    return 0;
}
