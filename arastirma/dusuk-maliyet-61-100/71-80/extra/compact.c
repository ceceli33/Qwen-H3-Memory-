#define main study_main
#include "../study.c"
#undef main
#include <assert.h>
/* Deployment-only snapshot. No learning buffer or partner lookup outside it. */
typedef struct {Rule rule; Send sender; B hist[4];} Tiny;
typedef struct {Tiny t;B lo,hi,count;} Protected;
static void freeze(Tiny *p,const Unit *s){
    p->rule=s->learner.rule[window(&s->learner,FROZEN)];
    p->sender=s->sender;
    memcpy(p->hist,s->history,4);
}
static void pick(const Tiny *t,const Tiny *peer,const Input *a,const Input *b,Trade *q){
    int at=(a->req>>8)&3,sel=at,best=-99;
    for(int i=0;i<4;i++){
        int j=(i+at)&3,v=value(t->rule,t->hist[j]);
        if(v>best){sel=j;best=v;}
    }
    if(!(a->req&15))sel=at;
    int pos=(b->send>>8)&3,port=pos;
    best=-99;
    for(int i=0;i<4;i++){
        int j=(pos+i)&3,v=peer->sender.strength[sel][j];
        if(v>best){port=j;best=v;}
    }
    if(!(b->send&15))port=pos;
    *q=(Trade){sel,port,(b->sensor>>(4*sel+port))&1,value(t->rule,t->hist[sel])>0};
}
static void advance(Tiny *x,B err){
    for(int c=0;c<4;c++)x->hist[c]=(B)(2*x->hist[c]+((err>>c)&1));
}
static int accept(const Protected *p,int wanted){
    return wanted&&(p->count<16||pop(256u*p->hi+p->lo)>=8);
}
static void observe(Protected *p,int benefit_if_used){
    if(!benefit_if_used)return;
    p->hi=(B)(p->hi*2+(p->lo>>7));p->lo=(B)(p->lo*2+(benefit_if_used>0));
    if(p->count<16)p->count++;
}
static int evaluate(const World *w,Unit *s,int mode,int *net){
    Tiny a[2];Protected p[2]={0};
    for(int d=0;d<2;d++){freeze(a+d,s+d);p[d].t=a[d];}
    unsigned h=0;
    for(int i=TRAIN;i<T;i++){
        const Step *t=w->t+i;Trade q[2],r[2];
        if(mode<=0)exchange(s,t,FROZEN,r,0,i);
        if(mode!=0)for(int d=0;d<2;d++)
            pick(mode==2?&p[d].t:a+d,mode==2?&p[1-d].t:a+1-d,t->in+d,t->in+1-d,q+d);
        if(mode==-1)assert(!memcmp(q,r,sizeof q));
        for(int d=0;d<2;d++){
            Trade z=mode==0?r[d]:q[d];
            int use=mode==2?accept(p+d,z.accept):z.accept;
            h=33*h+z.ask+8*z.port+64*z.bit+128*use;
            B err=t->in[d].base^t->in[d].y;int g=benefit(err,z);
            if(net)*net+=g*use;
            if(mode==2){advance(&p[d].t,err);observe(p+d,g*z.accept);}
            else if(mode!=0)advance(a+d,err);
        }
        if(mode<=0)finish(s,t,FROZEN,r,0,i);
    }
    return (int)(h&0x7fffffff);
}
static void train(Unit *s,const World *w){
    memset(s,0,2*sizeof(Unit));
    for(int i=0;i<TRAIN;i++){
        Trade q[2];exchange(s,w->t+i,FROZEN,q,0,i);finish(s,w->t+i,FROZEN,q,0,i);
    }
}
/* Each side wakes independently. The first failing side notifies its
   peer, since replacing its receiver alone cannot repair a stale sender. */
static int wake(const World *w,const Unit *s,int *when){
    Protected a[2]={0};int net=0;*when=N;
    for(int d=0;d<2;d++)freeze(&a[d].t,s+d);
    Unit *b=NULL;
    for(int i=TRAIN;i<T;i++){
        const Step *t=w->t+i;
        if(!b&&(!accept(a,1)||!accept(a+1,1))){
            *when=i-TRAIN;
            b=calloc(2,sizeof *b);assert(b);
            for(int d=0;d<2;d++)memcpy(b[d].history,a[d].t.hist,4);
        }
        Trade q[2];
        if(b)exchange(b,t,GUARD,q,0,i);
        else for(int d=0;d<2;d++)pick(&a[d].t,&a[1-d].t,t->in+d,t->in+1-d,q+d);
        for(int d=0;d<2;d++){
            B e=t->in[d].base^t->in[d].y;
            int g=benefit(e,q[d])*q[d].accept;net+=g;
            if(!b){advance(&a[d].t,e);observe(a+d,g);}
        }
        if(b)finish(b,t,GUARD,q,0,i);
    }
    free(b);
    return net;
}
int main(int argc,char **argv){
    static World w;Unit s[2],u[2];
    int bytes[]={sizeof(Unit),sizeof(Tiny),sizeof(Protected)};
    if(argc==1){
        puts("seed,scene,full_bytes,tiny_bytes,protected_bytes,checked_decisions,net_tiny,net_protected,decisions_per_score,net_wake,sleep_ticks");
        for(int set=0;set<2;set++)for(int j=0;j<128;j++)for(int sc=0;sc<SCENES;sc++){
            int seed=71810001+set*1000000+j;
            make(&w,seed,sc);train(s,&w);memcpy(u,s,sizeof u);
            int x=0,y=0;int h=evaluate(&w,u,-1,&x);
            assert(h==evaluate(&w,s,1,NULL));
            evaluate(&w,s,2,&y);int when=0,z=wake(&w,s,&when);
            printf("%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",seed,env[sc],bytes[0],bytes[1],bytes[2],2*N,x,y,8*N,z,when);
        }
    }else{
        make(&w,atoi(argv[1]),PAIR);train(s,&w);
        puts("rep,method,ns_per_step,checksum,unit_bytes");
        const char *name[]={"full","tiny","protected"};
        for(int j=-1;j<9;j++)for(int k=0;k<3;k++){
            int m=(j+k+3)%3;unsigned h=0;
            clock_t start=clock();
            for(int l=0;l<64;l++){
                if(m==0)memcpy(u,s,sizeof u);
                h+=(unsigned)evaluate(&w,m==0?u:s,m,NULL);
            }
            sink=h;
            if(j>=0)printf("%d,%s,%.5f,%u,%d\n",j,name[m],1e9*(clock()-start)/CLOCKS_PER_SEC/(64.*N),h,bytes[m]);
        }
    }
    return 0;
}
