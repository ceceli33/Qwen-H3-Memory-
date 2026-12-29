// QHM 113. Uygulama, kilitli QHM 112 kaynağının main öncesini içerir.
#include "cekirdek.h"
#include <sstream>
constexpr int F=6;
enum Feedback{REGULAR,NONE,COIN,INVERT,COPY,OFFSET,FUTURE};
enum Model{OLD,SIMPLE,STAT,LOCAL,SHARED,FROZEN};
struct Settings{float decay,threshold,eta,bias,forget;};
struct Inputs{int v,cue;float support,quality;};
struct Event{Inputs x;Scene env;};
using Trial=array<array<Event,N>,T>;
using Decisions=array<array<int8_t,N>,T>;
struct Neuron{float w[F]{};};
struct LocalMemory{float e=0;int8_t v=0,last=0;};
struct State{array<LocalMemory,N> memory{};array<Neuron,N> neuron{};float mean=0;};
struct Obs{int action;float p;array<float,F> x;bool differs;};
struct Count113{
    Count c{};
    int conflicts=0,pick=0,wouldRight=0,right=0,post=0,pickpost=0,pre=0,pickpre=0;
    int seen=0,train=0,o_only=0,s_only=0,steps=0,corrupt=0;
    double brier=0;
};
struct Experiment{State end{};Decisions actions{};Count113 m{};};
const Param locked{1.15f,.06f};
Trial prepare(int seed,World world){
    Trial list{};
    for(int i=0;i<N;i++){
        Slot s{};Count k{};
        for(int t=1;t<=T;t++){
            auto v=scene(seed,i,t,world);
            auto q=visit(s,i,v.cue,v.explore,v.select,v.challenge,FULL,locked,k);
            // Karar çıktığı anda henüz sorgunun yeni cevabı görülmedi.
            list[t-1][i]={{readout(s,locked),v.cue,clip((s.yes-s.no)*.25f,-1,1),
                           s.best<0?0.f:s.q[s.best]},v};
            s.reply=emit(v,q,i,t,seed,world).response;
        }
    }
    return list;
}
// Öğrenciye yalnız 0 (yok) veya ±1 (eylemin sonucu) verilir.
int consequence(const Scene& e,int t,int act,Feedback condition){
    if(condition==NONE||rnd(e.ticket,30)>=.25f)return 0;
    int result=(e.current==act?1:-1)*(rnd(e.ticket,31)<.10f?-1:1);
    if(condition==COIN)return rnd(e.ticket,31)<.5f?-1:1;
    if(condition==COPY)return act*e.cue;
    if((condition==INVERT&&t>=97)||(condition==FUTURE&&t>=96))return -result;
    return result;
}
Obs choose(const Inputs& j,LocalMemory& s,const Neuron& n,float mean,Model model){
    if(!s.v)s.v=j.cue;
    // Özellikler işaret değişimine göre simetriktir. Doğru yanıt ve saat girdi olamaz.
    array<float,F> x{1.f,j.support,j.quality,clip(s.e*j.v*.25f,-1,1),
                     float(j.cue*j.v)*.6f,float(s.last*j.v)*.6f};
    float f=0;
    for(int l=0;l<F;l++)f+=x[l]*n.w[l];
    float p=sig(f);
    if(model==STAT)p=.5f+.5f*mean;
    if(model==SIMPLE)p=0;
    if(model==OLD)p=1;
    return {p>=.5f?j.v:s.v,p,x,j.v!=s.v};
}
void observe(LocalMemory& s,int outcome,int action,Settings h){
    if(!outcome)return;
    s.last=outcome*action;
    s.e=h.decay*s.e+s.last;
    if(fabs(s.e)>h.threshold)s.v=s.e>0?1:-1;
}
void train(Neuron& n,const array<float,F>& grad,float factor){
    for(int k=0;k<F;k++)n.w[k]=clip(n.w[k]+factor*grad[k],-4,4);
}
Experiment simulate(int seed,const Trial& list,Feedback cond,Model model,Settings h){
    Experiment r{};
    State& state=r.end;
    Count113& z=r.m;
    Trace tracks[N]{};
    for(auto& n:state.neuron)n.w[0]=h.bias;
    int offset[N]{};
    if(cond==OFFSET)for(int i=0;i<N;i++)offset[i]=int(64*rnd(U(seed)*9047+i,53));
    for(int frame=1;frame<=T+(cond==OFFSET?63:0);frame++){
        Obs chosen[N]{};
        // Evre 1. Bütün etkin adreslerin kararını geri bildirimsiz sabitle.
        for(int i=0;i<N;i++){
            int t=frame-offset[i];if(t<1||t>T)continue;
            const auto &e=list[t-1][i];
            auto& n=state.neuron[model==LOCAL?i:0];
            auto u=choose(e.x,state.memory[i],n,state.mean,model);
            chosen[i]=u;
            r.actions[t-1][i]=u.action;
            score(tracks[i],z.c,u.action,original(seed,i),t,e.env);
            if(u.differs){
                z.conflicts++;
                bool follow=u.action==e.x.v,ok=e.x.v==e.env.current;
                z.pick+=follow;z.wouldRight+=ok;z.right+=u.action==e.env.current;
                z.brier+=(u.p-ok)*(u.p-ok);
                if(t<=96){z.pre++;z.pickpre+=follow;}else{z.post++;z.pickpost+=follow;}
            }
        }
        // Evre 2. Bir sonraki çerçeve sınırında dönen önceki sonuca bağla.
        array<float,F> grad{};int ntrain=0,sum=0;
        for(int i=0;i<N;i++){
            int t=frame-offset[i];if(t<1||t>=T)continue;
            const auto &e=list[t-1][i];
            auto u=chosen[i];int v=consequence(e.env,t,u.action,cond);
            if(!v)continue;
            z.seen++;
            int decoded=u.action*v;
            z.corrupt+=decoded!=e.env.current;
            observe(state.memory[i],v,u.action,h);
            if(!u.differs)continue;
            float label=float(decoded==e.x.v);
            ntrain++; sum+=label>0?1:-1;
            if(model==LOCAL||model==SHARED){
                array<float,F> one{};
                for(int j=0;j<F;j++){
                    one[j]=(label-u.p)*u.x[j];
                    grad[j]+=one[j];
                }
                if(model==LOCAL){train(state.neuron[i],one,h.eta);z.steps++;}
            }
        }
        if(ntrain){
            if(model==SHARED){train(state.neuron[0],grad,h.eta/sqrtf(float(ntrain)));z.steps++;}
            if(model==STAT){
                state.mean=h.forget*state.mean+(1-h.forget)*float(sum)/ntrain;z.steps++;
            }
            z.train+=ntrain;
        }
    }
    return r;
}
void checkTwin(const Experiment &a,const Experiment &b){
    assert(a.actions==b.actions);
    for(int i=0;i<N;i++){
        auto &s=a.end.memory[i], &t=b.end.memory[i];
        assert(s.e==t.e&&s.v==t.v&&s.last==t.last);
        for(int k=0;k<F;k++)assert(a.end.neuron[i].w[k]==b.end.neuron[i].w[k]);
    }
    assert(a.end.mean==b.end.mean);
}
void report(int seed,int w,int feed,string model,const Experiment& r){
    const auto &s=r.m;const auto &c=s.c;
    cout<<seed<<','<<w<<','<<feed<<','<<model;
    for(int k:{c.beforeA,c.badA,c.beforeB,c.badB,c.both,c.clean,c.hits,c.finalA,
               s.conflicts,s.pick,s.wouldRight,s.right,s.pre,s.pickpre,s.post,s.pickpost,
               s.seen,s.train,s.steps,s.corrupt})cout<<','<<k;
    cout<<','<<setprecision(12)<<s.brier<<'\n';
}
int main(int argc,char** argv){
    assert(argc==4||argc==9);
    int start=stoi(argv[1]),count=stoi(argv[2]);string pass=argv[3];
    Settings fixed{.75f,1.15f,0,0,0};
    Settings h=fixed;
    if(argc==9)h={stof(argv[4]),stof(argv[5]),stof(argv[6]),stof(argv[7]),stof(argv[8])};
    cout<<"seed,w,budget,arm,a,ha,b,hb,both,full,hits,end,conflicts,pick,oldRight,right,early,pickEarly,late,pickLate,seen,train,steps,corrupt,brierSum\n";
    for(int n=start;n<start+count;n++)for(World w:{NORMAL,SPARSE,ROTATE,ECHO,DECOY}){
        Trial list=prepare(n,w);
        auto send=[&](Feedback feed,string tag,Model model,Settings s){
            auto r=simulate(n,list,feed,model,s);report(n,w,feed,tag,r);
        };
        if(pass=="ref"){
            send(REGULAR,"old",OLD,fixed);send(REGULAR,"s112",SIMPLE,fixed);continue;
        }
        int k=0;
        if(pass=="simple"){
            for(float decay:{.55f,.75f,.90f})for(float threshold:{.80f,1.15f,1.65f})
                send(REGULAR,to_string(k++),SIMPLE,{decay,threshold,0,0,0});
            continue;
        }
        if(pass=="gate"){
            for(float a:{.08f,.25f,.65f,1.3f})for(float b:{-1.f,0.f,1.f})
                send(REGULAR,to_string(k++),SHARED,{h.decay,h.threshold,a,b,0});
            for(float f:{.30f,.65f,.85f,.96f})
                send(REGULAR,to_string(k++),STAT,{h.decay,h.threshold,0,0,f});
            continue;
        }
        assert(pass=="blind");
        for(auto fb:{REGULAR,NONE,COIN,INVERT,COPY,OFFSET}){
            auto r=simulate(n,list,fb,SHARED,h);
            report(n,w,fb,"net",r);
            send(fb,"simple",SIMPLE,h);
            send(fb,"scalar",STAT,h);
            if(fb==REGULAR){
                send(fb,"s112",SIMPLE,fixed);
                send(fb,"old",OLD,fixed);
                send(fb,"local",LOCAL,h);
                send(fb,"frozen",FROZEN,h);
                auto g=simulate(n,list,FUTURE,SHARED,h);
                for(int t=0;t<96;t++)assert(g.actions[t]==r.actions[t]);
                auto a=run(n,w,FULL,locked,4,true,data(n,w));
                auto b=simulate(n,list,fb,OLD,fixed);
                assert(a.c.hits==b.m.c.hits&&a.c.clean==b.m.c.clean);
                assert(a.c.badA==b.m.c.badA&&a.c.badB==b.m.c.badB);
            }
            if(fb==NONE&&w==ECHO)checkTwin(r,simulate(n,prepare(n,TWIN),fb,SHARED,h));
        }
    }
    return 0;
}
