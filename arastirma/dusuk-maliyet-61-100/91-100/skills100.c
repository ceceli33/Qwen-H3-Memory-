/* Small signed connections. No phase identities are exposed to the learner.
   All arms have the same payload, eight signed comparisons per block and
   exactly one active predictor. */
#include <stdio.h>
#include <stdint.h>
#include <assert.h>
typedef uint8_t B;
typedef uint32_t W;
typedef uint64_t U;
enum { INPUTS=12, PAIRS=66, BLOCK=32, ROOTS=128, STAGES=9, EARLY=128 };
enum { CLEAN, FOURTH, FIFTH, NOISE, SHORT, SCENES };
enum { SEARCH, TWO, THREE, FLEX, FAKE, ARMS };
typedef struct { W x[INPUTS],y; B slot[4],trial,n; } Agent;
typedef struct { int wins,early,tail,fresh,recall,bad,first,from_old,checks,evict,overflow; } Log;
typedef struct { B pair[8],fake; } Draw;
static B left[PAIRS+1],right[PAIRS+1];
static W draw(U *s){
    U x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;
    return (W)((x*2685821657736338717ULL)>>32);
}
static int count(W x){
    x-=(x>>1)&0x55555555u;
    x=(x&0x33333333u)+((x>>2)&0x33333333u);
    return (int)((((x+(x>>4))&0x0f0f0f0fu)*0x01010101u)>>24);
}
static B random_code(U *s){
    W id=1+draw(s)%PAIRS;
    return (B)(id+128*(draw(s)&1));
}
static int predict(B code,W x){
    int p=code&127;
    return p?(int)((x>>left[p]^x>>right[p]^(code>>7))&1u):(int)(x&1);
}
static int score(const Agent *a,B code){
    int p=code&127;
    W z=p?a->x[left[p]]^a->x[right[p]]:a->x[0];
    int v=BLOCK-2*count(z^a->y);
    return code&128?-v:v;
}
static int location(const Agent *a,B code){
    for(int i=0;i<4-a->trial;i++)if(a->slot[i]==code)return i;
    return -1;
}
/* At most three committed codes plus a pending trial, or four committed.
   The last code is either a pending proposal or the oldest reserve. */
static int observe(Agent *a,W x,int y,const Draw *d,int mode,int *cost,int *evicted){
    for(int j=0;j<INPUTS;j++)a->x[j]=(a->x[j]<<1)|((x>>j)&1);
    a->y=(a->y<<1)|(W)y;
    if(++a->n!=BLOCK)return 0;
    a->n=0;
    int live=score(a,a->slot[0]),best=-1,bank=-1,peak=-33,trial=-33;
    B option=0;
    (*cost)++;
    int fresh=0;
    for(int j=1;j<8;j++){
        B old=j<4?a->slot[j]:0;
        B code=old?old:d->pair[fresh++];
        int v=score(a,code);(*cost)++;
        if(!old){
            if(v<0){code^=128;v=-v;}
            if(v>best){best=v;option=code;}
        }else if(j==3&&a->trial)trial=v;
        else if(v>peak){peak=v;bank=j;}
    }
    if(peak>=16&&peak>=live+10){
        B old=a->slot[bank];
        for(int j=bank;j>0;j--)a->slot[j]=a->slot[j-1];
        a->slot[0]=old;
        if(a->trial)a->slot[3]=0;
        a->trial=0;
        return 2;
    }
    if(a->trial&&trial>=12&&trial>=live+6){
        B selected=a->slot[3];a->slot[3]=0;a->trial=0;
        int last=mode==SEARCH?0:mode==TWO?1:mode==THREE?2:3;
        for(int j=last;j>0;j--)a->slot[j]=a->slot[j-1];
        if(mode==FAKE&&a->slot[1])a->slot[1]=d->fake;
        a->slot[0]=selected;
        return 1;
    }
    if(a->trial){a->slot[3]=0;a->trial=0;}
    if(best>=16&&best>=live+8&&location(a,option)<0){
        *evicted+=a->slot[3]!=0;
        a->slot[3]=option;a->trial=1;
    }
    return 0;
}
static int stored(const Agent *a,const B hidden[5]){
    int bits=0;
    for(int i=0;i<5;i++)if(location(a,hidden[i])>=0)bits|=1<<i;
    return bits;
}
static void run(unsigned seed,int scene){
    const char *sc[]={"abc","abcd","abcde","noise","brief"};
    const char *arms[]={"search","two","three","flex","fake"};
    U rng=6364136223846793005ULL*seed+1442695040888963407ULL;
    U q=rng^0x67d55e985a31a78dULL;
    B hidden[5];
    for(int j=0;j<5;j++){
        int duplicate;
        do{
            hidden[j]=random_code(&rng);duplicate=0;
            for(int k=0;k<j;k++)duplicate|=((hidden[j]^hidden[k])&127)==0;
        }while(duplicate);
    }
    /* Same order in all scenes. First test is A or B. */
    int u=(int)(draw(&rng)&1),v=(int)(draw(&rng)&1);
    int order[]={u,v?2:1-u,v?1-u:2};
    Agent agents[ARMS]={0};Draw offer={{0},0};
    int clock=0;
    for(int stage=0;stage<STAGES;stage++){
        int n=(stage<3?3072:stage<5?1536:768)+(int)(draw(&rng)%256);
        int id=stage;
        if(stage==3||stage==4){
            if(scene==CLEAN||scene==SHORT)id=2;
            if(scene==FOURTH)id=3;
            if(scene==NOISE)id=5;
        }else if(stage>=5)id=stage<8?order[stage-5]:(scene==FOURTH||scene==FIFTH?3:u);
        Log log[ARMS]={0};
        int before[ARMS],old[ARMS];
        for(int k=0;k<ARMS;k++){
            before[k]=stored(agents+k,hidden);
            old[k]=id<5&&location(agents+k,hidden[id])>0;
        }
        for(int t=0;t<n;t++,clock++){
            if(clock%BLOCK==0){
                for(int j=0;j<8;j++)offer.pair[j]=(B)(1+draw(&q)%PAIRS);
                offer.fake=random_code(&q);
            }
            W x=draw(&rng)&4095u;
            int pred[ARMS];
            for(int k=0;k<ARMS;k++)pred[k]=predict(agents[k].slot[0],x);
            int target=stage==4&&scene==SHORT&&t>=n-96?3:id;
            int y=target==5?(int)(draw(&rng)&1):predict(hidden[target],x)^((int)(draw(&rng)%100)>=82);
            for(int k=0;k<ARMS;k++){
                Agent *a=agents+k;Log *l=log+k;
                int hit=pred[k]==y;
                l->wins+=hit;l->early+=hit&&t<EARLY;l->tail+=hit&&t>=n-256;
                l->overflow+=!a->trial&&a->slot[3]!=0;
                if(target<5&&a->slot[0]==hidden[target]&&!l->first)l->first=t+1;
                int action=observe(a,x,y,&offer,k,&l->checks,&l->evict);
                if(action==1)l->fresh++;
                if(action==2){
                    l->recall++;
                    if(target==5||a->slot[0]!=hidden[target])l->bad++;
                    else if(old[k]&&target==id&&!l->from_old)l->from_old=t+1;
                }
                if(action==1&&id<5&&a->slot[0]==hidden[id])old[k]=0;
            }
        }
        for(int k=0;k<ARMS;k++){
            Log m=log[k];Agent *a=agents+k;
            assert(m.checks==8*(clock/BLOCK-(clock-n)/BLOCK));
            assert(a->n==clock%BLOCK);
            assert(k==FLEX||k==FAKE||a->trial||!a->slot[3]);
            printf("%u,%s,%s,%d,%c,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%zu\n",
                seed,sc[scene],arms[k],stage,"ABCDEN"[id],n,m.wins,m.early,m.tail,
                m.fresh,m.recall,m.bad,m.first,m.from_old,before[k],stored(a,hidden),m.evict,
                m.overflow,m.checks,sizeof(Agent));
        }
    }
}
int main(void){
    int p=0;
    for(int a=0;a<INPUTS;a++)for(int b=a+1;b<INPUTS;b++){left[++p]=(B)a;right[p]=(B)b;}
    assert(p==PAIRS);
    puts("seed,scene,arm,phase,key,n,wins,first128,tail256,new,recalls,bad,first_exact,from_bank,entry_mask,end_mask,forced_evict,four_steps,score_calls,bytes");
    for(unsigned panel=0;panel<2;panel++)for(unsigned i=0;i<ROOTS;i++)
        for(int scene=0;scene<SCENES;scene++)run(91100101+panel*1000000+i,scene);
    return 0;
}
