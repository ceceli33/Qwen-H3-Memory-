#define main hidden
#include "study.c"
#undef main
static int twins(const Frame *a,const Frame *b){
    return !memcmp(a->x,b->x,sizeof a->x)&&!memcmp(a->y,b->y,sizeof a->y);
}
int main(void){
    static World w,n,f;
    int twins_count=0,contacts=0,steps=0;
    for(unsigned j=0;j<24;j++){
        make(&w,7044011+j,REPEAT);make(&n,7044011+j,NOISE);make(&f,7044011+j,FLASH);
        for(int t=0;t<T;t++){
            Round *r=w.step+t,*x=n.step+t,*y=f.step+t;
            if(!twins(&r->past,&x->past)||!twins(&r->next,&x->next)||
               !twins(&r->past,&y->past)||!twins(&r->next,&y->next)||
               memcmp(r->past.remote,y->past.remote,sizeof r->past.remote))return 1;
            twins_count++;
        }
        for(int m=LOCAL;m<=TRACEALL;m++){
            Trace tr={0};Agent a;begin(&a,w.ring[1],w.ring[15]);tr.book=a.book;
            unsigned h=0;
            for(int t=0;t<T;t++){
                Round r=w.step[t];U e[4],nxt[4],pol[4];int base=256;
                r.want=0;r.valid=0;r.here[0]=r.here[1]=99;
                for(int k=0;k<4;k++){
                    U v=r.past.x[k]^r.past.y[k];int errors=0;
                    for(int z=0;z<64;z++)errors+=(v>>z)&1;
                    pol[k]=0ull-(errors>32);e[k]=v^pol[k];
                }
                Query q={0};Action d;
                if(m>=TRACE){q=request70(&tr,e,r.rnd,m);d=q.a;}
                else d=ask(&a,e,r.rnd,m);
                Book *b=m>=TRACE?&tr.book:&a.book;
                if(d.n&&d.peer[0]==d.peer[1])return 2;
                for(int l=1;l<=15;l++){
                    int ok=0;for(int v=0;v<d.n;v++)ok|=d.peer[v]==l;
                    if(!ok){r.past.remote[l]=~r.past.remote[l];r.next.remote[l]=~r.next.remote[l];r.hint[l]=0;}
                }
                U history[2]={0};B hint[2]={0};int gain[2]={0};
                for(int v=0;v<d.n;v++){
                    int l=d.peer[v],known=0;
                    for(int z=0;z<b->count;z++)known|=b->addr[z]==l;
                    if(!known||!l||l>15)return 3;
                    contacts++;history[v]=r.past.remote[l];hint[v]=r.hint[l];
                }
                Match mask=match(e,history,d.n);
                for(int k=0;k<4;k++){
                    nxt[k]=r.next.x[k]^pol[k]^r.next.y[k];
                    base-=bits(nxt[k]);
                    for(int v=0;v<d.n;v++)if(mask.mask[v]&(1<<k)){
                        U alt=nxt[k]^r.next.remote[d.peer[v]];
                        for(int z=0;z<64;z++)gain[v]+=(int)((nxt[k]>>z)&1)-(int)((alt>>z)&1);
                    }
                }
                h=33*h+(unsigned)(base+(mask.choice<0?0:gain[mask.choice]))+257u*d.peer[0]+65537u*d.peer[1];
                if(m>=TRACE)reinforce70(&tr,&q,gain,hint);else learn(&a,d,mask,gain,hint,m);
                steps++;
            }
            if(h!=run(&w,m,NULL))return 4;
        }
    }
    printf("twin_rounds,steps,requests,trace_bytes,local_bytes\n%d,%d,%d,%zu,%zu\n",twins_count,steps,contacts,sizeof(Trace),sizeof(Agent));
    return 0;
}
