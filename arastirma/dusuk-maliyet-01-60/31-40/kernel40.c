#include "weave.h"
#include "patch40.h"
#include "compare40.h"
#include "gate.h"
#include "fastclock.h"
#include "adapt.h"
int choose_wire(const Weave *s,BWord x,BWord z,int tie,int ex,int draw){return b_pick(&s->base.s,x,z,tie,ex,draw);}
void learn_wire(Weave *s,BWord x,int y){weave_train(s,x,y);}
void repair(Check40 *s,BWord x,int y){compare_train(s,x,y);}
void adjust(ABase *s,ASpeed *h,ALevel *l,int x,int y){a_update(s,h,l,8,18,x,y);}
void quick_online(Gate *g,unsigned x,int y){fc_online(g,x,y);}
