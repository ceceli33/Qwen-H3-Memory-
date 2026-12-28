#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include <time.h>
#include "local.h"
enum {MAX=64,CAL=96,PRE=128,CHANGE=768,BACK=512,T=PRE+CHANGE+BACK};
enum {STABLE,WEAK,PULSE,RETURN,THIRD,SENSOR,LOST,SCENES};
static const char *env[]={"stable","weak","pulse","return","third","sensor","lost"};
static const char *method[]={"hold","fixed16","learn","archive","decoy","peer","global","continuous","yoked","shuffle","onecheck","local","local16"};
static unsigned rnd(Word *s){
    Word x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;
    return (unsigned)((x*2685821657736338717ull)>>32);
}
static Word init(unsigned seed,int d){return seed*6364136223846793005ull+(d+1)*1442695040888963407ull;}
static int sample(Word *s,int p){return (int)(rnd(s)%100)<p;}
static int draw(Word *s,Key k,Query q,int port,int p){
    return sample(s,k.edge==q.edge&&k.port==port?p:50);
}
static void step(Node *n,Ports *s,int port,int hit,int m){
    int last=n->mode==SEARCH&&n->pos==255;
    feedback(n,s,port,hit,m);
    if(last){int e=best(n->score);commit(n,e,n->token[e],m);}
}
/* Separate local apprenticeship. No access to a latent condition in fit_gate.
   In each trial the incumbent and a probe are sampled on separate draws. */
typedef struct {Word h;int value;Byte low[4];} Trial;
static Gate fit_gate(const Trial *t,int shuffle,int repeated){
    Gate result={0,0};int top=0;
    for(int w=8,h=0;w<=64;w*=2,h++){
        int hist[65]={0};
        for(int j=0;j<CAL;j++)hist[repeated?t[j].low[h]:count_last(t[j].h,w)]+=t[(j+(shuffle?37:0))%CAL].value;
        int sum=0;
        for(int i=0;i<=w;i++){
            sum+=hist[i];
            if(sum>top){top=sum;result=(Gate){w,i+1};}
        }
    }
    return result;
}
static void train(unsigned seed,int id,Gate *g,Gate *bad,Gate *raw){
    Word s=init(seed+100000000,id);Trial t[CAL];
    for(int i=0;i<CAL;i++){
        Node n={0};Ports a[4]={0};start(&n,LEARN);
        int z=rnd(&s)%6,p=z==0?70:z==1?50:94;
        Key old={rnd(&s)&3,rnd(&s)&3},k=old;
        int lag=1+(int)(rnd(&s)%64);
        if(z==2||z==3)k.edge=(old.edge+1+rnd(&s)%3)&3;
        Word h=0;
        for(int j=0;j<64;j++){
            int pr=(z==4&&j>=48)||(j>=64-lag&&!same(k,old))?50:p;
            h=(h>>1)|((Word)sample(&s,pr)<<63);
        }
        int probe=0,base=0,after=0;
        for(int j=0;j<PROBE;j++){
            Query q=ask(&n);int port=send_port(a+q.edge,q,n.pos);
            int hit=draw(&s,k,q,port,p);probe+=hit;
            step(&n,a+q.edge,port,hit,LEARN);
            base+=sample(&s,same(k,old)?p:50);
        }
        for(int j=0;j<64;j++)after+=sample(&s,same(k,n.active)?p:50);
        t[i]=(Trial){h,probe+8*after-3*base,{8,16,32,64}};
        Word recent=0;
        for(int j=0;j<512;j++){
            int pr=(z==4&&j>=256&&j<296)||(j>=256&&!same(k,old))?50:p;
            recent=(recent>>1)|((Word)sample(&s,pr)<<63);
            if(j>=63&&j%16==15)for(int a=0;a<4;a++){
                int x=count_last(recent,8<<a);
                if(x<t[i].low[a])t[i].low[a]=x;
            }
        }
    }
    *g=fit_gate(t,0,1);*bad=fit_gate(t,1,1);*raw=fit_gate(t,0,0);
}
typedef struct {int n;Byte to[MAX][4],mark[MAX];Key a[MAX],b[MAX],c[MAX];Gate gate[MAX],sham[MAX],raw[MAX];} Layout;
typedef struct {Byte x[MAX],y[MAX];} Frame;
typedef struct {Frame f[PROBE+T];} Stream;
typedef struct {Node u[MAX];Ports send[MAX][4];} Net;
typedef struct {int total,win,search,recall,wake,restore,early,late,correct,peers,wait,first,focus;} Stat;
typedef struct {Byte alarm[T][MAX];} Trace;
static void layout(Layout *l,int n,unsigned seed){
    Word s=init(seed,n);int order[MAX],off[]={1,-1,n/2-1,1-n/2};l->n=n;
    for(int d=0;d<n;d++)order[d]=d;
    for(int d=n-1;d>0;d--){int j=rnd(&s)%(d+1),a=order[j];order[j]=order[d];order[d]=a;}
    for(int i=0;i<n;i++){
        int d=order[i];
        for(int j=0;j<4;j++)l->to[d][j]=order[(i+off[j]+n)%n];
        Key a={rnd(&s)&3,rnd(&s)&3};l->a[d]=a;
        l->b[d]=(Key){(a.edge+1+rnd(&s)%3)&3,rnd(&s)&3};
        l->c[d]=(Key){(a.edge+1)&3,rnd(&s)&3};
        if(l->c[d].edge==l->b[d].edge)l->c[d].edge=(a.edge+2)&3;
        l->mark[d]=i<n/4;
    }
    /* Independently scatter the perturbed quarter on the overlay. */
    for(int i=n-1;i>0;i--){int j=rnd(&s)%(i+1),v=l->mark[j];l->mark[j]=l->mark[i];l->mark[i]=v;}
}
static int phase(int t){return t<PRE?0:t<PRE+CHANGE?1:2;}
static Key target(const Layout *l,int d,int sc,int t){
    Key k=l->a[d];
    if(!l->mark[d]||phase(t)==0)return k;
    if(sc==SENSOR&&phase(t)==1)k.port=(k.port+1)&3;
    if((sc==RETURN||sc==THIRD)&&phase(t)==1)k=l->b[d];
    if(sc==THIRD&&phase(t)==2)k=l->c[d];
    return k;
}
static void generate(Stream *w,const Layout *l,unsigned seed,int sc){
    Word s=init(seed+3000000,l->n);
    for(int t=-PROBE;t<T;t++){
        Frame *f=w->f+(t+PROBE);
        for(int d=0;d<l->n;d++)f->x[d]=rnd(&s)&15;
        for(int d=0;d<l->n;d++){
            Key k=target(l,d,sc,t);int p=94;
            if(l->mark[d]){
                if(sc==WEAK)p=70;
                if((sc==PULSE&&t>=PRE&&t<PRE+40)||(sc==LOST&&t>=PRE))p=50;
            }
            f->y[d]=((f->x[l->to[d][k.edge]]>>k.port)&1)^(!sample(&s,p));
        }
    }
}
typedef struct {Query q;Byte port,bit;} Lock;
static void lock(const Layout *l,const Net *net,const Byte *sensors,Lock *a,int reverse){
    for(int j=0;j<l->n;j++){
        int d=reverse?l->n-j-1:j;
        const Node *u=net->u+d;Query q=ask(u);int src=l->to[d][q.edge];
        int port=send_port(&net->send[src][q.edge],q,u->pos);
        a[d]=(Lock){q,port,(sensors[src]>>port)&1};
    }
}
static void apply(const Layout *l,Net *net,const Lock *a,const Byte *y,int m,int reverse){
    for(int j=0;j<l->n;j++){
        int d=reverse?l->n-j-1:j;
        int e=a[d].q.edge;
        step(net->u+d,&net->send[l->to[d][e]][e],a[d].port,a[d].bit==y[d],m);
    }
}
static void warm(Net *v,const Layout *l,const Stream *w){
    memset(v,0,sizeof *v);
    for(int d=0;d<l->n;d++)start(v->u+d,LEARN);
    for(int t=0;t<PROBE;t++){
        Lock a[MAX];lock(l,v,w->f[t].x,a,0);apply(l,v,a,w->f[t].y,LEARN,0);
    }
    for(int d=0;d<l->n;d++){
        Node *n=v->u+d;n->have=0;n->old=(Key){0,0};n->gate=l->gate[d];
    }
}
static unsigned play(const Net *v,const Layout *l,const Stream *w,int sc,int m,Trace *trace,Stat (*o)[2],int check){
    Net r=*v;int n=l->n;unsigned hash=0;
    if(m==ONECHECK)for(int d=0;d<n;d++)r.u[d].gate=l->raw[d];
    if(m==SHUFFLE)for(int d=0;d<n;d++)r.u[d].gate=l->sham[d];
    for(int t=0;t<T;t++){
        const Frame *f=&w->f[t+PROBE];Byte fire[MAX]={0},peer[MAX]={0};int any=0;
        for(int d=0;d<n;d++){
            Node *u=&r.u[d];fire[d]=m==YOKED?trace->alarm[t][(d+1)%n]:alarm(u,m);
            if(m==LOCAL||m==LOCAL16)settled(u,fire[d]);
            if(m==LEARN)trace->alarm[t][d]=fire[d];
            if(fire[d]){any=1;if(m==PEER)peer[l->to[d][u->active.edge]]=1;}
        }
        for(int d=0;d<n;d++)if(!r.u[d].mode&&(fire[d]||peer[d]||(m==ALL&&any))){
            if(o)o[phase(t)][l->mark[d]].wake++;
            start(r.u+d,m==YOKED?LEARN:m);
        }
        Lock a[MAX];lock(l,&r,f->x,a,0);
        if(check){
            Net other=r;Lock b[MAX];Layout masked=*l;Frame fake=*f;
            for(int d=0;d<n;d++){
                fake.y[d]^=1;masked.mark[d]^=1;masked.a[d].edge^=3;
                masked.b[d].edge^=3;masked.c[d].edge^=3;
            }
            lock(&masked,&other,fake.x,b,1);
            assert(!memcmp(a,b,n*sizeof(Lock)));
            apply(l,&other,b,f->y,m,1);
            Net c=r;apply(l,&c,a,f->y,m,0);
            assert(!memcmp(&c,&other,sizeof c));
        }
        for(int d=0;d<n;d++){
            Node *u=r.u+d;int hit=a[d].bit==f->y[d],e=a[d].q.edge;
            hash=hash*33u+e+4u*a[d].port+16u*a[d].bit+32u*u->mode+128u*hit;
            if(o){
                int ph=phase(t);Stat *s=&o[ph][l->mark[d]];
                int since=t-(ph==0?0:ph==1?PRE:PRE+CHANGE);
                int until=(ph==0?PRE:ph==1?PRE+CHANGE:T)-t;
                s->focus+=u->mode==FOCUS;s->total++;s->win+=hit;s->search+=u->mode==SEARCH;s->recall+=u->mode==RECALL;
                s->restore+=u->mode==RECALL&&u->pos==31&&(u->score[1]+2*hit-1>u->score[0]);
                s->early+=hit*(since<128);s->late+=hit*(until<=128);
                Key k=target(l,d,sc,t);s->correct+=e==k.edge&&a[d].port==k.port;
                s->peers+=e==k.edge;s->first+=u->mode!=REST&&since<128;
                s->wait+=u->mode==SEARCH&&u->pos>=252;
            }
        }
        apply(l,&r,a,f->y,m,0);
    }
    return hash;
}
static volatile unsigned sink;
int main(int argc,char **argv){
    if(argc!=3)return 1;
    unsigned seed=strtoul(argv[1],NULL,10);int bench=!strcmp(argv[2],"time"),verify=!strcmp(argv[2],"check");
    int gates=!strcmp(argv[2],"gates");
    int runs=bench||verify?1:gates?48:atoi(argv[2]);
    static Stream w;static Trace trace;
    if(gates)puts("seed,group,width,cut,sham_width,sham_cut,single_width,single_cut");
    else if(bench)puts("size,rep,arm,ns_per_group,checksum,state_bytes");
    else if(verify)puts("size,scene,method,steps,checksum");
    else puts("seed,size,scene,arm,phase,marked,groups,total,win,search,recall,wake,restore,early,late,exact,peer,firstwork,tokens,checksum,focus");
    for(int i=0;i<runs;i++){
        Layout l={0};
        clock_t begin=clock();
        for(int d=0;d<MAX;d++)train(seed+i,d,l.gate+d,l.sham+d,l.raw+d);
        if(bench)fprintf(stderr,"calibration_per_group_us,%.4f\n",1e6*(clock()-begin)/CLOCKS_PER_SEC/MAX);
        if(gates){
            for(int d=0;d<MAX;d++)printf("%u,%d,%d,%d,%d,%d,%d,%d\n",seed+i,d,l.gate[d].width,l.gate[d].cut,l.sham[d].width,l.sham[d].cut,l.raw[d].width,l.raw[d].cut);
            continue;
        }
        for(int n=16;n<=64;n*=4){
            layout(&l,n,seed+i);
            for(int sc=0;sc<SCENES;sc++){
                if(bench&&sc!=RETURN)continue;
                Net v;generate(&w,&l,seed+i,sc);warm(&v,&l,&w);
                for(int m=0;m<ARMS;m++){
                    Stat stats[3][2]={0};
                    unsigned h=play(&v,&l,&w,sc,m,&trace,stats,verify);
                    if(verify){
                        assert(h==play(&v,&l,&w,sc,m,&trace,NULL,0));
                        printf("%d,%s,%s,%d,%u\n",n,env[sc],method[m],T,h);
                    }else if(!bench){
                        for(int j=0;j<3;j++)for(int d=0;d<2;d++){
                            Stat a=stats[j][d];
                            printf("%u,%d,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%u,%d\n",seed+i,n,env[sc],method[m],j,d,d?n/4:3*n/4,a.total,a.win,a.search,a.recall,a.wake,a.restore,a.early,a.late,a.correct,a.peers,a.first,a.wait,h,a.focus);
                        }
                    }
                }
                if(bench)for(int rep=-1;rep<9;rep++)for(int k=0;k<ARMS;k++){
                    int m=(k+rep+ARMS)%ARMS;clock_t t=clock();unsigned h=0;
                    for(int a=0;a<3;a++)h+=play(&v,&l,&w,sc,m,&trace,NULL,0);
                    sink=h;
                    if(rep>=0)printf("%d,%d,%s,%.5f,%u,%zu\n",n,rep,method[m],1e9*(clock()-t)/CLOCKS_PER_SEC/(3.*n*T),h,sizeof(Node)+4*sizeof(Ports)+4);
                }
            }
        }
    }
    return 0;
}
