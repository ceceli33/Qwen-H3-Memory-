/* Linkable, freestanding entry points. Caller supplies storage and observations. */
#include "edge.h"
#include "scale.h"
#define clip tri_clip
#include "tri.h"
#undef clip
void edge_step(Model *m,int a,unsigned x,int y){train(m,a,x,y);}
int edge_score(const Model *m,int a,unsigned x){return predict(m,a,x);}
int column_step(const sc_sign *v,unsigned n,unsigned t,sc_sign *out,sc_work *buf){return sc_packed(v,n,t,out,buf);}
int three_step(Tri *m,const Episode *e,int local){return tri_update(m,e,local);}
int three_score(const Tri *m,U8 x){return tri_read(m,x);}
#include "fuse.h"
void stream_input(unsigned *words,const fsign *row,unsigned n){fpacked_row(words,row,n);}
winner stream_finish(const unsigned *words,unsigned n){return fpacked_end(words,n);}
