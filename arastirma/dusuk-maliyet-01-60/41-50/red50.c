/* Standalone red-team probe. The starting address is supplied, not discovered. */
#include <stdio.h>
#include <stdint.h>
#include <string.h>

typedef uint64_t Bits;
enum {ROOTS=512,BLOCKS=256,HALF=128,ARMS=4};
enum {TWIN_B,TWIN_C,STAY,SWITCH,BIAS,LOCAL,SKEW,CLEAN,SCENES};
static const char *scene[]={"twin_B","twin_C","rare_stay","rare_switch","biased_null","local_only","skew_true","clean"};
static const char *arms[]={"raw","two_signs","four_cells","challenge"};
typedef struct {int cell[4];} Score;
typedef struct {Score b,r; int rival,vote,blocks; Bits rng;} Node;
typedef struct {int hit,claim,wrong,early,stored,probe,found; long long abstained;} Audit;
static Bits rand64(Bits *p){
    Bits z=(*p+=UINT64_C(0x9e3779b97f4a7c15));
    z=(z^(z>>30))*UINT64_C(0xbf58476d1ce4e5b9);
    z=(z^(z>>27))*UINT64_C(0x94d049bb133111eb);
    return z^(z>>31);
}
static int count(Bits x){
    int r=0;
    while(x){r++;x&=x-1;}
    return r;
}
static int ask(Node *s){
    return s->rival?s->rival:2+(int)(rand64(&s->rng)%14);
}
static void tally(Score *s,Bits a,Bits p,Bits y){
    for(int i=0;i<4;i++){
        Bits z=((i&2)?a:~a)&((i&1)?p:~p);
        s->cell[i]+=count(z&~(p^y))-count(z&(p^y));
    }
}
static int all(const Score *s){
    for(int i=0;i<4;i++)if(s->cell[i]<16)return 0;
    return 1;
}
/* No unrequested group, stream identity or oracle bit in this interface. */
static void learn(Node *s,Bits a,Bits b,Bits y,int addr,Bits msg){
    Bits p=~(a^b),q=~(a^msg);
    tally(&s->b,a,p,y);
    if(!s->rival && count(p^q)<=2)s->rival=addr;
    if(s->rival){
        tally(&s->r,a,q,y);
        Bits d=p^q;
        s->vote+=count(d&~(y^q))-count(d&(y^q));
    }
    s->blocks++;
}
static int choose(const Node *s,int arm){
    const int *t=s->b.cell;
    if(arm==0)return (t[0]+t[1]+t[2]+t[3]>=16*s->blocks);
    if(arm==1)return (t[0]+t[2]>=16 && t[1]+t[3]>=16);
    if(arm==2)return all(&s->b);
    if(s->blocks<64)return 0;
    if(!s->rival||s->vote<=-12)return all(&s->b);
    if(s->vote>=12&&all(&s->r))return s->rival;
    return 0;
}
static int same(const Node *s,const Node *t){
    return s->rng==t->rng&&s->blocks==t->blocks&&s->vote==t->vote&&s->rival==t->rival&&
        !memcmp(s->b.cell,t->b.cell,sizeof s->b.cell)&&!memcmp(s->r.cell,t->r.cell,sizeof s->r.cell);
}
static Bits rare(Bits *r,int k){
    Bits x=~(Bits)0;
    for(int i=0;i<k;i++)x&=rand64(r);
    return x;
}
static int test(int sc,int root,Audit *out,Node *twins){
    Bits r=UINT64_C(320001)+root;
    int c=2+(int)(rand64(&r)%14);
    int truth=(sc==TWIN_C||sc==SWITCH)?c:(sc==BIAS||sc==LOCAL)?0:1;
    Node s={.rng=UINT64_C(220017)+root},t=s;
    int wrong[ARMS]={0},early[ARMS]={0},probe=0;
    for(int k=0;k<BLOCKS;k++){
        int j=ask(&s);
        if(j!=ask(&t)||j<2||j>15)return 1;
        probe+=!s.rival;
        Bits a=rand64(&r),b=rand64(&r),h=rare(&r,4),d=rare(&r,6);
        if(sc==BIAS||sc==SKEW)b=a^h;
        if(sc==LOCAL)b=~h;
        Bits peer[16]={a,b};
        for(int i=2;i<=15;i++)peer[i]=rand64(&r);
        if(sc<=SWITCH)peer[c]=b^((sc>=STAY&&k>=HALF)?d:0);
        Bits p=sc==BIAS?~(Bits)0:sc==LOCAL?a:~(a^peer[truth]);
        /* independent reward flip probability 7/32 */
        Bits noise=rare(&r,2);
        noise&=~rare(&r,3);
        Bits y=p^noise;
        learn(&s,a,b,y,j,peer[j]);
        for(int i=2;i<16;i++)if(i!=j)peer[i]=~peer[i];
        learn(&t,a,b,y,j,peer[j]);
        if(!same(&s,&t))return 2;
        if(sc==TWIN_B)twins[k]=s;
        if(sc==TWIN_C&&!same(&s,&twins[k]))return 3;
        for(int m=0;m<ARMS;m++){
            int pick=choose(&s,m);
            if(sc<=SWITCH&&k<HALF&&pick)early[m]=1;
            if(k>=HALF){
                int expected=sc<=TWIN_C?0:truth;
                if(pick&&pick!=expected)wrong[m]=1;
                out[m].abstained+=!pick;
            }
        }
    }
    for(int m=0;m<ARMS;m++){
        int x=choose(&s,m);
        Audit *u=out+m;
        u->hit+=x==(sc<=TWIN_C?0:truth);
        u->claim+=!!x;u->wrong+=wrong[m];u->early+=early[m];u->stored+=x==truth&&x!=0;
        u->probe+=probe;u->found+=s.rival==c;
    }
    return 0;
}
int main(void){
    Audit a[SCENES][ARMS]={0};
    Node twins[BLOCKS];
    for(int i=0;i<ROOTS;i++)for(int sc=0;sc<SCENES;sc++){
        int e=test(sc,i,a[sc],twins);
        if(e)return e;
    }
    puts("scene,arm,n,final_expected,final_claim,final_hidden_hit,any_unsupported_late,any_twin_claim_early,abstain_late_pct,challenge_random_requests_mean,challenge_found_C,node_bytes,audit");
    for(int sc=0;sc<SCENES;sc++)for(int m=0;m<ARMS;m++){
        Audit t=a[sc][m];
        printf("%s,%s,%d,%d,%d,%d,%d,%d,%.4f,%.3f,%d,%zu,PASS\n",
           scene[sc],arms[m],ROOTS,t.hit,t.claim,t.stored,t.wrong,t.early,
           100.*t.abstained/(ROOTS*(BLOCKS-HALF)),m==3?(double)t.probe/ROOTS:-1.,
           m==3&&sc<=SWITCH?t.found:-1,sizeof(Node));
    }
    return 0;
}
