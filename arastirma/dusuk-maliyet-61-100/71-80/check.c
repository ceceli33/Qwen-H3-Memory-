#define main study_main
#include "study.c"
#undef main
#include <assert.h>
int main(void){
    static World w;
    puts("scene,arm,frozen_steps");
    for(int sc=0;sc<SCENES;sc++){
        make(&w,80771,sc);
        for(int m=0;m<ARMS;m++){
            Unit a[2],b[2];
            memset(a,0,sizeof a);memset(b,0,sizeof b);
            for(int i=0;i<T;i++){
                Step *t=w.t+i,u=*t;
                Trade p[2],q[2];
                for(int d=0;d<2;d++){
                    u.in[d].y^=15;u.in[d].need^=15;u.in[d].sham^=3;
                    for(int j=0;j<4;j++)u.in[d].port[j]^=3;
                }
                exchange(a,t,m,p,0,i);exchange(b,&u,m,q,1,i);
                assert(!memcmp(p,q,sizeof p));
                for(int d=0;d<2;d++){
                    Trade k=p[d];int c=k.ask;
                    assert(c>=-1&&c<4);
                    if(c>=0)assert(k.port>=0&&k.port<4);
                    int diff=(t->in[d].y^t->in[d].base);
                    assert(pop(diff)-pop(diff^(k.bit?(1<<c):0))==benefit(diff,k));
                }
                finish(a,t,m,p,0,i);finish(b,t,m,q,1,i);
                assert(!memcmp(a,b,sizeof a));
            }
            printf("%s,%s,%d\n",env[sc],policy[m],T);
        }
    }
    return 0;
}
