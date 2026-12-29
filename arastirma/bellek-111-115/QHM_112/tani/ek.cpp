// Ana sınama sonrası tanı. Temel kodda değişiklik yok.
#include "cekirdek.h"
enum Diagnosis {BASE,OUTCOME,RANDOMSIGN,INVERTED,SINGLE};
int reward(const Scene& v,int action,Diagnosis how){
    // Ortam eylemin başarısını gürültüyle bildirir. Öğrenci yalnız bu biti alır.
    if(how==BASE || rnd(v.ticket,30)>=.25f)return 0;
    if(how==RANDOMSIGN)return rnd(v.ticket,31)<.5f?-1:1;
    int z=(action==v.current?1:-1)*(rnd(v.ticket,31)<.10f?-1:1);
    return how==INVERTED?-z:z;
}
struct Calibration{
    float credibility[8]{},short_term=0;
    int result=0;
    int direct=0,corrected=0;
    void observe(Slot &s,Diagnosis d,int cue){
        if(s.step==0)direct=cue;
        if(result){
            int signal=result*(d==SINGLE?direct:s.vote);
            short_term=.75f*short_term+signal;
            if(fabs(short_term)>1.15f)direct=short_term>0?1:-1;
            if(s.reply){
                float &v=credibility[s.used];
                v=.45f*v+.55f*(signal*s.reply);
            }
        }
        if(d!=SINGLE&&s.reply&&credibility[s.used]<-.2f&&s.q[s.used]>.12f){
            s.reply=-s.reply;corrected++;
        }
    }
};
int main(){
    Param p{1.15f,.06f};
    cout<<"start,world,method,a,ha,b,hb,both,complete,finalA,hits,available,corrections,honest,disagree_honest,liar,disagree_liar\n";
    for(int start:{112300,112400})for(World w:{NORMAL,SPARSE,ROTATE,ECHO,DECOY})
    for(auto d:{BASE,OUTCOME,RANDOMSIGN,INVERTED,SINGLE}){
        Count c{};int available=0,corrected=0,honest=0,dh=0,liar=0,dl=0;
        for(int n=start;n<start+24;n++){
            auto before=c;
            for(int i=0;i<N;i++){
                Slot s{};Trace a{};Calibration z{};
                for(int t=1;t<=T;t++){
                    auto v=scene(n,i,t,w);
                    available+=z.result!=0;
                    z.observe(s,d,v.cue);
                    int action=z.direct;
                    if(d!=SINGLE){
                        auto req=visit(s,i,v.cue,v.explore,v.select,v.challenge,FULL,p,c);
                        auto r=emit(v,req,i,t,n,w);s.reply=r.response;
                        action=readout(s,p);
                        if(w==DECOY&&t>=97&&r.response){
                            if(r.independent){honest++;dh+=r.response!=req.shown;}
                            else if(emit(v,req,i,t,n,NORMAL).independent){liar++;dl+=r.response!=req.shown;}
                        }
                    }else s.step++;
                    z.result=reward(v,action,d);
                    score(a,c,action,original(n,i),t,v);
                }
                corrected+=z.corrected;
            }
            if(d==BASE){
                auto base=run(n,w,FULL,p,4,true,data(n,w));
                assert(base.c.hits==c.hits-before.hits && base.c.clean==c.clean-before.clean);
                assert(base.c.badA==c.badA-before.badA && base.c.badB==c.badB-before.badB);
                assert(base.c.both==c.both-before.both);
            }
        }
        cout<<start<<','<<w<<','<<d<<','<<c.beforeA<<','<<c.badA<<','<<c.beforeB<<','<<c.badB<<','<<c.both<<','<<c.clean<<','<<c.finalA<<','<<c.hits<<','<<available<<','<<corrected<<','<<honest<<','<<dh<<','<<liar<<','<<dl<<"\n";
    }
    return 0;
}
