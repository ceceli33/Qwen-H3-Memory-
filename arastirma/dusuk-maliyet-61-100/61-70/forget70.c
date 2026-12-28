/* QHM 61-70. Diagnostic with bandit feedback. The selector receives the
   index of a single chosen peer and that peer's sampled reward bit only. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
enum { SLOW, FAST, MEDIUM, ADAPT, METHODS };
enum { WEAK, PULSE, CHANGE, REPEAT, BASE, SCENES };
enum { ROOTS=1024, STEPS=2048, Q=1024, FIRST=67510001 };
static const char *const name[METHODS]={"slow","fast","medium","adaptive"};
static const char *const env[SCENES]={"weak","mislead16","permanent","repeat","stable"};
typedef struct { int16_t p[2]; } Estimate;
typedef struct { Estimate slow,fast; int32_t gain; } Learner;
static int fast(const Learner *s,int m){
    return m==FAST||(m==ADAPT&&s->gain>Q*Q/4);
}
static int predict(const Learner *s,int m,int a){
    return fast(s,m)?s->fast.p[a]:s->slow.p[a];
}
static int choose(const Learner *s,int m,unsigned r){
    int p=predict(s,m,0),q=predict(s,m,1);
    if((r&7)==0||p==q)return (r>>3)&1;
    return q>p;
}
static void move(int16_t *p,int target,int d){
    int v=(d-1)*(*p)+target;
    *p=(int16_t)((v+d/2)/d);
}
static void learn(Learner *s,int m,int a,int reward){
    int y=Q*reward;
    if(m==ADAPT){
        int u=y-s->slow.p[a],v=y-s->fast.p[a];
        /* Both are scored on the same next observation, before updating. */
        s->gain=(15*s->gain)/16+u*u-v*v;
    }
    if(m!=FAST)move(&s->slow.p[a],y,m==MEDIUM?8:32);
    if(m==FAST||m==ADAPT)move(&s->fast.p[a],y,4);
}
typedef struct { int hit,win,swift,wrong_early,swift_early,wrong_late,swift_late; double loss; } Score;
typedef struct { double total,sq; } Stat;
static void add(Stat *s,double d){s->total+=d;s->sq+=d*d;}
static double half(Stat s){
    double d=(s.sq-s.total*s.total/ROOTS)/((ROOTS-1.)*ROOTS);
    if(d<=0)return 0;
    double v=d>1?d:1;
    for(int i=0;i<32;i++)v=(v+d/v)/2;
    return 1.96*v;
}
static uint64_t draw(uint64_t *r){
    uint64_t x=*r;x^=x>>12;x^=x<<25;x^=x>>27;*r=x;
    return x*2685821657736338717ull;
}
typedef struct {Stat hits,win,loss,swift,before,after,start,end,diff;} Tot;
int main(void){
    Tot t[SCENES][METHODS]={0};
    unsigned checks=0;
    for(unsigned j=0;j<ROOTS;j++){
        uint64_t r=(FIRST+j)*6364136223846793005ull+1442695040888963407ull;
        int onset=400+(int)(draw(&r)%225),initial=(int)(draw(&r)>>63);
        int offset=(int)(draw(&r)%11)-5;
        Learner s[SCENES][METHODS];
        Score score[SCENES][METHODS]={0};
        for(int k=0;k<SCENES;k++)for(int m=0;m<METHODS;m++)
            s[k][m]=(Learner){{{512,512}},{{512,512}},0};
        for(int i=0;i<STEPS;i++){
            unsigned coin=(unsigned)(draw(&r)>>32);
            int lottery[2];lottery[0]=draw(&r)%100;lottery[1]=draw(&r)%100;
            int phase=i-onset;
            for(int k=0;k<SCENES;k++){
                int shift=phase>=0&&(k==CHANGE||(k==REPEAT&&(phase/96)%2==0));
                int target=initial^shift;
                int advertised=target^(k==PULSE&&phase>=0&&phase<16);
                for(int m=0;m<METHODS;m++){
                    Learner *a=&s[k][m];Score *q=&score[k][m];
                    int pick=choose(a,m,coin);
                    int prob=50+offset+(pick==advertised?1:-1)*(k==WEAK?8:20);
                    int reward=lottery[pick]<prob;
                    int use=fast(a,m),wrong=pick!=target;
                    if(phase>=0&&phase<16){q->wrong_early+=wrong;q->swift_early+=use;}
                    if(phase>=16&&phase<144){q->wrong_late+=wrong;q->swift_late+=use;}
                    if(phase>=0&&phase<1344){
                        int err=Q*reward-predict(a,m,pick);
                        q->hit+=!wrong;q->win+=reward;q->swift+=use;
                        q->loss+=(double)(err*err)/(Q*Q);
                    }
                    learn(a,m,pick,reward);
                    if(k==CHANGE&&phase<16){
                        Learner *b=&s[PULSE][m];
                        if(a->gain!=b->gain)abort();
                        for(int z=0;z<2;z++)if(a->fast.p[z]!=b->fast.p[z]||
                           a->slow.p[z]!=b->slow.p[z])abort();
                        checks++;
                    }
                }
            }
        }
        for(int k=0;k<SCENES;k++)for(int m=0;m<METHODS;m++){
            Score v=score[k][m];Tot *z=&t[k][m];
            add(&z->hits,100.*v.hit/1344);
            add(&z->win,100.*v.win/1344);
            add(&z->loss,v.loss/1344);
            add(&z->swift,100.*v.swift/1344);
            add(&z->before,100.*v.wrong_early/16);
            add(&z->after,100.*v.wrong_late/128);
            add(&z->start,100.*v.swift_early/16);
            add(&z->end,100.*v.swift_late/128);
            add(&z->diff,100.*(score[k][ADAPT].hit-v.hit)/1344);
        }
    }
    puts("scene,method,first_seed,roots,steps,hit_pct,observed_win_pct,mse,fast_pct,wrong_0_15,wrong_16_143,fast_0_15,fast_16_143,adaptive_minus_hit_pp,lo95,hi95,state_bytes,matched_prefix_state_checks_total");
    for(int k=0;k<SCENES;k++)for(int m=0;m<METHODS;m++){
        Tot *z=&t[k][m];double d=z->diff.total/ROOTS,c=half(z->diff);
        printf("%s,%s,%d,%d,%d,%.5f,%.5f,%.7f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%zu,%u\n",
            env[k],name[m],FIRST,ROOTS,STEPS,z->hits.total/ROOTS,
            z->win.total/ROOTS,z->loss.total/ROOTS,z->swift.total/ROOTS,
            z->before.total/ROOTS,z->after.total/ROOTS,z->start.total/ROOTS,z->end.total/ROOTS,
            d,d-c,d+c,m==ADAPT?sizeof(Learner):sizeof(Estimate),checks);
    }
    return 0;
}
