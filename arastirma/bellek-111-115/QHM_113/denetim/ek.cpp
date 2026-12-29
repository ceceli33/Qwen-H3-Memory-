#include "model.h"
enum Challenge{TRUE_EVIDENCE,MISSING,SWAP,FAKE_CONTROL,CHANCE};
enum Policy{UNAUDITED,NEURON,SIMPLE_GUARD,MEAN_GUARD};
struct Results{
    Count total{};int probes=0,ordinary=0,reversed=0,held=0,normal=0,used=0,lag=0,lagN=0;
};
const Settings config{.55f,1.15f,.08f,-1.f,.96f};
int message(const Scene& e,int t,int a,int switchTime,bool probe,Challenge world){
    if(world==MISSING||rnd(e.ticket,30)>=.25f)return 0;
    int target=probe?1:e.current;
    int effect=(a==target?1:-1)*(rnd(e.ticket,31)<.1f?-1:1);
    if(world==CHANCE)return (rnd(e.ticket,45)<.5f?-1:1)*a;
    if(t>=switchTime&&(world==SWAP||(world==FAKE_CONTROL&&!probe)))return -effect;
    return effect;
}
void extra(int n,const Trial& tape,Challenge world,Policy policy,Results& z){
    LocalMemory mem[N]{};Neuron selector{};selector.w[0]=config.bias;
    float logit=0,avg=.5f;
    Trace tracks[N]{};
    int start=81+int(rnd(n,54)*40);bool found=false;
    for(int t=1;t<=T;t++){
        float belief=policy==MEAN_GUARD?avg:sig(logit);
        int flip=policy==UNAUDITED?1:(belief>.65f?1:belief<.35f?-1:0);
        z.reversed+=flip<0;z.held+=flip==0;z.normal+=flip==1;
        if(t>=start&&flip<0&&!found){z.lag+=t-start;z.lagN++;found=true;}
        int action[N]{};Obs advice[N]{};
        for(int i=0;i<N;i++){
            auto& e=tape[t-1][i];
            auto u=choose(e.x,mem[i],selector,0.f,policy==SIMPLE_GUARD?SIMPLE:SHARED);
            advice[i]=u;
            int a=flip?u.action:e.x.v;
            action[i]=a;
            score(tracks[i],z.total,a,original(n,i),t,e.env);
        }
        if(t==T)break;
        array<float,F> grad{};int qty=0;
        for(int i=0;i<N;i++){
            const auto& e=tape[t-1][i];
            bool probe=rnd(e.env.ticket,42)<.125f;
            int v=message(e.env,t,action[i],start,probe,world);
            if(!v)continue;
            if(probe){
                z.probes++;
                float label=action[i]*v>0?1.f:0.f;
                logit=clip(logit+.5f*(label-sig(logit)),-4.f,4.f);
                avg+=.1f*(label-avg);
                continue;
            }
            z.ordinary++;
            if(!flip)continue;
            z.used++;
            int reward=flip*v;
            observe(mem[i],reward,action[i],config);
            const auto& u=advice[i];
            if(u.differs&&policy!=SIMPLE_GUARD){
                float label=(reward*action[i]==e.x.v)?1.f:0.f;
                for(int j=0;j<F;j++)grad[j]+=(label-u.p)*u.x[j];
                qty++;
            }
        }
        if(qty)train(selector,grad,config.eta/sqrtf(float(qty)));
    }
}
int main(){
    cout<<"start,world,feed,mode,a,ha,b,hb,both,full,hits,probes,outcomes,used,normal,hold,reverse,lag,lagN\n";
    for(int start:{113300,113400})for(World w:{NORMAL,SPARSE,ROTATE,ECHO,DECOY}){
        Results out[5][4]{};int sums[4]{};
        for(int seed=start;seed<start+24;seed++){
            auto v=prepare(seed,w);
            auto ref=run(seed,w,FULL,locked,4,true,data(seed,w));
            sums[0]+=ref.c.clean;sums[1]+=ref.c.hits;sums[2]+=ref.c.badA;sums[3]+=ref.c.badB;
            for(int j=0;j<5;j++)for(int m=0;m<4;m++)extra(seed,v,Challenge(j),Policy(m),out[j][m]);
        }
        for(int j=0;j<5;j++)for(int m=0;m<4;m++){
            auto& r=out[j][m];auto& c=r.total;
            if(j==MISSING&&m>0){
                assert(c.clean==sums[0]&&c.hits==sums[1]&&c.badA==sums[2]&&c.badB==sums[3]);
            }
            assert(r.probes==out[j][0].probes&&r.ordinary==out[j][0].ordinary);
            cout<<start<<','<<w<<','<<j<<','<<m;
            for(int k:{c.beforeA,c.badA,c.beforeB,c.badB,c.both,c.clean,c.hits,r.probes,r.ordinary,r.used,r.normal,r.held,r.reversed,r.lag,r.lagN})cout<<','<<k;
            cout<<'\n';
        }
    }
    return 0;
}
