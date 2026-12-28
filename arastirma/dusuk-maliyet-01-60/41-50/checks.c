#define main hidden_main
#include "study.c"
#undef main
static U rename50(U x){
    U y=0;
    for(int i=0;i<G;i++)y|=(U)port(x,i)<<(4*(i^11));
    return y;
}
static void mirror(Net *q,const Net *p){
    *q=*p;q->active=0;
    for(int j=0;j<G;j++){
        Node n=p->nodes[j];
        n.self^=11;n.peer^=11;
        for(int k=0;k<6;k++)n.book[k]^=11;
        q->nodes[j^11]=n;
        if(n.stage==2)q->active|=1u<<(j^11);
    }
}
static int compare(const Net *q,const Net *p){
    if(q->tick!=p->tick||q->active!=p->active||q->reward!=p->reward)return 0;
    for(int j=0;j<G;j++){
        const Node *a=q->nodes+j,*b=p->nodes+j;
        if(memcmp(a->x,b->x,sizeof a->x)||a->rng!=b->rng||a->sum!=b->sum||a->first!=b->first||
           a->self!=b->self||memcmp(a->book,b->book,6)||a->peer!=b->peer||a->a!=b->a||
           a->b!=b->b||a->flip!=b->flip||a->stage!=b->stage||a->age!=b->age)return 0;
    }
    return 1;
}
int main(void){
    static World w;unsigned actions=0,blocks=0;
    for(unsigned j=0;j<8;j++)for(int scene=0;scene<SCENES;scene++){
        make(&w,35000011+j,scene);
        Net p,q,z,c;
        boot(&p,w.ring,w.init);q=p;mirror(&z,&p);c=p;
        for(int i=0;i<G;i++){
            int v=w.ring[i];
            start(&c.nodes[v],v,w.ring[(i&8)|((i+7)&7)],w.ring[(i&8)|((i+1)&7)],v+123);
        }
        for(int i=0;i<N;i++){
            Row r=w.row[i];
            int a=cast50(&p,r.x[0],r.x[1],r.tie,r.ex,r.coin,LOCAL,NULL);
            if(a!=cast50(&q,r.x[0],r.x[1],r.tie,r.ex,r.coin,EVENT,NULL))return 2;
            if(a!=cast50(&z,rename50(r.x[0]),rename50(r.x[1]),r.tie,r.ex,r.coin,LOCAL,NULL))return 3;
            actions++;
            int y=r.y[a];U x=r.x[a];
            step50(&p,x,y,LOCAL,NULL);
            ordered(&q,x,y,EVENT,NULL,1);
            step50(&z,rename50(x),y,LOCAL,NULL);
            step50(&c,x,y,LOCAL,NULL);
            if((i+1)%64==0){
                Net m;mirror(&m,&p);
                if(!compare(&q,&p)||!compare(&z,&m))return 4;
                for(int t=0;t<G;t++){
                    Node *n=c.nodes+w.ring[t];
                    for(int k=0;k<7;k++){
                        if(k==6&&!n->stage)continue;
                        int id=k==6?n->peer:n->book[k],ok=0;
                        for(int a=t&8;a<(t&8)+8;a++)ok|=w.ring[a]==id;
                        if(!ok||id==n->self)return 5;
                    }
                }
                blocks++;
            }
        }
    }
    printf("actions,blocks,bytes_node,bytes_net,bytes_legacy\n%u,%u,%zu,%zu,%zu\n",actions,blocks,sizeof(Node),sizeof(Net),sizeof(Weave));
}
