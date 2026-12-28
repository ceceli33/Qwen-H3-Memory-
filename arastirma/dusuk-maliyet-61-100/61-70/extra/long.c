/* Exploratory paired duration intervention. No changes to the sealed study. */
#define main hidden_main
#include "../study.c"
#undef main
enum {W=16};
typedef struct {Frame past[W],future;B id;B hints[16];unsigned rnd[4];} Trial;
static void stream(Trial *out, B ring[16],unsigned seed,int decoy){
    U s=seed*2862933555777941757ull+3037000493ull;
    for(int i=0;i<16;i++)ring[i]=i;
    shuffle(ring+1,15,&s);
    B perm[]={0,1,2,3,4,5},left[]={0,0,0,1,1,2},right[]={1,2,3,2,3,3};
    shuffle(perm,6,&s);int pol=draw(&s)&15;
    for(int t=0;t<T;t++){
        Trial *r=out+t;int raw=draw(&s)%8,k=perm[raw%6];
        int id=raw<4?ring[3+raw]:0;r->id=decoy?0:id;
        for(int j=0;j<16;j++)r->hints[ring[j]]=ring[(j+((draw(&s)&1)?1:15))%16];
        for(int j=0;j<4;j++)r->rnd[j]=(unsigned)draw(&s);
        for(int i=0;i<=W;i++){
            Frame *f=i==W?&r->future:r->past+i;
            for(int j=0;j<16;j++)f->remote[j]=pair(&s);
            for(int j=0;j<4;j++){
                U v=pair(&s);if(raw<6&&(left[k]==j||right[k]==j))v=f->remote[id];
                f->x[j]=draw(&s);f->y[j]=f->x[j]^(0ull-((pol>>j)&1))^v^pair(&s);
            }
            if(decoy&&id)f->remote[id]=f->remote[0];
        }
    }
}
static Query choose_window(const Trace *s,const U *e,int n,const unsigned *rnd,int centre,int mode){
    Query q={0};int d[6]={0},total=0,z=0;
    for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
        for(int k=0;k<n;k++)d[z]+=bits(e[4*k+i]^e[4*k+j]);
        total+=d[z++];
    }
    for(int i=0;i<6;i++){
        int v=centre?(total-6*d[i])/(3*n):27-(d[i]+n/2)/n;
        q.x[i]=cap(v,-8,16);
    }
    int best=0,idx=0;
    for(int j=0;j<s->book.count;j++){
        int peer=s->book.addr[j]-1;
        if(!s->confidence[peer])continue;
        int v=0;for(int k=0;k<6;k++)v+=s->w[peer][k]*q.x[k];
        v=v*cap(s->confidence[peer],0,4)/4;
        if(v>best){best=v;idx=j;}
    }
    if(mode!=TRACEALL && s->warm>=192 && best<75 && (rnd[0]&7))return q;
    if(best<35||(rnd[3]&31)==0)idx=rnd[1]%s->book.count;
    int other=(idx+1+rnd[2]%(s->book.count-1))%s->book.count;
    q.a.n=2;q.a.peer[0]=s->book.addr[idx];q.a.peer[1]=s->book.addr[other];
    return q;
}
static void test(const Trial *t,const B *ring,int n,int centre,int mode,int seed,int decoy,int limit){
    Trace s={0};s.book=(Book){{ring[1],ring[15]},2};
    int need=0,calls=0,waste=0,hit=0,saved=0,base=0;
    for(int i=0;i<T;i++){
        const Trial *r=t+i;U e[4*W],p[4],next[4];
        for(int j=0;j<4;j++){
            int errors=0;
            for(int k=0;k<n;k++){const Frame *f=r->past+k;
                e[4*k+j]=f->x[j]^f->y[j];errors+=bits(e[4*k+j]);}
            p[j]=0ull-(errors>32*n);
            for(int k=0;k<n;k++)e[4*k+j]^=p[j];
        }
        Query q=choose_window(&s,e,n,r->rnd,centre,mode);
        if(!centre&&n==1){
            Query a=request70(&s,e,r->rnd,mode);
            if(q.a.n!=a.a.n||q.a.peer[0]!=a.a.peer[0]||q.a.peer[1]!=a.a.peer[1])abort();
        }
        int best=0,win=-1,mask[2]={0};B hints[2]={0};
        for(int h=0;h<q.a.n;h++){
            int a=q.a.peer[h],total=0;hints[h]=r->hints[a];
            for(int j=0;j<4;j++){
                int v=0;
                for(int k=0;k<limit;k++)v+=bits(e[4*k+j])-bits(e[4*k+j]^r->past[k].remote[a]);
                if(v>=5*limit){mask[h]|=1<<j;total+=v;}
            }
            if(total>best){best=total;win=h;}
        }
        for(int j=0;j<4;j++)next[j]=r->future.x[j]^r->future.y[j]^p[j];
        int gain[2]={0};
        for(int h=0;h<q.a.n;h++)gain[h]=benefit(next,mask[h],r->future.remote[q.a.peer[h]]);
        if(i>=TRAIN){
            need+=!!r->id;hit+=r->id&&q.a.n&&r->id==q.a.peer[0];waste+=!r->id&&q.a.n;
            calls+=q.a.n;if(win>=0)saved+=gain[win];
            for(int j=0;j<4;j++)base+=64-bits(next[j]);
        }
        reinforce70(&s,&q,gain,hints);
    }
    printf("%d,%s,%d,%s,%s,%d,%d,%d,%d,%d,%d,%d\n",seed,decoy?"decoy":"weak",n,centre?"center":"fixed",mode==TRACE?"sleep":"all",need,hit,waste,calls,base,saved,limit);
}
int main(int argc,char **argv){
    static Trial t[T];B ring[16];
    int validation=argc>1&&!strcmp(argv[1],"validation");
    puts("seed,scene,blocks,score,gate,need,hit,waste,calls,base,saved,limit");
    int start=validation?64710001:63710001;
    for(int seed=start;seed<start+(validation?256:128);seed++)for(int d=0;d<2;d++){
        stream(t,ring,seed,d);
        if(validation){
            test(t,ring,1,0,TRACE,seed,d,1);
            test(t,ring,1,1,TRACE,seed,d,1);
            test(t,ring,4,1,TRACE,seed,d,1);
            test(t,ring,4,1,TRACE,seed,d,4);
            test(t,ring,4,1,TRACEALL,seed,d,1);
        }else for(int n=1;n<=16;n*=4)for(int c=0;c<2;c++)for(int m=TRACE;m<=TRACEALL;m++)test(t,ring,n,c,m,seed,d,n);
    }
    return 0;
}
