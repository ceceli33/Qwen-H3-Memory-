/* QHM independent CPU audit. stdio is only for the CSV sink. */
#include <stdio.h>
#include "edge.h"
#define REQUIRE(q) do{ if(!(q)){printf("failed_line_%d,FAIL,1\n",__LINE__);return 1;} }while(0)
static unsigned state=174031u;
static unsigned draw(void){
    state^=state<<13; state^=state>>17; state^=state<<5;
    return state;
}
/* Deliberately avoid using feature(), fold() and pop() in the reference. */
static int oracle(unsigned x,int id){
    int v[4];
    for(int i=0;i<4;i++)v[i]=(x&(1u<<i))?1:-1;
    if(id<4)return v[id];
    int q=4;
    for(int i=0;i<3;i++)for(int j=i+1;j<4;j++)if(id==q++)return v[i]*v[j];
    return 0;
}
static int good(const Core *s){
    if(s->count>10||s->n>=32||(s->asleep>>10))return 0;
    unsigned k=0;
    for(int j=0;j<10;j++){
        int w=s->link[j],g=s->trace[j];
        if(w< -1||w>1||g< -124||g>124)return 0;
        if(s->asleep&(1u<<j)){if(!w)return 0;continue;}
        if(w&&(k==s->count||s->index[k++]!=j))return 0;
    }
    return k==s->count;
}
static int equal(const Core *a,const Core *b){
    if(a->n!=b->n||a->count!=b->count||a->asleep!=b->asleep)return 0;
    for(int j=0;j<10;j++)
        if(a->trace[j]!=b->trace[j]||a->link[j]!=b->link[j]||a->index[j]!=b->index[j])return 0;
    return 1;
}
static int same(const Model *a,const Model *b,int mode){
    if(mode==DENSE||mode==TINY){
        for(int j=0;j<10;j++)if(a->d.w[j]!=b->d.w[j])return 0;
        return 1;
    }
    if(mode==SCALAR){
        for(int j=0;j<10;j++)if(a->s.sum[j]!=b->s.sum[j])return 0;
        return equal(&a->s.c,&b->s.c);
    }
    for(int j=0;j<5;j++)if(a->p.plane[j]!=b->p.plane[j])return 0;
    return equal(&a->p.c,&b->p.c);
}
static int pick(const Model *m,int arm,unsigned left,unsigned right,int coin){
    int a=predict(m,arm,left),b=predict(m,arm,right);
    return (a==b)?coin:(a<b);
}
int main(void){
    puts("test,status,count");
    for(unsigned x=0;x<16;x++)for(int j=0;j<10;j++)REQUIRE(feature(x,j)==oracle(x,j));
    puts("feature_truth_table,PASS,160");
    for(unsigned i=0;i<65536;i++){
        unsigned x=i==0?0u:(i==1?~0u:(i==2?(1u<<31):draw()));
        unsigned count=0;
        for(unsigned z=x;z;z&=z-1)count++;
        REQUIRE(pop(x)==count);
    }
    puts("popcount,PASS,65536");
    for(int arm=DENSE;arm<=TINY;arm++){
        Model a={0},b={0},mirror={0},restored={0};
        for(unsigned i=0;i<8192;i++){
            unsigned x[2]={draw()%16,draw()%16};
            int y[2]={draw()&1?1:-1,draw()&1?1:-1};
            int coin=(int)(draw()%2);
            if(i%13==0)x[1]=x[0];
            int k=pick(&a,arm,x[0],x[1],coin);
            int l=pick(&b,arm,x[0],x[1],coin);
            int r=pick(&mirror,arm,x[1],x[0],1-coin);
            REQUIRE(k==l&&k==1-r);
            /* Independent continuation across cuts, including unflushed blocks. */
            if(i==0||i==31||i==32||i==117||i==611||i==3215||i==6785)restored=a;
            int t=pick(&restored,arm,x[0],x[1],coin);
            REQUIRE(t==k);
            train(&a,arm,x[k],y[k]);
            int altered[2]={y[0],y[1]};
            altered[1-k]=-altered[1-k];
            train(&b,arm,x[l],altered[l]);
            train(&mirror,arm,x[1-r],y[1-r]);
            train(&restored,arm,x[t],y[t]);
            REQUIRE(same(&a,&b,arm)&&same(&a,&mirror,arm)&&same(&a,&restored,arm));
        }
    }
    puts("unseen_outcome_flip,PASS,40960");
    puts("mirror_and_tie_coin,PASS,40960");
    puts("in_memory_continuation,PASS,40960");
    Model p={0},s={0};
    int sum[10]={0},ref[10]={0};
    for(unsigned i=0;i<131072;i++){
        unsigned x=draw()%16;
        int y=(i%1024<512)?oracle(x,(int)((i/1024)%10)):(draw()&1?1:-1);
        train(&p,PACK,x,y);train(&s,SCALAR,x,y);
        REQUIRE(equal(&p.p.c,&s.s.c)&&good(&p.p.c));
        for(int j=0;j<10;j++){
            sum[j]+=oracle(x,j)*y;
            if(i%32==31){
                int a=ref[j]*7/8+sum[j];
                ref[j]=a>124?124:(a< -124?-124:a);sum[j]=0;
            }
            REQUIRE(ref[j]==p.p.c.trace[j]&&sum[j]==s.s.sum[j]);
        }
        if(i%32==31)for(unsigned z=0;z<16;z++){
            int pred=0;
            for(int j=0;j<10;j++)if(!(p.p.c.asleep&(1u<<j))){
                int a=ref[j];
                pred+=p.p.c.link[j]*((a<0?-a:a)+24)*oracle(z,j);
            }
            REQUIRE(pred==predict(&p,PACK,z)&&pred==predict(&s,SCALAR,z));
        }
    }
    puts("packed_scalar_reference,PASS,131072");
    puts("all_input_scores,PASS,65536");
    unsigned corrupt=0,blocked=0;
    for(int j=0;j<10;j++)for(int d=-1;d<=1;d+=2){
        Packed a={0};
        for(int i=0;i<128;i++)packed_update(&a,i%16,d*oracle(i%16,j),0);
        REQUIRE(good(&a.c)&&a.c.count==1&&a.c.link[j]==d&&a.c.index[0]==j);
        for(int i=0;i<640;i++)packed_update(&a,i%16,(i/16)%2?1:-1,0);
        REQUIRE(good(&a.c)&&a.c.count==0&&a.c.asleep==(1u<<j));
        Core copy=a.c;
        copy.link[j]=(I)-d;copy.trace[j]=124;
        for(int i=0;i<16;i++){REQUIRE(score(&copy,i)==0&&score(&a.c,i)==0);blocked++;}
        Core invalid=a.c;
        invalid.count=1;invalid.index[0]=(U)j;REQUIRE(!good(&invalid));corrupt++;
        invalid=a.c;invalid.link[j]=0;REQUIRE(!good(&invalid));corrupt++;
        invalid=a.c;invalid.n=32;REQUIRE(!good(&invalid));corrupt++;
        invalid=a.c;invalid.count=11;REQUIRE(!good(&invalid));corrupt++;
        invalid=a.c;invalid.asleep|=1u<<10;REQUIRE(!good(&invalid));corrupt++;
        for(int i=0;i<128;i++)packed_update(&a,i%16,d*oracle(i%16,j),0);
        REQUIRE(good(&a.c)&&a.c.count==1&&a.c.link[j]==d&&a.c.index[0]==j);
        for(int i=0;i<384;i++)packed_update(&a,i%16,-d*oracle(i%16,j),0);
        REQUIRE(good(&a.c)&&a.c.count==1&&a.c.link[j]==-d&&a.c.index[0]==j);
    }
    printf("sleep_exclusion,PASS,%u\n",blocked);
    printf("external_structural_guard,PASS,%u\n",corrupt);
    puts("identity_reentry_and_flip,PASS,20");
    /* Controlled exposure. y depends only on x0; selecting x1=+1 aliases x0*x1. */
    Packed chosen={0},balanced={0};
    for(unsigned i=0;i<512;i++){
        unsigned x=i%16;
        packed_update(&chosen,x|2u,oracle(x,0),0);
        packed_update(&balanced,x,oracle(x,0),0);
    }
    REQUIRE(chosen.c.link[0]==1&&chosen.c.link[4]==1&&balanced.c.link[0]==1&&!balanced.c.link[4]);
    unsigned tie=0;
    for(unsigned x=0;x<16;x++)if(!(x&2u)&&score(&chosen.c,x)==0)tie++;
    REQUIRE(tie==8);
    printf("selection_alias_detected,COUNTEREXAMPLE,%u\n",tie);
    return 0;
}
