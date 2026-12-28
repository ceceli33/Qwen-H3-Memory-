#include "center.h"
#include "evidence.h"
int pick30(const Gate *g,unsigned x0,unsigned x1,int tie,int ex,int draw){
    return g_pick(g,x0,x1,tie,ex,draw);
}
void train30(Gate *g,unsigned chosen,int y,int correction){
    if(correction==3){evidence_step(g,chosen,y);return;}
    if(correction==1||correction==2)corrected(g,chosen,y,correction);
    else g_train(g,chosen,y);
}
