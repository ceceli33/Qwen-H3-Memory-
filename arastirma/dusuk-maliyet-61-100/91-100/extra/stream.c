#define main experiment_main
#include "../study.c"
#undef main
#include "stream100.h"
static void setup(Qhm100 *q,int m){
    B order[MAX];order[0]=0;
    for(int i=1;i<w.n;i++)order[i]=w.l[order[i-1]].near[0];
    int ok=qhm_open(q,w.n,m,order);assert(ok);
    assert(!memcmp(q->link,w.l,w.n*sizeof(Links)));
}
static unsigned live(int m){
    Qhm100 q;setup(&q,m);unsigned h[4]={0};
    for(int t=0;t<FRAMES;t++){
        const Bits *b=qhm_predict(&q,w.f[t].x);
        for(int i=0;i<w.n;i+=4)for(int j=0;j<4;j++)h[j]=33u*h[j]+b[i+j];
        int ok=qhm_feedback(&q,w.f[t].y);assert(ok);
    }
    return h[0]+3*h[1]+5*h[2]+7*h[3];
}
static void compare(void){
    Qhm100 q[3];Net oracle;init(&oracle);
    for(int m=0;m<3;m++){
        setup(q+m,m);
        assert(!qhm_feedback(q+m,w.f[0].y));
    }
    for(int t=0;t<FRAMES;t++){
        inputs(&oracle,&w,t,FULL,NULL);
        for(int m=0;m<3;m++){
            const Bits *b=qhm_predict(q+m,w.f[t].x);
            assert(b&&!memcmp(oracle.out,b,w.n*sizeof(Bits)));
            assert(!qhm_predict(q+m,w.f[t].x));
        }
        observe(&oracle,&w,t,FULL,NULL);
        for(int m=0;m<3;m++){
            int ok=qhm_feedback(q+m,w.f[t].y);assert(ok);
            assert(!memcmp(q[m].net.c,oracle.c,w.n*sizeof(Cell)));
        }
    }
}
int main(void){
    puts("seed,n,rate256,rep,arm,checksum,bytes,ns_group");
    for(int i=0;i<6;i++)for(int k=0;k<3;k++){
        int rate=(int[]){16,64,256}[k];unsigned seed=93100001+i;
        make(&w,seed,256,CYCLE,rate);compare();
        unsigned ref=0;
        for(int r=-1;r<7;r++)for(int l=0;l<3;l++){
            int m=(l+r+i+3)%3;clock_t t=clock();unsigned h=live(m);
            double ns=1e9*(clock()-t)/CLOCKS_PER_SEC/(FRAMES*256.);
            if(r==-1&&l==0)ref=h;
            assert(h==ref);sink=h;
            if(r>=0)printf("%u,256,%d,%d,%s,%u,%zu,%.6f\n",seed,rate,r,((const char*[]){"full","poll","event"})[m],h,sizeof(Qhm100),ns);
        }
    }
    return 0;
}
