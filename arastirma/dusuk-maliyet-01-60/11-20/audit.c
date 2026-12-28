#include "cache.h"
#include <stdio.h>
int main(void){
    unsigned seed=17653,count=0;
    for(int guard=0;guard<2;guard++)for(int trial=0;trial<128;trial++){
        Cache c={0};
        for(int t=0;t<1024;t++){
            if(t%32==0)for(int x=0;x<16;x++)for(int y=0;y<16;y++)for(int z=0;z<8;z++){
                int a=cache_pick(&c,x,y,z&1,(z>>1)&1,z>>2,1);
                int b=act_pick(&c.base,x,y,z&1,(z>>1)&1,z>>2,1);
                if(a!=b)return 2;
                count++;
            }
            seed=seed*1664525u+1013904223u;
            unsigned x=seed>>28;
            int y=trial%3?feature(x,trial%10):1;
            cache_train(&c,x,(seed&1024)?y:((seed&2048)?1:-1),guard);
        }
    }
    printf("matched\n%u\n",count);
}
