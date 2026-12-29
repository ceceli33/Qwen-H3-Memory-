// QHM 112. C++17. Simülatör, gözlenebilir öğrenci ve puanlayıcı ayrıdır.
#include <array>
#include <vector>
#include <algorithm>
#include <chrono>
#include <ctime>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <cstdint>
#include <cstring>
#include <cassert>
#include <string>
using namespace std;
#ifdef NDEBUG
#error Denetimleri kapatmayin
#endif
using U=uint64_t;using B=uint8_t;
constexpr int N=64,T=192;
U mix(U x){x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
float rnd(U x,int j){return float(mix(x+0x9e3779b97f4a7c15ULL*U(1+j))>>40)/16777216.f;}
int add(int i,int ax,int sign){
    int k=1<<(2*ax),v=(i/k)%4;
    return i+( (v+sign+4)%4-v)*k;
}
struct Geometry{
    B peers[N][8]{};
    Geometry(){
        for(int i=0;i<N;i++){
            // İlk komşu ±x, ±y ya da ±z. İkinci atlama başka bir eksende.
            for(int r=0;r<8;r++){
                int a=(r/2)%3,b=(a+1)%3;
                int mid=add(i,a,(r&1)?-1:1);
                peers[i][r]=add(mid,b,r<6?1:-1);
                assert(i!=peers[i][r]);
                for(int h=0;h<r;h++)assert(peers[i][h]!=peers[i][r]);
            }
        }
    }
};
const Geometry geo;
enum Mode{FULL,NOPROBE,UNIFORM,FIXED,EQUAL,NOLEARN,FREEZE,RANDQ,ALLQ};
enum World{NORMAL,SPARSE,ROTATE,ECHO,DECOY,TWIN};
struct Param{float theta,rate;};
struct Slot{
    // q: tahmini bağımsızlık sinyali. Birbirinden farklı iki kalıcılık ve türev izi.
    float q[8]{},yes=0,no=0,py=0,pn=0,ly=0,ln=0;
    int8_t vote=1,reply=0,offer=0,used=-1,best=-1,backup=-1;
    B step=0;
};
struct Brain{Slot cell[N]{}; int8_t cache[N]{};};
struct Count{
    int init=0,received=0,effective=0,probes=0,good=0,late=0,known=0,flips=0,bindings=0,remaps=0,feedback=0;
    int beforeA=0,badA=0,beforeB=0,badB=0,both=0,clean=0,finalA=0,hits=0,errors=0,partial=0;
    int speedB=0,speedA=0,gotB=0,gotA=0,upd=0,first=0,second=0;
    float lpd=0,lnd=0;
};
float sig(float x){return 1.f/(1.f+expf(-x));}
inline float clip(float x,float a,float b){return max(a,min(b,x));}
inline int readout(const Slot &s,const Param& p){return s.no-s.yes>p.theta?-s.vote:s.vote;}
inline void rank_slots(Slot& s,Count& c){
    int a=0,b=1;if(s.q[b]>s.q[a])swap(a,b);
    for(int k=2;k<8;k++){
        if(s.q[k]>s.q[a]){b=a;a=k;}
        else if(s.q[k]>s.q[b])b=k;
    }
    if(s.q[a]<.13f)a=-1;
    if(s.q[b]<.13f)b=-1;
    c.bindings+=(a>=0&&a!=s.best)+(b>=0&&b!=s.backup);
    c.remaps+=(s.best>=0&&a>=0&&a!=s.best);
    s.best=a;s.backup=b;
}
struct Request{int peer,choice,shown;bool weighted;};
// Her ziyaret önce önceki tek isteğin cevabını işler. Okuyucuya gerçek işaret verilmez.
Request visit(Slot& s,int node,int seen,float explore,float select,float challenge,Mode mode,Param p,Count& c){
    if(!s.step)s.vote=seen;
    bool weighted=false;
    if(s.used>=0 && s.reply!=0){
        c.feedback++;
        int j=s.used;
        // Bu sorgudan önceki güvenle içeriği kullan. Sonraki karar için güveni güncelle.
        float weight=mode==UNIFORM||mode==FIXED||mode==ALLQ?1.f:clip((s.q[j]-.12f)*3.f,0.f,1.f);
        weighted=weight>0 && mode!=FREEZE;
        float surprise=(s.reply!=s.offer);
        if(mode!=FIXED && mode!=UNIFORM){
            s.q[j]+=.24f*(surprise-s.q[j]);
            rank_slots(s,c);
        }
        float positive=s.vote==s.reply?1.f:0.f;
        float err=(positive-sig(1.7f*(s.yes-s.no)))*weight;
        // Bir adım sonraki görünür yanıtın tahmin hatası iki kalıcılık nöronuna döner.
        if(mode!=FREEZE && mode!=NOLEARN && mode!=EQUAL && weight>0){
            s.ly=clip(s.ly+p.rate*err*s.py,-1.2f,1.2f);
            s.ln=clip(s.ln-p.rate*err*s.pn,-1.2f,1.2f);
            c.upd++;
        }
        float a=mode==EQUAL?.79f:sig(1.35f+s.ly);
        float b=mode==EQUAL?.79f:sig(1.20f+s.ln);
        s.py=clip(a*s.py+a*(1-a)*s.yes,0,4);
        s.pn=clip(b*s.pn+b*(1-b)*s.no,0,4);
        s.yes=a*s.yes+positive*weight;
        s.no=b*s.no+(1-positive)*weight;
        if(mode==FREEZE){s.yes=s.no=s.py=s.pn=s.ly=s.ln=0;}
        if(mode!=FREEZE && readout(s,p)!=s.vote){
            s.vote=-s.vote;swap(s.yes,s.no);s.py=s.pn=0;c.flips++;
        }
    }
    int j=min(7,int(select*8));
    // İki bağlantı yuvası ve yoklama. İlk ziyaretler ortak adayları birer kez dener.
    if(s.step<8)j=(s.step+node)%8;
    else if(mode==FIXED)j=s.step%2;
    else if(mode!=UNIFORM && mode!=RANDQ && explore>.20f && s.best>=0)
        j=s.backup>=0&&select<.27f?s.backup:s.best;
    int shown=(mode!=NOPROBE && challenge<.5f)?-seen:seen;
    s.used=j;s.offer=shown;s.step++;
    return {geo.peers[node][j],j,shown,weighted};
}
struct Scene{
    int current,cue; bool present;
    U ticket;
    float explore,select,challenge;
};
struct Channel{int response;bool independent;};
// Ortamın hangi üç uzak uçta kendi kaydı olduğu gizli. Öğrenci yalnız birini okuyabilir.
Channel emit(const Scene& a,const Request& req,int node,int t,int seed,World world){
    U z=U(seed)*5851+node;
    int endpoint=-1;
    for(int j=0;j<8;j++)if(geo.peers[node][j]==req.peer)endpoint=j;
    assert(endpoint==req.choice);
    int rank=(endpoint*int(1+2*int(rnd(z,12)*4))+int(rnd(z,16)*8))%8;
    if((world==ROTATE || world==DECOY)&&t>=97)rank=(rank+4)%8;
    bool real=(rank<3&&world!=ECHO&&world!=TWIN);
    int o=real?a.current:req.shown;
    if(world==DECOY && t>=97 && rank>=4 && rank<7) {o=-a.current;real=false;}
    if(rnd(a.ticket,13+endpoint)<(real?.05f:.015f))o=-o;
    return {a.present?o:0,real};
}
int original(int seed,int i){return rnd(U(seed)*733+i,2)<.5f?1:-1;}
Scene scene(int n,int i,int t,World w){
    U u=U(n)*1000003+U(i)*4096+t;
    int a=original(n,i);
    bool Btime=t>=97&&t<=160;
    bool trick=(t>=65&&t<=80)||(t>=129&&t<=144);
    int actual=Btime?-a:a;
    int cue=trick?-actual:actual;
    if(w==TWIN&&trick)actual=-actual;
    if(rnd(u,1)<.12f)cue=-cue;
    bool ok=rnd(u,2)<(w==SPARSE?.35f:.96f);
    return {actual,cue,ok,u,rnd(u,4),rnd(u,5),rnd(u,6)};
}
struct Trace{int start1=0,start2=0,failed1=0,failed2=0,atB=0,firstB=0,firstA=0;};
struct Result{Brain b{};Count c{};U history=0;};
using Tape=vector<array<Scene,64>>;
Tape data(int seed,World w){
    Tape v(T);
    for(int t=1;t<=T;t++)for(int i=0;i<N;i++)v[t-1][i]=scene(seed,i,t,w);
    return v;
}
inline void score(Trace& h,Count& c,int sign,int a,int t,const Scene& v){
    c.hits+=sign==v.current;
    if(t==1)c.init+=sign==v.current;
    if(t==64){h.start1=sign==a;c.beforeA+=h.start1;}
    if(t>=65&&t<=80&&sign!=v.current)h.failed1=1;
    if(t==80)c.badA+=h.start1&&h.failed1;
    if(t>=97&&t<=128&&sign==-a&&!h.firstB){h.firstB=t-96;c.gotB++;c.speedB+=h.firstB;}
    if(t==128){h.start2=h.atB=(sign==-a);c.beforeB+=h.start2;}
    if(t>=129&&t<=144&&sign!=v.current)h.failed2=1;
    if(t==144)c.badB+=h.start2&&h.failed2;
    if(t>=161&&sign==a&&!h.firstA){h.firstA=t-160;c.gotA++;c.speedA+=h.firstA;}
    if(t==192){c.both+=h.atB&&sign==a;c.finalA+=sign==a;
        c.clean+=h.start1&&!h.failed1&&h.start2&&!h.failed2&&sign==a;}
}
// Tüm düğümlerin cevapları her karede denetlenir. Sık ve seyrek aynı banttadır.
Result run(int seed,World w,Mode mode,Param p,int active,bool sleep,const Tape& d, U *frames=nullptr){
    Result res{};Trace traces[N]{};bool independent[N]{};
    auto &b=res.b;auto& c=res.c;
    for(int i=0;i<N;i++)b.cache[i]=readout(b.cell[i],p);
    for(int t=1;t<=T;t++)for(int first=0;first<64;first+=active){
        for(int i=first;i<first+active;i++){
            auto& s=b.cell[i];const auto &v=d[t-1][i];
            bool received=independent[i] && s.reply!=0;
            auto req=visit(s,i,v.cue,v.explore,v.select,v.challenge,mode,p,c);
            auto r=emit(v,req,i,t,seed,w);s.reply=r.response;
            c.received+=received;c.effective+=received&&req.weighted;independent[i]=r.independent;
            c.probes++;c.good+=r.independent;
            if(t>=161){c.late+=r.independent;c.known++;}
            if(t<=64)c.first+=r.independent;
            if(t>=97&&t<=112)c.second+=r.independent;
        }
        int start=sleep?first:0,stop=sleep?first+active:64;
        for(int j=start;j<stop;j++)b.cache[j]=readout(b.cell[j],p);
        for(int i=first;i<first+active;i++)
            score(traces[i],c,b.cache[i],original(seed,i),t,d[t-1][i]);
        // Her karede bütün kararlar sonuca katılır.
        U mask=0;
        for(int i=0;i<N;i++)mask|=U(b.cache[i]>0)<<i;
        if(frames)frames[(t-1)*(N/active)+first/active]=mask;
        res.history=mix(res.history^mask);
    }
    for(auto& a:b.cell){c.lpd+=a.ly;c.lnd+=a.ln;}
    assert(c.probes==64*192);
    return res;
}
bool same(const Result& a,const Result& b){
    if(a.history!=b.history || memcmp(a.b.cache,b.b.cache,N))return false;
    for(int i=0;i<N;i++){
        const auto &x=a.b.cell[i], &y=b.b.cell[i];
        for(int j=0;j<8;j++)if(x.q[j]!=y.q[j])return false;
        if(x.yes!=y.yes||x.no!=y.no||x.py!=y.py||x.pn!=y.pn||x.ly!=y.ly||x.ln!=y.ln||
        x.vote!=y.vote||x.reply!=y.reply||x.offer!=y.offer||x.used!=y.used||x.best!=y.best||x.backup!=y.backup||x.step!=y.step)return false;
    }return true;
}
int main(int argc,char** argv){
    assert(argc==5||argc==6);
    int start=stoi(argv[1]),count=stoi(argv[2]);
    Param p{stof(argv[3]),stof(argv[4])};
    if(argc==6){
        volatile U checksum=0;
        auto x=data(start,NORMAL);
        for(int k:{4,64}){
            U m1[T*16],m2[T*16];
            auto a=run(start,NORMAL,FULL,p,k,false,x,m1),b=run(start,NORMAL,FULL,p,k,true,x,m2);
            assert(same(a,b)&&!memcmp(m1,m2,sizeof(U)*T*(N/k)));
            for(int i=0;i<7;i++){
                double tim[2]{};
                for(int j=0;j<2;j++){
                    int z=(i+j)%2;
                    clock_t c0=clock();
                    for(int y=0;y<10;y++){
                        auto r=run(start,NORMAL,FULL,p,k,bool(z),x);
                        checksum=checksum*31+r.history+r.c.hits+r.c.remaps;
                    }
                    tim[z]=1000.*(clock()-c0)/CLOCKS_PER_SEC/10;
                }
                cout<<k<<","<<i<<","<<tim[0]<<","<<tim[1]<<"\n";
            }
        }
        return checksum==1;
    }
    cout<<"seed,world,mode,a,ha,b,hb,both,complete,finalA,hits,good,late,binding,remap,feedback,flips,updates,first,second,lagB,nB,lagA,nA,ly,ln,init,received,effective,brain,slot\n";
    for(int seed=start;seed<start+count;seed++){
        for(auto w:{NORMAL,SPARSE,ROTATE,ECHO,DECOY}){
            Tape x=data(seed,w);
            for(auto mode:{FULL,NOPROBE,UNIFORM,FIXED,EQUAL,NOLEARN,FREEZE,RANDQ,ALLQ}){
                U frames1[T*16],frames2[T*16];
                auto one=run(seed,w,mode,p,4,true,x,frames1);
                auto two=run(seed,w,mode,p,4,false,x,frames2);assert(same(one,two));
                assert(!memcmp(frames1,frames2,sizeof(frames1)));
                if(w==ECHO){assert(same(one,run(seed,TWIN,mode,p,4,true,data(seed,TWIN),frames2)));assert(!memcmp(frames1,frames2,sizeof(frames1)));}
                auto& c=one.c;
                cout<<seed<<','<<w<<','<<mode<<','<<c.beforeA<<','<<c.badA<<','<<c.beforeB<<','<<c.badB<<','<<c.both<<','<<c.clean<<','<<c.finalA<<','<<c.hits<<','<<c.good<<','<<c.late<<','<<c.bindings<<','<<c.remaps<<','<<c.feedback<<','<<c.flips<<','<<c.upd<<','<<c.first<<','<<c.second<<','<<c.speedB<<','<<c.gotB<<','<<c.speedA<<','<<c.gotA<<','<<c.lpd<<','<<c.lnd<<','<<c.init<<','<<c.received<<','<<c.effective<<','<<sizeof(Brain)<<','<<sizeof(Slot)<<'\n';
            }
        }
    }
}
