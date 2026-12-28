#include "engine.h"
Bits predict100(const Packet *p,B sign){return neuron(p,sign);}
void trigger100(Net *v,const Links *l,B source){notify(v,l,source);}
int update100(Net *v,const Links *l,const Packet *x,B d,Bits y){
    return repair(v,l,x,d,y,READY,(Count*)0);
}
