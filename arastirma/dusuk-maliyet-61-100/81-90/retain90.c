/* Independent CPU test of restoring one displaced predictive connection. */
#include <stdio.h>
#include <stdint.h>
#include <assert.h>
typedef uint8_t Byte;
typedef uint32_t Word;
typedef uint64_t Wide;
enum { INPUTS=12, PAIRS=66, BLOCK=32, ROOTS=128, STAGES=4, EARLY=128 };
enum { RETURN, NOISE, THIRD, BURST, WEAK, SCENES };
enum { KEEP, SCRAMBLE, SEARCH, BLIND, ARMS };
typedef struct { Word x[INPUTS],y; Byte n,on,trial,previous; } Agent;
typedef struct { int wins,early,tail,cold,recall,wrong,first,first_recall,active,checks; } Log;
typedef struct { Byte probe[4],fake; } Lot;
static Byte left[PAIRS+1],right[PAIRS+1];
static Word draw(Wide *s){
    Wide x=*s;x^=x>>12;x^=x<<25;x^=x>>27;*s=x;
    return (Word)((x*2685821657736338717ULL)>>32);
}
static int count(Word x){
    x-=(x>>1)&0x55555555u;
    x=(x&0x33333333u)+((x>>2)&0x33333333u);
    return (int)((((x+(x>>4))&0x0f0f0f0fu)*0x01010101u)>>24);
}
static Byte any_pair(Wide *s){
    Word id=1+draw(s)%PAIRS;
    return (Byte)(id+128*(draw(s)&1));
}
static int predict(Byte code,Word x){
    int p=code&127;
    return p?(int)((x>>left[p]^x>>right[p]^(code>>7))&1u):(int)(x&1);
}
static int score(const Agent *a,Byte code){
    int p=code&127;
    Word z=p?a->x[left[p]]^a->x[right[p]]:a->x[0];
    int v=BLOCK-2*count(z^a->y);
    return code&128?-v:v;
}
/* Returns 1 on cold installation and 2 on an old-slot installation.
   No phase, hidden address or future input reaches the learner. */
static int observe(Agent *a,Word x,int y,const Lot *lot,int arm){
    for(int i=0;i<INPUTS;i++)a->x[i]=(a->x[i]<<1)|((x>>i)&1);
    a->y=(a->y<<1)|(Word)y;
    if(++a->n!=BLOCK)return 0;
    a->n=0;
    int active=score(a,a->on),prior=score(a,a->previous),test=score(a,a->trial);
    int best=-1;
    Byte next=0;
    for(int i=0;i<3;i++){
        Byte p=lot->probe[i];
        int v=score(a,p);
        if(v<0){p^=128;v=-v;}
        /* Search uses the extra slot for a fourth fresh proposal below. */
        if(v>best){best=v;next=p;}
    }
    if(arm==SEARCH){
        Byte p=a->previous;
        if(prior<0){prior=-prior;p^=128;}
        if(prior>best){best=prior;next=p;}
    }
    int event=0;
    Byte install=0;
    if(arm!=SEARCH&&a->previous&&a->previous!=a->on&&
       (arm==BLIND?active<=0:(prior>=16&&prior>=active+10))){
        event=2;install=a->previous;
    }else if(a->trial&&test>=12&&test>=active+6){
        event=1;install=a->trial;
    }
    if(event){
        if(a->on)a->previous=arm==SCRAMBLE?lot->fake:a->on;
        a->on=install;
    }
    a->trial=(!event&&best>=16&&best>=active+8)?next:0;
    if(arm==SEARCH)a->previous=lot->probe[3];
    return event;
}
static void run(unsigned seed,int scene){
    const char *sc[]={"aba","noise","third","burst","weak"};
    const char *name[]={"keep","scramble","search","blind"};
    Wide rng=6364136223846793005ULL*seed+1442695040888963407ULL;
    Wide q=rng^0x41b8a9725b86fae7ULL;
    Byte hidden[3];
    for(int j=0;j<3;j++){
        int duplicate;
        do{
            hidden[j]=any_pair(&rng);duplicate=0;
            for(int k=0;k<j;k++)duplicate|=((hidden[j]^hidden[k])&127)==0;
        }while(duplicate);
    }
    int lengths[]={3072+(int)(draw(&rng)%256),3072+(int)(draw(&rng)%256),
                   1024+(int)(draw(&rng)%256),1024+(int)(draw(&rng)%256)};
    Agent state[ARMS]={0};Lot lot={{0},0};
    state[SEARCH].previous=1+(Byte)(draw(&q)%PAIRS);
    int pos=0;
    for(int stage=0;stage<STAGES;stage++){
        Log log[ARMS]={0};
        int n=lengths[stage];
        for(int t=0;t<n;t++,pos++){
            if(pos%BLOCK==0){
                for(int j=0;j<4;j++)lot.probe[j]=(Byte)(1+draw(&q)%PAIRS);
                lot.fake=any_pair(&q);
            }
            Word x=draw(&rng)&4095u;
            int pred[ARMS];
            for(int k=0;k<ARMS;k++)pred[k]=predict(state[k].on,x);
            int id=stage;
            if(stage==2){
                id=0;
                if(scene==THIRD)id=2;
                if(scene==BURST&&t>=64)id=1;
            }
            if(stage==3)id=scene==RETURN||scene==BURST;
            int chance=stage==2&&scene==NOISE?50:stage==2&&scene==WEAK?62:82;
            int valid=chance>50;
            int y=predict(hidden[id],x)^((int)(draw(&rng)%100)>=chance);
            for(int k=0;k<ARMS;k++){
                Agent *a=state+k;Log *l=log+k;
                int hit=pred[k]==y;
                int right=valid&&a->on==hidden[id];
                l->wins+=hit;l->early+=hit&&t<EARLY;l->tail+=hit&&t>=n-256;
                l->active+=right;
                if(right&&!l->first)l->first=t+1;
                Byte old=a->on;
                int action=observe(a,x,y,&lot,k);
                l->checks+=a->n==0;
                assert(a->n==(pos+1)%BLOCK);
                if(action){
                    assert(a->on!=old);
                    if(k==KEEP||k==BLIND)assert(a->previous==old);
                    l->cold+=action==1;
                    if(action==2){
                        l->recall++;
                        if(!valid||a->on!=hidden[id])l->wrong++;
                        else if(!l->first_recall)l->first_recall=t+1;
                    }
                }
            }
        }
        for(int k=0;k<ARMS;k++){
            Log v=log[k];Agent a=state[k];
            assert(v.checks==log[0].checks);
            printf("%u,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%zu\n",
                seed,sc[scene],name[k],stage,n,v.wins,v.early,v.tail,v.cold,v.recall,v.wrong,
                v.first,v.first_recall,v.active,a.on==hidden[0],a.on==hidden[1],
                k!=SEARCH&&a.previous==hidden[0],6*v.checks,sizeof(Agent));
        }
    }
}
int main(void){
    int p=0;
    for(int a=0;a<INPUTS;a++)for(int b=a+1;b<INPUTS;b++){left[++p]=(Byte)a;right[p]=(Byte)b;}
    assert(p==PAIRS);
    puts("seed,scene,arm,phase,n,wins,first128,tail256,installs,recalls,wrong_recalls,first_exact,first_correct_recall,exact_steps,end_A,end_B,stored_A,score_calls,bytes");
    for(unsigned r=0;r<2;r++)for(unsigned j=0;j<ROOTS;j++)for(int s=0;s<SCENES;s++)run(81920101+r*1000000+j,s);
    return 0;
}
