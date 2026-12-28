/* Passive contact audit. The simulator still receives exactly the same mail. */
#include "../node.h"
static unsigned seen[16][16],unique_now,ever_count,ask,peak,epoch;
static Mail watch(const Node *other,const Byte *book,unsigned ticket,int me){
    int dst=other->self;
    int a=me<dst?me:dst,b=me<dst?dst:me;
    if(!seen[a][b])ever_count++;
    if(seen[a][b]!=epoch)unique_now++;
    seen[a][b]=epoch;
    ask++;
    return reply(other,book,ticket);
}
#define reply(w,b,t) watch(w,b,t,n->self)
#define main hidden50
#include "../study.c"
#undef main
#undef reply
int main(void){
    static World w;
    puts("seed,mode,blocks,requests,unique_per_block,peak,ever_pairs,target_met,first_contact,candidates_at_first,found,first_live,final");
    for(unsigned j=0;j<192;j++){
        unsigned seed=43500101+j;
        make(&w,seed,STRONG);
        for(int g=0;g<4;g++){
            int m=(int[]){LOCAL,FIXED,DIRECT,DENSE}[g];
            State s={0};boot(&s.p,w.ring,w.init);
            int goal=w.id[0][0],a=(abs(goal)-1)/256,b=((abs(goal)-1)%64)/4;
            int horizon=(w.cut[1]/64)*64,first=horizon,met=0,ready=0,live=horizon,at=0;
            int out[G],n=0;
            unsigned total=0;Fees fees={0};
            memset(seen,0,sizeof seen);ask=peak=ever_count=0;
            for(int i=0;i<horizon;i++){
                epoch=1+i/64;unique_now=0;
                const Row *r=w.row+i;
                int choice=action(&s,r,m,&fees);update(&s,r,choice,m,&fees);
                if((i+1)%64)continue;
                if(unique_now>peak)peak=unique_now;
                total+=unique_now;
                if(!met&&seen[a][b]){met=1;first=i+1;at=ever_count;}
                n=links(&s,m,out);
                if(!ready&&has(out,n,goal)){ready=1;live=i+1;}
                if((ready&&!met)||ask!=fees.probes||ever_count>120||
                   (m==LOCAL&&unique_now>32))return 1;
            }
            printf("%u,%s,%u,%u,%.5f,%u,%u,%d,%d,%d,%d,%d,%d\n",seed,names[m],epoch,ask,(double)total/epoch,peak,ever_count,met,first,at,ready,live,has(out,n,goal));
        }
    }
}
