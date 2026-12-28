#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "route.h"
enum {NORMAL,WEAK,ABSENT,ROTATE,TRANSFER,INVERT,UNIFORM,NULLTASK,SCENES,TRAIN=256,TEST=128,T=384};
static const char *const scene[]={"repeat","weak","blind","shift","new","wrong","fresh","noise"};
static const char *const methods[]={"random","relay","peer","both","global","reset","sham","reopen"};
typedef struct{
    Word x[16],local,y,sham;
    unsigned rb[4],rj[4];
    unsigned future;Byte cue,target,tie,pay;
} Event;
static Word draw(Word *r){
    Word x=*r;x^=x>>12;x^=x<<25;x^=x>>27;*r=x;return x*2685821657736338717ull;
}
static void generate(Event *t,unsigned seed,int s){
    Word r=seed*6364136223846793005ull+1442695040888963407ull;
    Byte pool[]={0,1,2,3},slot[4];
    for(int i=3;i>0;i--){int j=draw(&r)%(i+1);Byte tmp=pool[i];pool[i]=pool[j];pool[j]=tmp;}
    for(int i=0;i<4;i++)slot[i]=draw(&r)%4;
    for(int i=0;i<T;i++){
        Event *e=t+i;
        int need=draw(&r)%4,other=(need+1+draw(&r)%3)%4;
        int cue=draw(&r)%100<85?need:other,blind=draw(&r)%4;
        if(s==ABSENT)cue=blind;
        if(s==INVERT&&i>=TRAIN)cue=other;
        e->cue=cue;
        int b=pool[need],j=slot[need],fresh=draw(&r)%4;
        if(s==ROTATE&&i>=TRAIN)b=(b+1)%4;
        if(s==TRANSFER&&i>=TRAIN)j=fresh;
        int id=s==UNIFORM?4*blind+fresh:4*b+j;e->target=s==NULLTASK?255:id;
        e->local=draw(&r);
        for(int k=0;k<16;k++)e->x[k]=draw(&r);
        Word err=0;
        for(int k=0;k<64;k++)err=(err<<1)|(draw(&r)%100>=(unsigned)(s==WEAK?64:78));
        /* +1 encoded as bit 1. Positive agreement iff XOR equals 1. */
        e->sham=draw(&r);
        e->y=s==NULLTASK?e->sham:~(e->local^e->x[id]^err);
        e->sham=draw(&r);
        for(int k=0;k<4;k++){e->rb[k]=(unsigned)draw(&r);e->rj[k]=(unsigned)draw(&r);}
        e->future=(unsigned)draw(&r);e->tie=draw(&r)&1;e->pay=draw(&r)%100;
    }
}
typedef struct {int first,hit,relay,pick,open,win,first16,last32,distinct;} Result;
static unsigned run(const Event *t,int m,int budget,int s,Result *out){
    Route r={0};unsigned hash=0,seen=0;
    for(int i=0;i<T;i++){
        const Event *e=t+i;int c=e->cue;
        if(i==TRAIN&&m==RESET)r=(Route){0};
        int used[4]={0};Address a[4]={{0,0}};
        /* All requests in a round are committed before any chosen response. */
        for(int k=0;k<budget;k++)a[k]=route(&r,c,m,used,e->rb[k],e->rj[k]);
        int best=-100,idx=-1,hit=0,first=4*a[0].b+a[0].j;
        for(int k=0;k<budget;k++){
            int id=a[k].b*4+a[k].j;
            int h=correlation(e->local^e->x[id]^e->y);
            int g=m==SHAM?correlation(e->local^e->x[id]^e->sham):h;
            update(&r,c,m,a[k],g);
            if(h>best){best=h;idx=id;}
            if(out&&i>=TRAIN){hit|=id==e->target;seen|=1u<<id;}
            hash=hash*33u+(unsigned)id;
        }
        if(best<16)idx=-1;
        hash=hash*33u+(unsigned)(idx+1);
        if(out&&i>=TRAIN){
            int good=idx==e->target;
            out->first+=first==e->target;out->relay+=a[0].b==e->target/4;
            out->hit+=hit;out->open+=idx>=0;out->pick+=good;
            if(i<TRAIN+16)out->first16+=first==e->target;
            if(i>=T-32)out->last32+=first==e->target;
            /* Independent next sign. A wrong peer carries no information. */
            int aligned=s==NULLTASK?0:((e->future>>(idx<0?16:idx))&1)==((e->future>>e->target)&1);
            int p=s==NULLTASK?50:50+(aligned?1:-1)*(s==WEAK?14:28);
            out->win+=e->pay<p;
        }
    }
    if(out)for(int i=0;i<16;i++)out->distinct+=(seen>>i)&1;
    return hash;
}
static volatile unsigned sink;
static void speed(unsigned seed){
    static Event t[24][T];
    for(int i=0;i<24;i++)generate(t[i],seed+i,i%SCENES);
    puts("method,budget,pass,ns,bytes,checksum");
    for(int rep=-1;rep<9;rep++)for(int j=0;j<4;j++){
        int k=(rep+4+j)%4,budget=1<<((k+2)%3),m=k==3?RANDOM:BOTH;
        if(m==RANDOM)budget=2;
        unsigned h=0;clock_t st=clock();
        for(int n=0;n<6;n++)for(int i=0;i<24;i++)h=h*33+run(t[i],m,budget,i%SCENES,NULL);
        sink=h;
        if(rep>=0)printf("%s,%d,%d,%.5f,%zu,%u\n",methods[m],budget,rep,1e9*(clock()-st)/CLOCKS_PER_SEC/(6.*24*T),m==RANDOM?(size_t)0:sizeof(Route),h);
    }
}
int main(int argc,char **argv){
    static Event t[T];
    if(argc!=3)return 2;
    unsigned seed=strtoul(argv[1],NULL,10);
    if(!strcmp(argv[2],"time")){speed(seed);return 0;}
    int count=atoi(argv[2]);
    puts("seed,scene,method,budget,first,hit,relay,pick,open,next_reward,first16,last32,distinct,checksum");
    for(int i=0;i<count;i++)for(int s=0;s<SCENES;s++){
        generate(t,seed+i,s);
        for(int b=1;b<=4;b*=2)for(int m=0;m<ARMS;m++){
            Result o={0};unsigned h=run(t,m,b,s,&o);
            if(i==0&&run(t,m,b,s,NULL)!=h)return 3;
            printf("%u,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%u\n",seed+i,scene[s],methods[m],b,o.first,o.hit,o.relay,o.pick,o.open,o.win,o.first16,o.last32,o.distinct,h);
        }
    }
    return 0;
}
