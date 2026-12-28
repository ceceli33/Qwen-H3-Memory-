/* Four-cell contrast, applied uniformly to every pair. The learner uses
   edge.h plus integer operations only. No access to scenario, target or seed. */
#include "edge.h"
enum {PLAIN, SUPPORT, RESIDUAL};
static int increment(unsigned a,unsigned b,unsigned y,int arm){
    int raw=2*(int)pop(a^b^y)-32;
    if(arm==PLAIN)return raw;
    unsigned cells[4]={~a&~b,~a&b,a&~b,a&b};
    int n[4];
    for(int k=0;k<4;k++){
        n[k]=(int)pop(cells[k]);
        if(!n[k])return 0;
    }
    if(arm==SUPPORT)return raw;
    /* beta=(m00-m01-m10+m11)/4, neff=16/sum(1/nk).
       Round their product symmetrically. 32-bit intermediates suffice. */
    int num=0,den=0;
    for(int k=0;k<4;k++){
        int prod=n[k^1]*n[k^2]*n[k^3];
        int sum=2*(int)pop(cells[k]&y)-n[k];
        den+=prod;
        num+=(k==0||k==3?4:-4)*prod*sum;
    }
    int r=(absq(num)+den/2)/den;
    return num<0?-r:r;
}
static void observe(Packed *p,unsigned x,int y,int arm){
    if(arm==PLAIN){packed_update(p,x,y,0);return;}
    for(int k=0;k<4;k++)p->plane[k]=(p->plane[k]<<1)|((x>>k)&1u);
    unsigned Y=p->plane[4]=(p->plane[4]<<1)|(unsigned)(y>0);
    Core *s=&p->c;
    if(++s->n<32)return;
    s->n=s->count=0;
    for(int k=0;k<4;k++)fold(s,k,32-2*(int)pop(Y^p->plane[k]),0);
    int j=4;
    for(int k=0;k<3;k++)for(int l=k+1;l<4;l++)
        fold(s,j++,increment(p->plane[k],p->plane[l],Y,arm),0);
}

/* Evaluator only. Exposure is imposed to isolate the selection effect. */
#include <stdio.h>
enum {N=1024,ROOTS=96};
static unsigned random_word(unsigned *s){
    unsigned x=*s;
    x^=x<<13;x^=x>>17;x^=x<<5;return *s=x;
}
static int signbit4(unsigned x,int bit){return (x>>bit)&1u?1:-1;}
static int live(const Core *p,int j){return p->link[j]&&!(p->asleep&(1u<<j))?p->link[j]:0;}
static int check(void){
    unsigned a=0xccccccccu,b=0xaaaaaaaau;
    if(increment(a,b,~(a^b),RESIDUAL)!=32||increment(a,b,a^b,RESIDUAL)!=-32)return 1;
    if(increment(a,b,a,RESIDUAL)!=0||increment(a,~0u,a,RESIDUAL)!=0)return 2;
    unsigned s=175532u;
    for(int t=0;t<10000;t++){
        a=random_word(&s);b=random_word(&s);unsigned y=random_word(&s);
        int v=increment(a,b,y,RESIDUAL);
        if(absq(v)>32||v!=increment(b,a,y,RESIDUAL)||v!=-increment(a,b,~y,RESIDUAL))return 3;
    }
    return 0;
}
int main(void){
    int error=check();if(error)return error;
    const char *arms[]={"PACK","SUPPORT","RESIDUAL"};
    const char *scenes[]={"hidden_single","hidden_pair","biased_single","biased_pair","balanced_pair","weak_pair","noise"};
    const int pairs[6][2]={{0,1},{0,2},{0,3},{1,2},{1,3},{2,3}};
    puts("set,scene,arm,roots,focus_ever,focus_final,correct_ever,correct_final,other_pair_ever,first_if_correct,balanced_score_pct,model_bytes");
    for(int set=0;set<2;set++)for(int m=0;m<7;m++)for(int arm=0;arm<3;arm++){
        int ever=0,final=0,learn=0,end=0,other=0,wait=0,points=0;
        int real=(m==1||m==3||m==4||m==5);
        for(int i=0;i<ROOTS;i++){
            unsigned s=(set?719603u:319411u)+(unsigned)i;
            s*=2654435761u;
            int k=i%6,j=4+k,a=pairs[k][0],b=pairs[k][1];
            int sign=(i/6)%2?1:-1;
            int seen=0,correct=0,wrong=0;
            Packed agent={0};
            for(int t=0;t<N;t++){
                unsigned x=random_word(&s)>>28;
                unsigned z=random_word(&s)&7u;
                if(m<4){
                    x&=~(1u<<b);
                    if(m<2||z)x|=1u<<b;
                }
                int target=sign*signbit4(x,a)*(real?signbit4(x,b):1);
                int reliability=m==6?50:m==5?60:72;
                int y=(int)(random_word(&s)%100)<reliability?target:-target;
                observe(&agent,x,y,arm);
                if(t%32!=31)continue;
                int w=live(&agent.c,j);
                seen|=w!=0;
                if(real&&w==sign&&!correct){correct=1;wait+=t+1;}
                for(int u=4;u<10;u++)if(u!=j&&live(&agent.c,u))wrong=1;
            }
            ever+=seen;final+=live(&agent.c,j)!=0;
            learn+=correct;end+=real&&live(&agent.c,j)==sign;other+=wrong;
            for(unsigned x=0;x<16;x++){
                int y=sign*signbit4(x,a)*(real?signbit4(x,b):1);
                int q=y*score(&agent.c,x);
                points+=q>0?2:q==0?1:0;
            }
        }
        printf("%d,%s,%s,%d,%d,%d,%d,%d,%d,%.2f,%.3f,%zu\n",
          set+1,scenes[m],arms[arm],ROOTS,ever,final,real?learn:-1,real?end:-1,other,
          learn?(double)wait/learn:-1.,m==6?-1.:100.*points/(ROOTS*16*2),sizeof(Packed));
    }
    return 0;
}
