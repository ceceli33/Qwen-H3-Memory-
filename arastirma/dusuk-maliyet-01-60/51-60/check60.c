#define main hidden
#include "main60.c"
#undef main
int main(void){
    static Event t[T];unsigned checks=0;
    for(unsigned j=0;j<8;j++)for(int s=0;s<SCENES;s++){
        generate(t,481011+j,s);
        for(int budget=1;budget<=4;budget*=2){
            Route r={0},q={0};unsigned hash=0;
            for(int i=0;i<T;i++){
                Event a=t[i],b=t[i];
                b.target=255;b.future=~b.future;b.pay=0;
                int use[4]={0},use2[4]={0},seen=0,idx=-1,best=-100;
                Address list[4];
                for(int k=0;k<budget;k++){
                    Address h=route(&r,a.cue,BOTH,use,a.rb[k],a.rj[k]);
                    Address u=route(&q,b.cue,BOTH,use2,b.rb[k],b.rj[k]);
                    if(u.b!=h.b||u.j!=h.j||h.j<0||h.b<0||h.j>3||h.b>3)return 2;
                    list[k]=h;int id=4*h.b+h.j;
                    if(seen&(1<<id))return 3;
                    seen|=1<<id;hash=hash*33u+(unsigned)id;
                }
                for(int k=0;k<16;k++)if(!(seen&(1<<k)))b.x[k]=~a.x[k];
                for(int k=0;k<budget;k++){
                    Address h=list[k];int id=4*h.b+h.j;
                    int v=correlation(a.x[id]^a.local^a.y);
                    int w=0;for(int z=0;z<64;z++)w+=(((b.x[id]^b.local^b.y)>>z)&1)?1:-1;
                    if(v!=w)return 4;
                    update(&r,a.cue,BOTH,h,v);update(&q,b.cue,BOTH,h,w);
                    if(v>best){idx=id;best=v;}
                    if(memcmp(&r,&q,sizeof r))return 5;
                    checks++;
                }
                hash=hash*33u+(unsigned)(best<16?0:idx+1);
            }
            if(hash!=run(t,BOTH,budget,s,NULL))return 6;
        }
    }
    printf("checks,route_bytes,owner_bytes,broker_bytes\n%u,%zu,%zu,%zu\n",checks,sizeof(Route),sizeof(Table),sizeof(Table));
}
