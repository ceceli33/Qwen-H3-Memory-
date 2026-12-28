#include "local.h"
Action request(const Agent *s,const U e[4],const unsigned rand[4]){return ask(s,e,rand,LOCAL);}
Match predict(const U e[4],const U old[2],int n){return match(e,old,n);}
void feedback(Agent *s,Action a,Match b,const int gain[2],const B hints[2]){learn(s,a,b,gain,hints,LOCAL);}
#include "trace.h"
Query infer(const Trace *s,const U e[4],const unsigned rand[4]){return request70(s,e,rand,TRACE);}
void train(Trace *s,const Query *q,const int gain[2],const B hints[2]){reinforce70(s,q,gain,hints);}
