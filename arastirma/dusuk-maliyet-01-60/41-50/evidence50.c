/* Isolated post-contact confirmation test. Only C I/O is used outside
   the local ranking and confirmation routines. */
#include <stdio.h>

typedef unsigned long long U;
_Static_assert(sizeof(U)==8,"64-bit unsigned long long needed");
enum {ROOTS=32768, METHODS=5, TRIALS=320};
typedef struct {unsigned left,right;int reward;} Sample;
typedef struct {int nominated,accepted,correct,wrong,agree;} Count;

static U random64(U *s){
    U z=(*s+=0x9e3779b97f4a7c15ull);
    z=(z^(z>>30))*0xbf58476d1ce4e5b9ull;
    z=(z^(z>>27))*0x94d049bb133111ebull;
    return z^(z>>31);
}
static int predict(int id,unsigned a,unsigned b){
    int k=(id<0?-id:id)-1;
    return (id<0?-1:1)*((((a>>(k/4))^(b>>(k%4)))&1u)?-1:1);
}
/* Rank exactly sixteen local pairs in their better orientation. */
static int nominate(const Sample *s){
    int best=-1,id=0;
    for(int j=1;j<=16;j++){
        int v=0;
        for(int i=0;i<64;i++)v+=predict(j,s[i].left,s[i].right)*s[i].reward;
        int score=v<0?-v:v;
        if(score>best){best=score;id=v<0?-j:j;}
    }
    return id;
}
static int evidence(int id,const Sample *fresh){
    int h=0;
    for(int i=0;i<64;i++)
        h+=predict(id,fresh[i].left,fresh[i].right)*fresh[i].reward;
    return h;
}
static int confirm(int method,int first,int second,int third,int fourth){
    if(method==0)return first>=28;
    if(first+second+third+fourth<56)return 0;
    if(method==1)return 1;
    if(first<=0||third+fourth<16)return 0;
    if(method==2)return 1;
    if(method==3)return fourth>=12;
    return third>=12&&fourth>=12;
}
static void stream(Sample *s,unsigned seed,int *target){
    U r=0xd08b3f47a42fea7dull*(U)seed;
    U z=random64(&r);
    *target=(int)(z&15u)+1;
    if(z&16u)*target=-*target;
    for(int i=0;i<TRIALS;i++){
        U x=random64(&r),v;
        do v=random64(&r);while(v<16ull); /* 2^64 mod 100 = 16 */
        s[i].left=(unsigned)x&15u;s[i].right=(unsigned)(x>>4)&15u;
        s[i].reward=(int)(v%100);
    }
}
static void trial(Count *c,const Sample *original,int target,int p,int end){
    Sample s[TRIALS];
    for(int i=0;i<TRIALS;i++){
        s[i]=original[i];
        int y=predict(target,s[i].left,s[i].right);
        s[i].reward=s[i].reward<(i<end?p:50)?y:-y;
    }
    int id=nominate(s),a=evidence(id,s+64),b=evidence(id,s+128),
        d=evidence(id,s+192),e=evidence(id,s+256);
    int real=end==TRIALS;
    for(int j=0;j<METHODS;j++){
        int ok=confirm(j,a,b,d,e);
        if(real&&id==target)c[j].nominated++;
        c[j].accepted+=ok;
        c[j].correct+=ok&&real&&id==target;
        c[j].wrong+=ok&&(!real||id!=target);
        c[j].agree+=ok&&id==target;
    }
}
int main(void){
    const char *method[]={"short","long","recent","tail","both_tail"};
    const char *task[]={"noise","p60","p64","p71","p78","pulse64","pulse128","pulse192","pulse256"};
    const int p[]={50,60,64,71,78,78,78,78,78};
    const int end[]={0,320,320,320,320,64,128,192,256};
    enum {T=sizeof(end)/sizeof(end[0])};
    puts("start,task,method,n,check_after_contact,first_possible_open,correct_nomination,opens,correct_persistent,other_opens,correct_pct,other_pct,conditional_accept_pct,opened_pulse_identity");
    for(int set=0;set<2;set++){
        Count c[T][METHODS]={0};
        unsigned base=50410001+1000000u*set;
        for(unsigned k=0;k<ROOTS;k++){
            int target;
            Sample s[TRIALS];
            stream(s,base+k,&target);
            for(int i=0;i<T;i++)trial(c[i],s,target,p[i],end[i]);
        }
        for(int i=0;i<T;i++)for(int j=0;j<METHODS;j++){
            const Count *x=&c[i][j];
            int delay=j?256:64;
            if(x->accepted!=x->correct+x->wrong||x->correct>x->nominated||
               (j>=2&&x->accepted>c[i][j-1].accepted)||
               (i>=5&&j==0&&end[i]>=128&&x->accepted!=c[4][j].accepted))return 2;
            printf("%u,%s,%s,%d,%d,%d,%d,%d,%d,%d,%.6f,%.6f,%.6f,%d\n",
                base,task[i],method[j],ROOTS,delay,64+delay,
                x->nominated,x->accepted,x->correct,x->wrong,
                100.*x->correct/ROOTS,100.*x->wrong/ROOTS,
                x->nominated?100.*x->correct/x->nominated:-1.,
                i>=5?x->agree:-1);
        }
    }
    return 0;
}
