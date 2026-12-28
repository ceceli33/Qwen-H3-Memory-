#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <assert.h>
#include <time.h>
#include "engine.h"
enum {WARM=128, PERIOD=256, PH=6,T=PERIOD*PH, FRAMES=T+WARM};
enum {STABLE,CYCLE,RECODE,FOURTH,GLITCH,SILENT,SCENES};
static const char *scenario[]={"stable","cycle","recode","fourth","glitch","silent"};
static const char *method[]={"full","poll","ready","scan","feed","auto","forget","one","broad","eager","blind"};
typedef unsigned long long Word;
static unsigned draw(Word *s){
    Word x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;return (x*2685821657736338717ull)>>32;
}
typedef struct {Packet x[MAX];Bits y[MAX];B xs[MAX],ys[MAX];int nx,ny;} Frame;
typedef struct {
    Links l[MAX];Skill k[PH][MAX];B marked[MAX];
    Frame f[FRAMES];int n;
} World;
static World w;
static Bits truth(const Packet *p,int sign){
    Bits y=0;
    for(int i=0;i<16;i++){
        int sum=0;
        for(int j=0;j<5;j++)sum+=((p->x[j]>>i)^(sign>>j))&1;
        y|=(sum>=3)<<i;
    }
    return y;
}
static void make(World *a,unsigned seed,int n,int sc,int rate){
    Word s=seed*6364136223846793005ull+1442695040888963407ull+n;
    int order[MAX];a->n=n;
    for(int i=0;i<n;i++)order[i]=i;
    for(int i=n-1;i>0;i--){int j=draw(&s)%(i+1),k=order[i];order[i]=order[j];order[j]=k;}
    for(int i=0;i<n;i++){
        int d=order[i];Links *l=&a->l[d];
        for(int j=0;j<2;j++)l->near[j]=order[(i+(j?-1:1)+n)%n];
        for(int j=0;j<4;j++)l->far[j]=order[(i+(j&1?-1:1)*(j<2?2:4)+n)%n];
        a->marked[d]=d<n/4;
        int p=draw(&s)&3,z=draw(&s)&31,dir=(draw(&s)&1)?1:3;
        int mask[4]={0,7,25,30};
        for(int ph=0;ph<PH;ph++){
            int k=sc==FOURTH?(int[]){0,1,2,3,0,1}[ph]:ph%3;
            if(!a->marked[d]||sc==STABLE||sc==GLITCH)k=0;
            a->k[ph][d]=(Skill){(p+(sc==RECODE?0:dir*k))&3,z^mask[k]};
        }
    }
    for(int t=0;t<FRAMES;t++){
        Frame *f=a->f+t;f->nx=f->ny=0;
        int ph=t<WARM?0:(t-WARM)/PERIOD,age=(t-WARM)%PERIOD;
        for(int d=0;d<n;d++){
            int change=(int)(draw(&s)&255)<(t<WARM?64:rate);
            if(t>=WARM&&sc==SILENT&&age<64)change=0;
            Packet v;for(int i=0;i<5;i++)v.x[i]=draw(&s)&65535;
            if(!t||change){f->x[d]=v;f->xs[f->nx++]=d;}
            else f->x[d]=(f-1)->x[d];
        }
        for(int d=0;d<n;d++){
            Skill k=a->k[ph][d];
            f->y[d]=truth(f->x+endpoint(a->l,d,k.path),k.sign);
            if(sc==GLITCH&&t>=WARM&&age==32&&a->marked[d])f->y[d]^=0xffff;
            if(!t||f->y[d]!=(f-1)->y[d])f->ys[f->ny++]=d;
        }
    }
}
static void init(Net *v){
    memset(v,0,sizeof *v);
    for(int i=0;i<MAX;i++){
        v->c[i].live.path=v->c[i].old[0].path=v->c[i].old[1].path=NONE;
        clear_fit(v->c+i);
    }
}
static inline void predict(Net *v,const Links *l,const Packet *x,int d,Count *a){
    Skill k=v->c[d].live;if(k.path==NONE)return;
    Bits y=neuron(x+endpoint(l,d,k.path),k.sign);
    if(a){a->compute++;touch(a,l,d,k.path);}
    if(y!=v->out[d]){v->out[d]=y;enqueue(&v->post,d);}
}
static inline void inputs(Net *v,const World *a,int t,int m,Count *z){
    int n=a->n;const Frame *f=a->f+t;
    int dense=m==FULL||m==FEED||(m==AUTO&&f->nx*2>=n);
    for(int j=0;j<v->later.size;j++){
        int d=v->later.id[j];v->later.in[d]=0;
        if(!dense)enqueue(&v->now,d);
    }
    v->later.size=0;
    if(dense){
        for(int d=0;d<n;d++)predict(v,a->l,f->x,d,z);
        return;
    }
    if(m==POLL){
        for(int d=0;d<n;d++){
            Skill k=v->c[d].live;if(k.path==NONE)continue;
            int src=endpoint(a->l,d,k.path);
            if(!t||memcmp(&f->x[src],&(f-1)->x[src],sizeof(Packet)))enqueue(&v->now,d);
        }
    }else if(m==SCAN){
        for(int i=0;i<n;i++)if(!t||memcmp(f->x+i,(f-1)->x+i,sizeof(Packet)))notify(v,a->l,i);
    }else for(int i=0;i<f->nx;i++)notify(v,a->l,f->xs[i]);
    for(int j=0;j<v->now.size;j++){
        int d=v->now.id[j];v->now.in[d]=0;predict(v,a->l,f->x,d,z);
    }
    v->now.size=0;
}
static inline void observe(Net *v,const World *a,int t,int m,Count *z){
    const Frame *f=a->f+t;
    if(m==FULL||m==POLL||m==SCAN){
        for(int d=0;d<a->n;d++)if(!t||f->y[d]!=(f-1)->y[d])enqueue(&v->post,d);
    }else if(m!=BLIND||t<WARM){
        for(int j=0;j<f->ny;j++)enqueue(&v->post,f->ys[j]);
    }
    for(int j=0;j<v->post.size;j++){
        int d=v->post.id[j];v->post.in[d]=0;
        if(z){z->reply++;z->busy[d]=1;}
        Skill prev=v->c[d].live;
        int result=repair(v,a->l,f->x,d,f->y[d],m,z);
        if(z&&result){
            Skill key=v->c[d].live,expected=a->k[(t-WARM)/PERIOD][d];
            int ph=(t-WARM)/PERIOD;
            if(ph&&a->marked[d]&&!z->seen[d]){
                Skill before=a->k[ph-1][d];
                z->seen[d]=1;
                if(!eq(before,expected)&&eq(prev,before)){
                    z->first_diag+=((prev.path==key.path)==(before.path==expected.path));
                    z->first_key+=eq(key,expected);
                }
            }
            z->change++;
            if(!eq(key,expected))z->bad++;
            else if(prev.path==expected.path)z->near_fix++;
            else z->far_fix++;
        }
    }
    v->post.size=0;
}
static void score(const Net *v,const World *a,int t,Count *u){
    int ph=(t-WARM)/PERIOD,age=(t-WARM)%PERIOD;
    const Frame *f=a->f+t;
    for(int d=0;d<a->n;d++){
        int hit=16-bits(v->out[d]^f->y[d]);u->steps++;u->win+=hit;
        if(!a->marked[d])continue;
        Skill k=a->k[ph][d];int src=endpoint(a->l,d,k.path);
        int fresh=memcmp(f->x+src,(f-1)->x+src,sizeof(Packet))!=0;
        u->pre+=hit;u->closed+=eq(v->c[d].live,k);
        if(fresh){u->fresh++;u->hit+=hit;}
        if(age<64){u->first++;u->firsthit+=hit;}
    }
}
static unsigned digest(const Net *v,int n){
    unsigned h=0;
    for(int d=0;d<n;d++)h=h*65599u+v->out[d]+(v->c[d].live.path<<16)+(v->c[d].live.sign<<24);
    return h;
}
static void prime(Net *v,const World *a){
    init(v);
    for(int t=0;t<WARM;t++){inputs(v,a,t,READY,NULL);observe(v,a,t,READY,NULL);}
}
static unsigned run(const Net *start,const World *a,int m,Count *stats){
    Net v=*start;
    for(int t=WARM;t<FRAMES;t++){
        Count *u=stats?stats+(t-WARM)/PERIOD:NULL;
        B busy[MAX];
        if(u){memset(busy,0,a->n);u->busy=busy;}
        inputs(&v,a,t,m,u);
        if(u)score(&v,a,t,u);
        observe(&v,a,t,m,u);
        if(u){
            for(int j=0;j<a->n;j++)u->quiet+=!busy[j];
            u->busy=NULL;
        }
    }
    return digest(&v,a->n);
}
static void check(unsigned seed){
    puts("n,scene,frames,output_checks,checksum");
    for(int j=0;j<32;j++)for(int i=0;i<32;i++){
        Packet p;for(int k=0;k<5;k++)p.x[k]=((i>>k)&1)?65535:0;
        assert(neuron(&p,j)==truth(&p,j));
    }
    for(int n=16;n<=MAX;n*=4)for(int sc=0;sc<SCENES;sc++){
        make(&w,seed,n,sc,sc==STABLE?0:sc==FOURTH?144:16);Net v[6];
        for(int d=0;d<n;d++)for(int r=0;r<4;r++){
            int src=endpoint(w.l,d,r);assert(d==endpoint(w.l,src,r^1));
        }
        for(int m=0;m<6;m++)init(v+m);
        for(int t=0;t<FRAMES;t++){
            if(sc==STABLE&&t>=WARM+8){
                Count cost={0};B busy[MAX]={0};cost.busy=busy;
                Net probe=v[READY];
                inputs(&probe,&w,t,READY,&cost);observe(&probe,&w,t,READY,&cost);
                assert(!cost.compute&&!cost.probes&&!cost.reply);
                assert(!memcmp(&probe,v+READY,sizeof probe));
            }
            for(int m=0;m<6;m++)inputs(v+m,&w,t,m,NULL);
            for(int m=1;m<6;m++)assert(!memcmp(v[0].out,v[m].out,n*sizeof(Bits)));
            for(int m=0;m<6;m++)observe(v+m,&w,t,m,NULL);
            for(int m=1;m<6;m++){
                assert(!memcmp(v[0].c,v[m].c,n*sizeof(Cell)));
                assert(!memcmp(v[0].sub,v[m].sub,n));
            }
        }
        printf("%d,%s,%d,%d,%u\n",n,scenario[sc],FRAMES,n*FRAMES,digest(v,n));
    }
}
static volatile unsigned sink;
static void bench(unsigned seed){
    int rates[]={0,1,4,16,64,256,16,64};
    puts("n,rate256,rep,method,ns_group,checksum,cell_bytes,net_bytes,scene");
    for(int n=16;n<=MAX;n*=4)for(int j=0;j<8;j++){
        int rate=rates[j],sc=j>=6?CYCLE:STABLE;make(&w,seed,n,sc,rate);
        Net v;prime(&v,&w);
        int runs=MAX/n;
        for(int rep=-1;rep<9;rep++)for(int k=0;k<6;k++){
            int m=(k+rep+6)%6;unsigned h=0;
            clock_t t=clock();
            for(int l=0;l<runs;l++)h+=run(&v,&w,m,NULL);
            sink=h;
            if(rep>=0)printf("%d,%d,%d,%s,%.6f,%u,%zu,%zu,%s\n",n,rate,rep,method[m],1e9*(clock()-t)/CLOCKS_PER_SEC/(runs*n*(double)T),h,sizeof(Cell),sizeof(Net),scenario[sc]);
        }
    }
}
int main(int argc,char **argv){
    if(argc!=3)return 1;
    unsigned seed=strtoul(argv[1],NULL,10);
    if(!strcmp(argv[2],"check")){check(seed);return 0;}
    if(!strcmp(argv[2],"time")){bench(seed);return 0;}
    puts("seed,n,scene,arm,phase,slots,wins,fresh,fresh_wins,marked_wins,first,first_wins,exact,compute,probes,post,alarms,restores,installs,near,far,bad,quiet,checksum,first_diag,first_key");
    for(int s=0;s<atoi(argv[2]);s++)for(int n=16;n<=MAX;n*=4)for(int sc=0;sc<SCENES;sc++){
        make(&w,seed+s,n,sc,16);Net v;prime(&v,&w);
        unsigned ref=0;
        for(int m=0;m<ARMS;m++){
            Count a[PH]={0};unsigned h=run(&v,&w,m,a);
            if(m==FULL)ref=h;
            if(m<=AUTO)assert(ref==h);
            for(int j=0;j<PH;j++){
                Count c=a[j];
                printf("%u,%d,%s,%s,%d,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",seed+s,n,scenario[sc],method[m],j,c.steps,c.win,c.fresh,c.hit,c.pre,c.first,c.firsthit,c.closed,c.compute,c.probes,c.reply,c.alarms,c.restore,c.change,c.near_fix,c.far_fix,c.bad,c.quiet,h,c.first_diag,c.first_key);
            }
        }
    }
    return 0;
}
