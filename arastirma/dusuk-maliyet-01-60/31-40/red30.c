/* Counterexample and two local ablations. No generator data in this section. */
#include "gate.h"
enum {RAW, CREDIT, BOTH, PART, ARMS};
#include "center.h"
static void update(Gate *g,int arm,unsigned x,int y){
    if(arm==RAW)g_train(g,x,y);
    else corrected(g,x,y,arm==BOTH?1:arm==PART?2:0);
}

/* Independent simulator and auditor. */
#include <stdio.h>
enum {N=4096,ROOTS=96,EXP=410};
enum {RETURN,REVERSE,ABSENT,OFFSET,PROXY,TRUE_PROXY,SCENES};
static const char *names[]={"return","reverse","absent","offset","proxy","real_proxy"};
static const char *arms[]={"gate","credit_center","both_center","local_center"};
typedef struct {U x[2],p[2],tie,ex,draw;I y[2];} Row;
typedef struct {Row row[N];int lo,hi,r,q,s,h;} Stream;
typedef struct {int ready,correct,any,permanent,qkeep,allow,changed,early,selected,steps,diff,earlydiff,reverse;} Total;
static unsigned rnd(unsigned *s){
    unsigned x=*s;
    x^=x<<13;x^=x>>17;x^=x<<5;
    return *s=x;
}
static const U pairs[6][2]={{0,1},{0,2},{0,3},{1,2},{1,3},{2,3}};
static int signat(unsigned x,int i){return (x>>i)&1u?1:-1;}
static int truth(unsigned x,int j){
    return j<4?signat(x,j):signat(x,pairs[j-4][0])*signat(x,pairs[j-4][1]);
}
static void generate(Stream *w,int scene,int seed,int i){
    unsigned s=2654435761u*((unsigned)seed+(unsigned)i);
    w->r=4+i%6;w->q=13-w->r;
    w->s=i/6%2?1:-1;w->h=i/12%2?1:-1;
    w->lo=1216+(int)(rnd(&s)%129);
    w->hi=2752+(int)(rnd(&s)%129);
    int rem=EXP;
    for(int t=0;t<N;t++){
        Row *u=&w->row[t];
        u->ex=rnd(&s)%(N-t)<(unsigned)rem;rem-=u->ex;
        u->tie=rnd(&s)&1u;u->draw=rnd(&s)&1u;
        for(int k=0;k<2;k++){
            unsigned x=rnd(&s)>>28;
            int coin=(rnd(&s)&7u)?1:-1;
            int q=truth(x,w->q)*w->h,r=truth(x,w->r)*w->s;
            if(t>=w->hi&&scene>=OFFSET){
                int want=coin*(scene==OFFSET?1:q);
                if(r!=want)x^=1u<<pairs[w->r-4][0];
                r=truth(x,w->r)*w->s;
            }
            int p=50+19*q;
            if(t<w->lo)p+=22*r;
            if(t>=w->hi){
                if(scene==RETURN||scene==TRUE_PROXY)p+=22*r;
                if(scene==REVERSE)p-=22*r;
                if(scene==OFFSET)p+=22;
            }
            u->x[k]=(U)x;u->p[k]=(U)p;u->y[k]=rnd(&s)%100<(unsigned)p?1:-1;
        }
    }
}
static int same(const Gate *a,const Gate *b){
    const Fast *u=&a->f,*v=&b->f;
    if(a->credit!=b->credit||u->n!=v->n||u->hi!=v->hi||u->lo!=v->lo||
       u->asleep!=v->asleep||u->primary!=v->primary||u->secondary!=v->secondary||
       u->transient!=v->transient)return 0;
    for(int j=0;j<5;j++)if(u->plane[j]!=v->plane[j])return 0;
    for(int j=0;j<10;j++)if(u->trace[j]!=v->trace[j]||u->link[j]!=v->link[j])return 0;
    return 1;
}
static int pick(const Gate *a,const Row *u){
    return g_pick(a,u->x[0],u->x[1],u->tie,u->ex,u->draw);
}
static int audit(const Stream *w,int arm){
    Gate a={0},b={0},mir={0},resume={0},reference={0};
    int n=0,gain=0;
    for(int t=0;t<N;t++){
        Row u=w->row[t];
        int k=pick(&a,&u);n+=u.ex;
        if(k<0||k>1||(u.ex&&k!=u.draw))return 1;
        Row reverse={{u.x[1],u.x[0]},{u.p[1],u.p[0]},1-u.tie,u.ex,1-u.draw,{u.y[1],u.y[0]}};
        Row other=u;other.y[1-k]*=-1;
        if(t==7||t==31||t==32||t==w->hi+25||t==3007)resume=a;
        int h=pick(&mir,&reverse),j=pick(&b,&other),l=pick(&resume,&u);
        if(h!=1-k||j!=k||l!=k)return 2;
        if(arm==RAW){
            unsigned id=a.f.transient,m=a.f.lo;
            if(id)gain+=truth(u.x[k],(int)id-1)*u.y[k]*(m==route((int)id-1,1)?1:-1);
            if((t&7)==7){
                if(id)reference.credit=(I)(3*(int)reference.credit/4+gain);
                gain=0;
            }
            fast_update(&reference.f,u.x[k],u.y[k],1);
            if(id!=reference.f.transient||m!=reference.f.lo)reference.credit=0;
        }
        update(&a,arm,u.x[k],u.y[k]);update(&b,arm,other.x[j],other.y[j]);
        update(&mir,arm,reverse.x[h],reverse.y[h]);update(&resume,arm,u.x[l],u.y[l]);
        if(!same(&a,&b)||!same(&a,&mir)||!same(&a,&resume))return 3;
        if(arm==RAW&&!same(&a,&reference))return 4;
        if(arm==CREDIT){
            fast_update(&reference.f,u.x[k],u.y[k],1);
            reference.credit=a.credit;
            if(!same(&a,&reference))return 5;
        }
    }
    return n!=EXP?6:0;
}
static int rankdir(const Fast *f,int j){
    return f->primary==j+1||f->secondary==j+1?f->link[j]:0;
}
static void trial(const Stream *w,int arm,Total *v){
    Gate g={0};Fast *f=&g.f;
    int ready=0,any=0,back=0,rev=0,kept=1;
    for(int t=0;t<N;t++){
        const Row *u=w->row+t;
        int k=pick(&g,u);
        if(t==w->lo)ready=rankdir(f,w->r)==w->s;
        if(t==w->hi)ready=ready&&f->link[w->r]==w->s&&(f->asleep&(1u<<w->r));
        if(t>=w->hi){
            int early=t<w->hi+128;
            int on=rankdir(f,w->r)*w->s;
            any|=ready&&on;back|=ready&&on>0;rev|=ready&&on<0;
            kept&=rankdir(f,w->q)==w->h;
            v->steps++;v->selected+=u->y[k]>0;
            if(f->transient==w->r+1&&g_open(&g)&&!u->ex){
                int d=(int)((f->hi>>u->x[1])&1)-(int)((f->hi>>u->x[0])&1);
                int ref=d?d>0:u->tie;
                v->allow++;v->changed+=k!=ref;v->early+=early&&k!=ref;
                v->diff+=u->p[k]-u->p[ref];
                if(early)v->earlydiff+=u->p[k]-u->p[ref];
            }
        }
        update(&g,arm,u->x[k],u->y[k]);
    }
    int end=rankdir(f,w->r)*w->s;
    v->ready+=ready;v->any+=any;v->correct+=back;v->reverse+=rev;
    v->permanent+=end!=0;v->qkeep+=kept&&rankdir(f,w->q)==w->h;
}
int main(int argc,char **argv){
    (void)argv;
    puts("set,scene,arm,roots,ready,ready_ranked_any,ready_same_ever,ready_reverse_ever,ranked_final,q_continuous,allowed_r,changes_r,early_changes_r,expected_gain_r,early_gain_r,selected_pct,post_steps,bytes,audit");
    for(int b=0;b<2;b++)for(int c=0;c<SCENES;c++){
        Total v[ARMS]={{0}};
        Stream w;
        for(int i=0;i<ROOTS;i++){
            generate(&w,c,argc>1?(b?9211001:8211001):(b?490081:280037),i);
            for(int a=0;a<ARMS;a++){
                if(i<12){int e=audit(&w,a);if(e)return e;}
                trial(&w,a,v+a);
            }
        }
        for(int a=0;a<ARMS;a++){
            Total r=v[a];
            printf("%d,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.2f,%.2f,%.4f,%d,%zu,PASS\n",
                b+1,names[c],arms[a],ROOTS,r.ready,r.any,r.correct,r.reverse,r.permanent,r.qkeep,
                r.allow,r.changed,r.early,.01*r.diff,.01*r.earlydiff,100.*r.selected/r.steps,r.steps,sizeof(Gate));
        }
    }
    return 0;
}
