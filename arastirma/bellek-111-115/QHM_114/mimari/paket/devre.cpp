// QHM 114. Only synthetic inputs; a learner never receives the hidden state.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error Checks must remain active
#endif
constexpr int D=12,T=96,L=3,K=6,M=8;
constexpr double threshold(double z){return z>=0?1.:-1.;}
using X=array<double,28>;
struct Public{int i;array<int,4> v;};
struct Outcome{int observation;bool sampled;};
struct Label{int phase,truth;bool mobile;};
struct Trial{Public f;Outcome o;Label evaluation;};
const char* environments[K]={"independent","two_copies","burst","rare","shared_clean","shared_misleading"};
const char* methods[M]={"single","joint","four","four_frozen","write_half","uniform_priority","flat_trust","no_memory"};
struct World{
  vector<Trial> events;
  World(int key,int env,bool hard){
    mt19937 r(key*19+env);
    auto coin=[&](double p){return r()/4294967296.0<p;};
    array<int,D> order,ids,change,back,fake;
    array<int,4> src={0,1,2,3};shuffle(src.begin(),src.end(),r);
    iota(order.begin(),order.end(),0);ids=order;shuffle(ids.begin(),ids.end(),r);
    fake=ids;shuffle(fake.begin(),fake.end(),r);
    for(int i:order){change[i]=28+r()%10;back[i]=68+r()%10;}
    events.reserve(D*T);
    for(int t=0;t<T;t++){
      shuffle(order.begin(),order.end(),r);
      for(int i:order){
        int phase=t<change[i]?0:(t<back[i]?1:2);
        int y=(ids[i]<6&&phase==1)?-1:1;
        int copy=(fake[i]<6&&phase==1)?-1:1;
        int role=(t/(hard?11:24))%4;
        double p[4]={.97,.85,.66,hard?.22:.38};
        Public f{};f.i=i;
        for(int j=0;j<4;j++){
          int rank=(j+role)%4;
          double quality=p[rank]-(rank==0?.18*((t%(hard?11:24))/double(hard?11:24)):0);
          f.v[src[j]]=coin(quality)?y:-y;
        }
        if(env==1||env==3)f.v[src[1]]=f.v[src[0]];
        if(env==2&&((t>=17&&t<29)||(t>=44&&t<60)||(t>=80&&t<89)))
          for(int j=0;j<3;j++)f.v[src[j]]=-y;
        if(env>=4)f.v.fill(copy);
        int result=env==5?copy:(coin(hard?.81:.94)?y:-y);
        bool sampled=coin(env==3?(hard?.035:.06):.25);
        events.push_back({f,{result,sampled},{phase,y,ids[i]<6}});
      }
    }
  }
};
// Causal features, identical for every learner. All values relative to the old sign.
struct Features{
  double fast[4]{},slow[4]{},shared[4]{},hist[D][4]{},local[D]{},lag[D]{},last[D]{};
  int clock=0,seen[D]{};
  X read(const Public& f){
    X x{};int i=f.i;
    int sum=accumulate(f.v.begin(),f.v.end(),0);
    for(int j=0;j<4;j++){
      double v=f.v[j];int a=j*6;
      x[a]=v;x[a+1]=fast[j];x[a+2]=slow[j];x[a+3]=shared[j];
      x[a+4]=v*(sum-v)/3.;x[a+5]=hist[i][j];
      hist[i][j]+=.25*(v-hist[i][j]);
    }
    x[24]=local[i];x[25]=lag[i];x[26]=last[i];
    x[27]=seen[i]?min(1.,(clock-seen[i])/96.):1.;
    clock++;return x;
  }
  void learn(const Public& f,int y){
    for(int j=0;j<4;j++){
      double h=f.v[j]*y;
      fast[j]+=.12*(h-fast[j]);slow[j]+=.018*(h-slow[j]);
      int n=0;for(int k=0;k<4;k++)if(k!=j&&f.v[k]!=y&&h<0)n++;
      shared[j]+=.10*(n/3.-shared[j]);
    }
    int i=f.i;local[i]+=.50*(y-local[i]);lag[i]+=.16*(y-lag[i]);
    last[i]=y;seen[i]=clock;
  }
};
template<int I,int H>struct Layer{
  static constexpr int W=(I+1)*H+H+1;
  array<double,W>w{},grad{},m{},s{};
  int steps=0;
  void init(mt19937& rng){
    normal_distribution<double> r(0,sqrt(2./(I+H)));
    for(double& v:w)v=r(rng);
  }
  struct Tape{array<double,H> h; double pred;};
  static constexpr int O=(I+1)*H;
  double run(const double* x,Tape& t)const{
    double v=w[O+H];
    for(int i=0;i<H;i++){
      int k=i*(I+1);double z=w[k+I];
      for(int j=0;j<I;j++)z+=w[k+j]*x[j];
      t.h[i]=tanh(z);v+=w[O+i]*t.h[i];
    }
    return t.pred=tanh(.5*v);
  }
  void backward(const double* x,const Tape& t,double d,double* out,double* dx=nullptr)const{
    out[O+H]+=d;
    for(int i=0;i<H;i++){
      out[O+i]+=d*t.h[i];int k=i*(I+1);
      double u=d*w[O+i]*(1-t.h[i]*t.h[i]);
      out[k+I]+=u;
      for(int j=0;j<I;j++){out[k+j]+=u*x[j];if(dx)dx[j]+=u*w[k+j];}
    }
  }
  void update(double rate,int count,bool online){
    ++steps;
    for(int i=0;i<W;i++){
      double g=grad[i]/count;grad[i]=0.;
      if(online){w[i]-=rate*g;continue;}
      m[i]=.9*m[i]+.1*g;s[i]=.999*s[i]+.001*g*g;
      w[i]-=rate*m[i]/(sqrt(s[i])+1e-7);
    }
  }
};
using Single=Layer<28,8>;
using V=Layer<6,6>; using J=Layer<36,5>;
using Prior=Layer<6,4>;using Truth=Layer<31,4>;using Trust=Layer<6,5>;using Plastic=Layer<6,4>;
static_assert(Single::W==241&&V::W+J::W==240&&Prior::W+Truth::W+Trust::W+Plastic::W==240);
constexpr int A=0,B=Prior::W,C=B+Truth::W,E=C+Trust::W;
constexpr int begin_at[]={A,B,C,E,240};
enum Run{FIT,DEV,TEST};
struct Credit{
  double p=0,alpha=0;
  double d[241]{},da[Plastic::W]{};
};
struct Cell{
  double m=0,half=0,elig[Plastic::W]{};
  void write(int y,const Credit& c){
    double err=y-m;
    for(int j=0;j<Plastic::W;j++)elig[j]=(1.-c.alpha)*elig[j]+err*c.da[j];
    m+=c.alpha*err;
    half+=.5*(y-half);
  }
};
struct Monitor{
 long updates[4]{},changed[4]{},worlds=0,replies=0,predictions=0;
 double square[4]{},minimum=1,maximum=0,alpha=0;
};
template<class F>void add(F& f,const double* slope,double delta,int n,bool online){
 for(int j=0;j<F::W;j++)f.grad[j]+=slope[j]*delta;
 if(n)f.update(online?.012:.003,n,online);
}
struct Net{
 Single body;V sub;J judge;Prior pr;Truth sign;Trust trust;Plastic write;
 int mode,batch=0;
 Net(int k=0):mode(k){
   mt19937 rng(7100);
   body.init(rng);sub.init(rng);judge.init(rng);
   pr.init(rng);sign.init(rng);trust.init(rng);write.init(rng);
 }
 void predict(const X& x,const Cell& c,Credit& q,double* ablate=nullptr)const{
   // q stores the action logit Jacobian at decision time, before its result arrives.
   if(mode==0){
     Single::Tape t;q.p=body.run(x.data(),t);
     body.backward(x.data(),t,1.,q.d);return;
   }
   if(mode==1){
     V::Tape a[4];J::Tape t;double z[36],dx[36]{};
     copy(x.begin(),x.end(),z);
     for(int j=0;j<4;j++){
       z[28+j]=sub.run(&x[6*j],a[j]);z[32+j]=x[6*j]*z[28+j];
     }
     q.p=judge.run(z,t);judge.backward(z,t,1.,q.d+V::W,dx);
     for(int j=0;j<4;j++){
       double h=z[28+j];
       sub.backward(&x[6*j],a[j],.5*(1.-h*h)*(dx[28+j]+x[6*j]*dx[32+j]),q.d);
     }
     return;
   }
   Prior::Tape ht[4];Trust::Tape tt[4];Truth::Tape ot;Plastic::Tape at;
   double p[4],w[4],z[31]{},dx[31]{},sum=0,avg=0;
   copy(x.begin(),x.end(),z);
   for(int j=0;j<4;j++){
     p[j]=exp(2.*pr.run(&x[6*j],ht[j]));sum+=p[j];
     w[j]=.5*(1.+trust.run(&x[6*j],tt[j]));avg+=.25*x[6*j];
   }
   for(int j=0;j<4;j++){
     p[j]/=sum;z[28]+=p[j]*w[j]*x[6*j];z[29]+=p[j]*w[j];
   }
   z[30]=c.m;q.p=sign.run(z,ot);
   sign.backward(z,ot,1.,q.d+B,dx);
   double baseline=dx[28]*z[28]+dx[29]*z[29];
   for(int j=0;j<4;j++){
     double score=dx[28]*x[6*j]+dx[29];
     double u=ht[j].pred,v=tt[j].pred;
     // Priority softmax on 2*tanh(logit/2); trust is sigmoid(logit).
     pr.backward(&x[6*j],ht[j],(1.-u*u)*p[j]*(w[j]*score-baseline),q.d+A);
     trust.backward(&x[6*j],tt[j],.25*(1.-v*v)*p[j]*score,q.d+C);
   }
   double y[6]={x[24],x[25],x[26],x[27],avg,abs(avg)};
   double h=write.run(y,at);q.alpha=.5*(1+h);
   write.backward(y,at,.25*(1.-h*h),q.da);
   for(int k=0;k<Plastic::W;k++)q.d[E+k]=dx[30]*c.elig[k];
   if(ablate){
     // Read-only counterfactuals. Use the same online parameter trajectory.
     double v[31];copy(z,z+31,v);
     v[30]=c.half;ablate[0]=sign.run(v,ot);
     v[30]=0;ablate[3]=sign.run(v,ot);v[30]=c.m;
     for(int m=1;m<=2;m++){
       v[28]=v[29]=0;
       for(int j=0;j<4;j++){
         double u=m==1?.25*w[j]:p[j]*.5;
         v[28]+=u*x[6*j];v[29]+=u;
       }
       ablate[m]=sign.run(v,ot);
     }
   }
 }
 array<double,240> weights()const{
   array<double,240> v;
   copy(pr.w.begin(),pr.w.end(),v.begin()+A);copy(sign.w.begin(),sign.w.end(),v.begin()+B);
   copy(trust.w.begin(),trust.w.end(),v.begin()+C);copy(write.w.begin(),write.w.end(),v.begin()+E);
   return v;
 }
 double& at(int j){
   if(j<B)return pr.w[j];
   if(j<C)return sign.w[j-B];
   if(j<E)return trust.w[j-C];
   return write.w[j-E];
 }
 void learn(const Credit& q,int y,bool online,Monitor* m){
   int n=++batch==(online?1:64)?batch:0;
   if(n)batch=0;
   double delta=.5*(q.p-y);
   if(!mode){add(body,q.d,delta,n,online);return;}
   if(mode==1){add(sub,q.d,delta,n,online);add(judge,q.d+V::W,delta,n,online);return;}
   auto old=weights();
   add(pr,q.d+A,delta,n,online);add(sign,q.d+B,delta,n,online);
   add(trust,q.d+C,delta,n,online);add(write,q.d+E,delta,n,online);
   if(m){
     auto now=weights();m->replies++;
     for(int g=0;g<4;g++){
       if(!equal(old.begin()+begin_at[g],old.begin()+begin_at[g+1],now.begin()+begin_at[g]))m->updates[g]++;
     }
   }
 }
 void flush(){
   if(!batch)return;
   if(!mode)body.update(.003,batch,false);
   if(mode==1){sub.update(.003,batch,false);judge.update(.003,batch,false);}
   if(mode==2){
      pr.update(.003,batch,false);sign.update(.003,batch,false);
      trust.update(.003,batch,false);write.update(.003,batch,false);
   }
   batch=0;
 }
};
using Team=array<Net,3>;
struct Event{
 Public f;array<int,M> action{},reward{};bool arrived=false,score=false;
 Credit credit[4];
};
struct Metrics{
  long n=0,hits=0,stable=0,stable_ok=0,moving=0,moving_ok=0,pair=0,both=0;
  long trials=0,reward=0,longwrong=0;
  void add(const Metrics& a){
    n+=a.n;hits+=a.hits;stable+=a.stable;stable_ok+=a.stable_ok;
    moving+=a.moving;moving_ok+=a.moving_ok;pair+=a.pair;both+=a.both;
    trials+=a.trials;reward+=a.reward;longwrong+=a.longwrong;
  }
};
using Results=array<Metrics,M>;
Results simulate(const World& w,Team& net,Run mode,Monitor* m=nullptr,vector<array<int,M>>* trace=nullptr){
  Features h;Event ring[L]{};Results r{};Cell c[D]{},frozen_cell[D]{};
  Net frozen=net[2];auto initial=frozen.weights();
  int runs[M][D]{},peak[M][D]{};
  bool changed[M][D]{},was_mobile[D]{};
  int step=0;
  for(const auto& e:w.events){
    Event& a=ring[step%L];
    if(a.arrived){
      int y=a.action[0]*a.reward[0];
      for(int j=0;j<(mode==TEST?M:3);j++)assert(y==a.action[j]*a.reward[j]);
      h.learn(a.f,y);
      c[a.f.i].write(y,a.credit[2]);
      if(mode==TEST)frozen_cell[a.f.i].write(y,a.credit[3]);
      for(int j=0;j<3;j++)if(mode!=DEV)net[j].learn(a.credit[j],y,mode==TEST,m);
      if(a.score||mode!=TEST)for(int j=0;j<(mode==TEST?M:3);j++){
        r[j].trials++;r[j].reward+=a.reward[j]>0;
      }
    }
    a=Event{};a.f=e.f;X x=h.read(e.f);a.score=step>=16*D;
    double ablated[4];
    for(int j=0;j<3;j++){
      net[j].predict(x,c[e.f.i],a.credit[j],mode==TEST&&j==2?ablated:nullptr);
      a.action[j]=threshold(a.credit[j].p);
    }
    if(mode==TEST){
      frozen.predict(x,frozen_cell[e.f.i],a.credit[3]);a.action[3]=threshold(a.credit[3].p);
      for(int j=0;j<4;j++)a.action[j+4]=threshold(ablated[j]);
      if(m){
        double u=a.credit[2].alpha;m->alpha+=u;m->predictions++;
        m->minimum=min(m->minimum,u);m->maximum=max(m->maximum,u);
      }
    }
    if(trace)trace->push_back(a.action);
    a.arrived=e.o.sampled;
    if(a.arrived)for(int j=0;j<(mode==TEST?M:3);j++)a.reward[j]=a.action[j]*e.o.observation;
    if(mode==TEST&&a.score){
      int i=e.f.i;auto truth=e.evaluation;was_mobile[i]=truth.mobile;
      for(int j=0;j<M;j++){
        auto& b=r[j];bool ok=a.action[j]==truth.truth;b.n++;b.hits+=ok;
        if(!truth.mobile){
          b.stable++;b.stable_ok+=ok;
          runs[j][i]=ok?0:runs[j][i]+1;peak[j][i]=max(peak[j][i],runs[j][i]);
        }
        if(truth.phase==1&&truth.mobile){
          b.moving++;b.moving_ok+=ok;changed[j][i]=ok;
        }
        if(step/D==T-1&&truth.mobile){b.pair++;b.both+=changed[j][i]&&ok;}
      }
    }
    ++step;
  }
  if(mode==TEST)for(int j=0;j<M;j++)for(int i=0;i<D;i++)
      if(!was_mobile[i]&&peak[j][i]>=4)r[j].longwrong++;
  if(m){
    auto last=net[2].weights();m->worlds++;
    for(int g=0;g<4;g++){
      double s=0;
      for(int j=begin_at[g];j<begin_at[g+1];j++)s+=pow(last[j]-initial[j],2);
      if(s>0)m->changed[g]++;
      m->square[g]+=s;
    }
  }
  return r;
}
using History=array<Results,K>;
struct Selection{
 Team weights={Net(0),Net(1),Net(2)};
 int epoch[3]{},dev_hits[3][3]{};long levels=0,total=0;
 double train_delta[4]{};
};
Selection train(){
  Selection chosen;Team learn=chosen.weights;
  mt19937 random(9191);
  vector<int> ids(48*K);iota(ids.begin(),ids.end(),0);
  for(int epoch=0;epoch<3;epoch++){
    shuffle(ids.begin(),ids.end(),random);long seen=0;
    for(int id:ids){
      auto z=simulate(World(114700+id/K,id%K,false),learn,FIT);
      seen+=z[0].trials;
    }
    if(epoch)assert(seen==chosen.total);
    chosen.total=seen;
    for(auto& n:learn)n.flush();
    long count=0;
    for(int i=114748;i<=114763;i++)for(int e=0;e<K;e++){
      auto z=simulate(World(i,e,false),learn,DEV);count+=z[0].trials;
      for(int j=0;j<3;j++)chosen.dev_hits[j][epoch]+=z[j].reward;
    }
    chosen.levels=count;
    for(int j=0;j<3;j++)if(!epoch||chosen.dev_hits[j][epoch]>chosen.dev_hits[j][chosen.epoch[j]]){
      chosen.epoch[j]=epoch;chosen.weights[j]=learn[j];
    }
  }
  auto start=Net(2).weights(),end=chosen.weights[2].weights();
  for(int g=0;g<4;g++){
    for(int j=begin_at[g];j<begin_at[g+1];j++)chosen.train_delta[g]+=pow(start[j]-end[j],2);
    chosen.train_delta[g]=sqrt(chosen.train_delta[g]);assert(chosen.train_delta[g]>0);
  }
  return chosen;
}
// Gradient of one BCE through five prior plastic writes under fixed parameters.
double finite_check(){
  Net net(2);array<X,6> features;mt19937 rand(6190);
  for(auto& x:features)for(auto& a:x)a=(rand()%2001-1000.)/1000.;
  auto loss=[&](Credit& q){
     Cell c{};
     for(int t=0;t<5;t++){Credit b;net.predict(features[t],c,b);c.write(t%2?-1:1,b);}
     net.predict(features[5],c,q);return -log((1.-q.p)*.5);
  };
  double mx=0,eps=1e-5;Credit t;loss(t);
  for(int j=0;j<240;j++){
    double x=net.at(j);Credit a,b;
    net.at(j)=x+eps;double high=loss(a);
    net.at(j)=x-eps;double low=loss(b);
    net.at(j)=x;
    mx=max(mx,abs((high-low)/(2*eps)-.5*(t.p+1.)*t.d[j]));
  }
  assert(mx<1e-7);return mx;
}
void leak_check(const Team& nets){
  for(int env=0;env<K;env++){
    World original(114892+env,env,true);Team team=nets;
    vector<array<int,M>> a,b,c;
    simulate(original,team,TEST,nullptr,&a);
    for(auto& t:original.events){t.evaluation.truth*=-1;t.evaluation.mobile=!t.evaluation.mobile;}
    team=nets;simulate(original,team,TEST,nullptr,&b);assert(a==b);
    int at=500;while(at<int(a.size())&&!original.events[at].o.sampled)at++;
    assert(at+L<int(a.size()));
    original.events[at].o.observation*=-1;
    team=nets;simulate(original,team,TEST,nullptr,&c);
    assert(equal(a.begin(),a.begin()+at+L,c.begin()));
  }
}
void dump(const Metrics& z){
 cout<<"{\"n\":"<<z.n<<",\"hits\":"<<z.hits<<",\"stable\":"<<z.stable
     <<",\"stable_hits\":"<<z.stable_ok<<",\"changed\":"<<z.moving<<",\"changed_hits\":"<<z.moving_ok
     <<",\"pairs\":"<<z.pair<<",\"both\":"<<z.both<<",\"stable_runs4\":"<<z.longwrong
     <<",\"audit_n\":"<<z.trials<<",\"audit_positive\":"<<z.reward<<"}";
}
void row(const Results& z){
 cout<<"{";for(int j=0;j<M;j++){
   if(j)cout<<",";
   cout<<"\""<<methods[j]<<"\":";dump(z[j]);
 }cout<<"}";
}
template<typename F>void four(const F& v){
  cout<<"[";
  for(int j=0;j<4;j++){if(j)cout<<",";cout<<v[j];}
  cout<<"]";
}
void test(const Team& base,int group){
  History summary{};Results total{};Monitor stats;
  constexpr int Q=8+K;
  array<array<long,Q>,64> delta{},den{};
  for(int i=0;i<64;i++)for(int e=0;e<K;e++){
    World w(114764+64*group+i,e,group);Team team=base;
    long before[4];copy(stats.changed,stats.changed+4,before);
    Results z=simulate(w,team,TEST,&stats);
    // In fully copied environments all four local feature vectors coincide.
    assert(stats.changed[0]-before[0]==(e<4?1:0));
    for(int g=1;g<4;g++)assert(stats.changed[g]-before[g]==1);
    for(int j=0;j<M;j++){
      assert(z[j].n==(T-16)*D&&z[j].pair==6&&z[j].stable==480);
      summary[e][j].add(z[j]);total[j].add(z[j]);
    }
    auto& t=z[2];auto& ref=z[1];
    auto put=[&](int k,long v,long n){delta[i][k]+=v;den[i][k]+=n;};
    put(0,t.hits-ref.hits,t.n);put(1,t.hits-z[0].hits,t.n);
    put(2,t.stable_ok-ref.stable_ok,t.stable);put(3,t.both-ref.both,t.pair);
    put(4,t.moving_ok-ref.moving_ok,t.moving);put(5,t.hits-z[4].hits,t.n);
    put(6,t.hits-z[3].hits,t.n);put(7,t.longwrong-ref.longwrong,t.pair);
    put(8+e,t.hits-ref.hits,t.n);
  }
  assert(stats.worlds==64*K);
  for(int g=0;g<4;g++)assert(stats.changed[g]>0&&stats.updates[g]>0);
  cout<<"{\"overall\":";row(total);
  cout<<",\"environments\":{";
  for(int j=0;j<K;j++){if(j)cout<<",";cout<<"\""<<environments[j]<<"\":";row(summary[j]);}
  cout<<"},\"monitor\":{\"worlds\":"<<stats.worlds<<",\"received\":"<<stats.replies
      <<",\"actions_including_warmup\":"<<stats.predictions<<",\"online_steps\":";
  four(stats.updates);cout<<",\"changed_worlds\":";four(stats.changed);
  for(auto& x:stats.square)x=sqrt(x/stats.worlds);
  cout<<",\"rms_weight_displacement\":";four(stats.square);
  cout<<",\"write_rate_min_mean_max\":["<<stats.minimum<<","<<stats.alpha/stats.predictions<<","<<stats.maximum<<"]}";
  cout<<",\"paired_points\":{";
  const char* names[8]={"four_minus_joint","four_minus_single","stable_minus_joint","both_minus_joint","changed_minus_joint","four_minus_half","four_minus_frozen","longwrong_minus_joint"};
  mt19937 rng(14100+group);
  for(int j=0;j<Q;j++){
    // Preserve the original bootstrap sample order for preregistered comparisons.
    mt19937 extra(32100+group+j);
    vector<double> sums(10000);long d=0,n=0;
    for(int i=0;i<64;i++){d+=delta[i][j];n+=den[i][j];}
    for(double& val:sums){
      long dd=0,nn=0;
      for(int k=0;k<64;k++){int i=((j==6||j==7)?extra():rng())%64;dd+=delta[i][j];nn+=den[i][j];}
      val=100.*dd/nn;
    }
    sort(sums.begin(),sums.end());
    if(j)cout<<",";
    cout<<"\""<<(j<8?names[j]:environments[j-8])<<"\":["<<100.*d/n<<","<<sums[249]<<","<<sums[9749]<<"]";
  }
  cout<<"}}"<<flush;
}
int main(){
  double err=finite_check();auto fit=train();leak_check(fit.weights);
  cout<<setprecision(9)<<"{\"train_observed_per_epoch\":"<<fit.total<<",\"dev_observed\":"<<fit.levels
      <<",\"causal_checks\":6,\"gradient_max_abs_error\":"<<err
      <<",\"modules\":[\"priority\",\"sign\",\"trust\",\"plasticity\"],\"parameter_counts\":[33,133,41,33],\"trained_displacement\":";
  four(fit.train_delta);cout<<",\"dev_selection\":{";
  for(int j=0;j<3;j++){
    if(j)cout<<",";
    cout<<"\""<<methods[j]<<"\":{\"epoch\":"<<fit.epoch[j]+1<<",\"hits\":["
        <<fit.dev_hits[j][0]<<","<<fit.dev_hits[j][1]<<","<<fit.dev_hits[j][2]<<"]}";
  }
  cout<<"},\"test_A\":";test(fit.weights,0);
  cout<<",\"test_B\":";test(fit.weights,1);cout<<"}\n";
}
