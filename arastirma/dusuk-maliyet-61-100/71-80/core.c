#include "learn.h"
int ask80(const Unit *s,unsigned r){return request(s,r,JOINT,0);}
int send80(const Unit *s,int c,unsigned r){return channel(s,c,r,JOINT,0);}
void learn80(Unit *s,int c,int gain){add(&s->learner,s->history[c],gain,JOINT);}
void teach80(Unit *s,int c,int p,int gain){reward(&s->sender,c,p,gain);}
