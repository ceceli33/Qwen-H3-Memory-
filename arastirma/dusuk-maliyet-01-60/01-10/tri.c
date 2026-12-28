#include <stdio.h>
#include <time.h>
#include "tri.h"
#if defined(__CHAR_BIT__) && __CHAR_BIT__ != 8
#error 8_bit_bytes_required
#endif
typedef char require_uint32[sizeof(unsigned)==4?1:-1];
typedef unsigned long long U64;
typedef union { Tri tri; Counter cnt; } Learner;
enum { N, T, J14, ZERO, BRIEF };
static const char *arm[]={"COUNTER","PLAIN","LOCAL"};
static const char *scenario[]={"N","T","J14","ZERO","BRIEF"};
static unsigned rng(U64 *s){
    U64 a=(*s+=0x9e3779b97f4a7c15ULL);
    a=(a^(a>>30))*0xbf58476d1ce4e5b9ULL;
    a=(a^(a>>27))*0x94d049bb133111ebULL;
    return (unsigned)((a^(a>>31))>>32);
}
static unsigned roll(U64 *s,unsigned n){
    unsigned z;
    do{ z=rng(s); }while(z<(0u-n)%n);
    return z%n;
}
static void perm(U8 *x,unsigned n,U64 *s){
    for(unsigned i=0;i<n;i++){
        unsigned j=roll(s,i+1);
        if(i!=j)x[i]=x[j];
        x[j]=(U8)i;
    }
}
static int accuracy(Bits a,Bits b){
    Bits d=a^b;
    int k=32;
    while(d){d&=d-1;k--;}
    return k;
}
static unsigned number(const char *s){
    unsigned v=0;
    if(!*s)return 0;
    for(;*s;s++){
        unsigned d=(unsigned)(*s-'0');
        if(d>9||v>(~0u-d)/10)return 0;
        v=10*v+d;
    }
    return v;
}
static Bits current(const Learner *u,int a){return a?working(&u->tri):bits(&u->cnt);}
static Bits cold(const Learner *u,int a){
    if(!a)return bits(&u->cnt);
    return u->tri.saved?u->tri.kept:u->tri.base;
}
static int block(Learner *u,int a,Bits goal,int p,U64 *r,clock_t *cost,int *reward){
    Episode b;
    U8 delivery[48],explore[48];
    for(int g=0;g<3;g++){
        U8 pool[32];perm(pool,32,r);
        for(int i=0;i<16;i++) b.x[16*g+i]=pool[i];
    }
    for(int i=0;i<48;i++){
        delivery[i]=(U8)roll(r,10);
        explore[i]=(U8)roll(r,20);
    }
    clock_t q=clock();
    for(int i=0;i<48;i++)
        b.a[i]=(I8)(a?tri_read(&u->tri,b.x[i]):vote(u->cnt.w[b.x[i]]));
    *cost+=clock()-q;
    for(int j=0;j<16;j++){
        int successes=0;
        for(int i=3*j;i<3*j+3;i++){
            if(explore[i]<2)b.a[i]=(I8)(2*explore[i]-1);
            successes+=delivery[i]<(b.a[i]==at(goal,b.x[i])?p:10-p);
        }
        b.y[j]=(I8)(successes>=2?1:-1);
        *reward+=b.y[j];
    }
    q=clock();
    int alarm=0;
    if(a)alarm=tri_update(&u->tri,&b,a==2);
    else simple_train(&u->cnt,&b);
    *cost+=clock()-q;
    return alarm;
}
static void run(unsigned seed,int a,int condition){
    U64 r=(U64)seed*0x100000001b3ULL;
    U8 order[32];perm(order,32,&r);
    Bits n=0,j=0;
    for(int i=0;i<16;i++)n|=1u<<order[i];
    for(int i=7;i<23;i++)j|=1u<<order[i];
    int t=26+(int)roll(&r,10);
    Learner u={0};
    int pre=0,first=0,before=0,reward=0,unused=0;
    clock_t cost=0;
    Bits target=condition==J14?j:condition==T?~n:n;
    for(int i=-t;i<20;i++){
        if(i==0)before=accuracy(current(&u,a),n);
        Bits y=i<0?n:(condition==BRIEF&&i<3?~n:target);
        int p=i< -8?8:(i>=0&&condition==ZERO?5:6);
        int ev=block(&u,a,y,p,&r,&cost,i<0?&unused:&reward);
        if(ev&&i<0)pre=1;
        if(ev&&i>=0&&!first)first=16*(i+1);
    }
    int live=accuracy(current(&u,a),target);
    int saved=a?u.tri.saved:-1;
    int frozen=accuracy(cold(&u,a),target);
    Learner restore=u;
    U64 rr=r;
    int ret64=0;
    for(int i=1;i<=12;i++){
        block(&restore,a,n,8,&rr,&cost,&unused);
        if(i==4)ret64=accuracy(current(&restore,a),n);
    }
    int ret192=accuracy(current(&restore,a),n);
    for(int i=0;i<96;i++)block(&u,a,target,condition==ZERO?5:6,&r,&cost,&unused);
    int final_live=accuracy(current(&u,a),target);
    int final_saved=a?u.tri.saved:-1;
    int final_cold=accuracy(cold(&u,a),target);
    int old=a?accuracy(u.tri.base,n):-1;
    printf("%u,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%zu,%llu\n",
        seed,arm[a],scenario[condition],t,a?pre:-1,a?(first>0):-1,a?(first?first:320):-1,
        before,live,reward,saved,frozen,ret64,ret192,before-ret64,final_live,
        final_saved,final_cold,old,a?sizeof(Tri):sizeof(Counter),
        (U64)cost*1000000ULL/(U64)CLOCKS_PER_SEC);
}
int main(int argc,char **argv){
    if(argc!=3)return 2;
    unsigned seed=number(argv[1]),count=number(argv[2]);
    if((!seed&&(argv[1][0]!='0'||argv[1][1]))||!count||count-1>~0u-seed)return 2;
    puts("seed,arm,scene,change_block,pre_alarm,hit,delay,before32,live320_32,reward_sum,write320,cold320_32,return64_32,return192_32,loss64_32,live1856_32,write1856,cold1856_32,old32,state_bytes,cpu_us");
    for(unsigned i=0;i<count;i++)for(int j=N;j<=BRIEF;j++)for(int a=0;a<3;a++)run(seed+i,a,j);
    return 0;
}
