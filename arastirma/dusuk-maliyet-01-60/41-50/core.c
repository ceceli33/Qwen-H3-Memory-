#include "net.h"
void learn50(Net *p,U x,int y){step50(p,x,y,LOCAL,(Fees*)0);}
int choose50(const Net *p,U x,U y,int tie,int ex,int coin){return cast50(p,x,y,tie,ex,coin,EVENT,(Fees*)0);}
