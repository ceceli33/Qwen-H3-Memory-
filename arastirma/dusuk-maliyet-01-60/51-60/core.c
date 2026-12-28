#include "route.h"
Address ask(const Route *r,int c,int *used,unsigned x,unsigned y){return route(r,c,BOTH,used,x,y);}
void credit(Route *r,int c,Address a,Word local,Word remote,Word result){
    update(r,c,BOTH,a,correlation(local^remote^result));
}
