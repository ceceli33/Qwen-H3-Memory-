#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "net.h"
#include "weave.h"
enum {STRONG,WEAK,DUAL,DROP,NOISE,BURST,FREE,STAR,SCENES,N=12288};
static const char *const cases[]={"strong","weak","dual","drop","noise","burst","free","star"};
static const char *const names[]={"LOCAL","FIXED","DIRECT","BRIEF","SHAM","SPARSE","EVENT","DENSE","WEAVE"};
typedef struct {U x[2];signed char y[2];Byte tie,ex,coin,sham;} Row;
typedef struct {Row row[N];Byte ring[G];int id[3][2],cut[4];unsigned init;} World;
static U draw(U *s){
    U x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;return x*2685821657736338717ull;
}
static int key(int a,int b,int neg){
    int v=1+(a<b?a*64+b:b*64+a);return neg?-v:v;
}
static void make(World *w,unsigned seed,int scene){
    U s=seed*6364136223846793005ull+1442695040888963407ull;
    for(int i=0;i<G;i++)w->ring[i]=i;
    for(int i=G-1;i>0;i--){
        int j=draw(&s)%(i+1);Byte t=w->ring[i];w->ring[i]=w->ring[j];w->ring[j]=t;
    }
    int k[4],off=draw(&s)%G;
    for(int i=0;i<4;i++){
        int a=w->ring[(off+i)%G]*4+(draw(&s)%4);
        int b=w->ring[(off+i+8)%G]*4+(draw(&s)%4);
        k[i]=key(a,b,draw(&s)&1);
    }
    if(scene==FREE){
        for(int j=0;j<4;j++){
            int a=draw(&s)%G,b=(a+1+draw(&s)%(G-1))%G;
            int u=draw(&s)%4,v=draw(&s)%4;
            k[j]=key(4*a+u,4*b+v,draw(&s)&1);
            for(int t=0;t<j;t++)if(abs(k[t])==abs(k[j])){j--;break;}
        }
    }
    if(scene==STAR){
        int a=w->ring[off]*4+(draw(&s)%4);
        for(int j=0;j<4;j++){
            int b=w->ring[(off+6+j)%G]*4+(draw(&s)%4);
            k[j]=key(a,b,draw(&s)&1);
        }
    }
    for(int z=0;z<3;z++){
        w->id[z][0]=scene==NOISE||scene==BURST?0:k[z==1?2:0];
        w->id[z][1]=(scene==DUAL||scene==FREE||scene==STAR)?k[z==1?3:1]:scene==DROP&&z!=1?k[1]:0;
    }
    if(scene==DROP)w->id[1][0]=k[0];
    w->init=(unsigned)draw(&s);
    w->cut[0]=0;w->cut[1]=3872+draw(&s)%449;w->cut[2]=7968+draw(&s)%449;w->cut[3]=N;
    int rem=1229,z=0;
    for(int i=0;i<N;i++){
        if(i==w->cut[z+1])z++;
        Row *r=w->row+i;
        r->ex=draw(&s)%(N-i)<(unsigned)rem;rem-=r->ex;
        r->coin=draw(&s)>>63;r->tie=draw(&s)>>63;r->sham=draw(&s)>>63;
        for(int j=0;j<2;j++){
            U x=r->x[j]=draw(&s);
            int v=b_sign(w->id[z][0],x)+b_sign(w->id[z][1],x);
            int p=50+(scene==STRONG?28:14)*v;
            if(scene==BURST && i-w->cut[z]<256)p=50+28*b_sign(k[z],x);
            r->y[j]=draw(&s)%100<(unsigned)p?1:-1;
        }
    }
    if(rem)abort();
}
typedef struct{Net p;Weave w;} State;
static inline int action(const State *s,const Row *r,int mode,Fees *f){
    if(mode==LEGACY)return b_pick(&s->w.base.s,r->x[0],r->x[1],r->tie,r->ex,r->coin);
    return cast50(&s->p,r->x[0],r->x[1],r->tie,r->ex,r->coin,mode,f);
}
static inline void update(State *s,const Row *r,int a,int mode,Fees *f){
    if(mode==LEGACY)weave_train(&s->w,r->x[a],r->y[a]);
    else step50(&s->p,r->x[a],mode==SHAM?2*r->sham-1:r->y[a],mode,f);
}
static int links(const State *s,int mode,int *out){
    if(mode==LEGACY){out[0]=s->w.base.s.live;return !!out[0];}
    int count=0;
    for(int i=0;i<G;i++){
        const Node *n=s->p.nodes+i;
        if(n->stage==2){
            int id=key(i*4+n->a,4*n->peer+n->b,n->flip);
            int dup=0;for(int j=0;j<count;j++)dup|=out[j]==id;
            if(!dup)out[count++]=id;
        }
    }
    return count;
}
static int has(const int *out,int n,int id){
    for(int j=0;j<n;j++)if(out[j]==id)return 1;
    return 0;
}
static void measure(const World *w,unsigned seed,int scene,int mode){
    State s={0};if(mode!=LEGACY)boot(&s.p,w->ring,w->init);
    for(int z=0;z<3;z++){
        int start=w->cut[z],end=w->cut[z+1],len=end-start;
        int a=w->id[z][0],b=w->id[z][1],required=!!a+!!b;
        int wins=0,tail=0,early=0,mute=0,first=len,ever=0,wrong=0,stale=0,exact=0,present=0;
        int out[G],n=0; Fees f={0};
        for(int i=start;i<end;i++){
            const Row *r=w->row+i;
            int c=action(&s,r,mode,&f),win=r->y[c]>0;
            wins+=win;
            if(i>=end-1024){tail+=win;mute+=r->y[r->ex?r->coin:r->tie]>0;}
            if(i<start+512)early+=win;
            update(&s,r,c,mode,&f);
            if((i+1)%32==0||i==end-1){
                n=links(&s,mode,out);
                present=has(out,n,a)+has(out,n,b);
                exact=present==required&&n==required;
                ever|=n>0;wrong+=n>present;
                if(z==1&&has(out,n,w->id[0][1]))stale++;
                if(exact&&first==len)first=i-start+1;
            }
        }
        printf("%u,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%u,%u,%u,%d,%d,%d\n",
               seed,cases[scene],names[mode],z,len,required,present,n,exact,first,ever,wins,tail,mute,early,wrong,
               f.probes,f.checks,f.online,stale,has(out,n,w->id[0][1]),has(out,n,a));
    }
}
static unsigned timed(const World *w,int mode){
    State s={0};if(mode!=LEGACY)boot(&s.p,w->ring,w->init);
    unsigned h=0;
    for(int i=0;i<N;i++){
        const Row *r=w->row+i;
        int a=action(&s,r,mode,NULL);update(&s,r,a,mode,NULL);
        h=1664525u*h+(unsigned)a;
    }
    int out[G];return h+(unsigned)links(&s,mode,out);
}
static volatile unsigned sink;
static void speed(unsigned seed){
    static World w[16];
    puts("work,pass,mode,ns,state,checksum");
    for(int mix=0;mix<2;mix++){
        for(int i=0;i<16;i++)make(w+i,seed+i,mix?DUAL:i%SCENES);
        for(int t=-1;t<9;t++)for(int j=0;j<6;j++){
            int m=(int[]){LOCAL,SPARSE,DIRECT,EVENT,DENSE,LEGACY}[(t+j+6)%6];
            clock_t st=clock();unsigned h=0;
            for(int i=0;i<16;i++)h=h*33u+timed(w+i,m);
            sink=h;
            if(t>=0)printf("%s,%d,%s,%.6f,%zu,%u\n",mix?"dual":"mix",t,names[m],1e9*(clock()-st)/CLOCKS_PER_SEC/(16.*N),m==LEGACY?sizeof(Weave):sizeof(Net),h);
        }
    }
}
#ifndef STUDY_LIB
int main(int argc,char **argv){
    if(argc!=3)return 1;
    unsigned start=strtoul(argv[1],NULL,10);
    if(!strcmp(argv[2],"time")){speed(start);return 0;}
    static World w;int count=atoi(argv[2]);
    puts("seed,case,mode,z,len,required,present,active,exact,first,ever,wins,tail,mute,early,wrong_snap,probes,checks,votes,stale_snap,old2_final,a_final");
    for(int i=0;i<count;i++)for(int scene=0;scene<SCENES;scene++){
        make(&w,start+i,scene);
        for(int m=0;m<COUNT;m++)measure(&w,start+i,scene,m);
    }
    return 0;
}
#endif
