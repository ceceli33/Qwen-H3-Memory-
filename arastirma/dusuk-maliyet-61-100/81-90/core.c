#include "local.h"
int wants(const Node *n){return alarm(n,ARCHIVE);}
Query emit(const Node *n){return ask(n);}
int respond(const Ports *s,Query q,unsigned turn){return send_port(s,q,turn);}
void adjust(Node *n,Ports *s,int port,int win){
    int last=n->mode==SEARCH&&n->pos==255;
    feedback(n,s,port,win,ARCHIVE);
    if(last){int e=best(n->score);commit(n,e,n->token[e],ARCHIVE);}
}
