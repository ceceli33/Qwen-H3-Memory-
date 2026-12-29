// QHM 113. Only synthetic inputs; a learner never receives the hidden state.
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
const char* methods[M]={"single","separate","joint","single_frozen","separate_frozen","majority","weighted","hold"};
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
  void backward(const double* x,const Tape& t,double d,double* dx=nullptr){
    grad[O+H]+=d;
    for(int i=0;i<H;i++){
      grad[O+i]+=d*t.h[i];int k=i*(I+1);
      double u=d*w[O+i]*(1-t.h[i]*t.h[i]);
      grad[k+I]+=u;
      for(int j=0;j<I;j++){grad[k+j]+=u*x[j];if(dx)dx[j]+=u*w[k+j];}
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
using Verifier=Layer<6,6>;
using Judge=Layer<36,5>;
static_assert(Single::W==241&&Verifier::W+Judge::W==240);
struct Model{
  Single body;Verifier sub;Judge judge;int mode=0,batch=0;
  Model(int k=0):mode(k){
    mt19937 rng(7100);
    body.init(rng);sub.init(rng);judge.init(rng);
  }
  double apply(const X& x,int y=0,bool online=false){
    double p;
    if(!mode){
      Single::Tape t;p=body.run(x.data(),t);
      if(y)body.backward(x.data(),t,.5*(p-y));
    }else{
      Verifier::Tape a[4];Judge::Tape t;double z[36];
      copy(x.begin(),x.end(),z);
      for(int j=0;j<4;j++){
        z[28+j]=sub.run(&x[j*6],a[j]);z[32+j]=z[28+j]*x[j*6];
      }
      p=judge.run(z,t);
      if(y){
        double delta[36]{};judge.backward(z,t,.5*(p-y),mode==2?delta:nullptr);
        for(int j=0;j<4;j++){
          double h=z[28+j],v=x[j*6];
          // Separate control optimizes an observable source-correctness target.
          double d=mode==1?.125*(h-v*y):.5*(1-h*h)*(delta[28+j]+v*delta[32+j]);
          sub.backward(&x[j*6],a[j],d);
        }
      }
    }
    if(y&&++batch==(online?1:64)){
      double rate=online?.012:.003;
      if(mode){sub.update(rate,batch,online);judge.update(rate,batch,online);}
      else body.update(rate,batch,online);
      batch=0;
    }
    return p;
  }
};
struct Training{X x;int y;};
struct Event{X x;Public f;array<int,M> action;array<int,M> reward;bool arrived=false,score=false;};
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
using Team=array<Model,3>;
// Hidden labels exist only in the scoring branch. A pending reward stays in
// the simulator until the 3-step delay expires.
Results simulate(const World& w,const Team* trained,vector<Training>* training,vector<array<int,M>>* trace=nullptr){
  Features h;Event ring[L]{};Results r{};
  Team online,frozen;
  if(trained)online=frozen=*trained;
  int runs[M][D]{},peak[M][D]{};
  bool changed[M][D]{},was_mobile[D]{};
  int step=0;
  for(auto& e:w.events){
    Event& a=ring[step%L];
    if(a.arrived){
      int y=a.action[0]*a.reward[0];
      for(int m=0;m<M;m++)assert(y==a.action[m]*a.reward[m]);
      h.learn(a.f,y);
      if(training)training->push_back({a.x,y});
      if(trained){
        for(auto& net:online)net.apply(a.x,y,true);
        if(a.score)for(int m=0;m<M;m++){r[m].trials++;r[m].reward+=a.reward[m]>0;}
      }
    }
    a.f=e.f;a.x=h.read(e.f);a.score=step>=16*D;
    if(trained){
      for(int j=0;j<3;j++)a.action[j]=threshold(online[j].apply(a.x));
      for(int j=0;j<2;j++){
        // Predict-only call uses no mutable training state.
        Model& ff=frozen[j];
        a.action[3+j]=threshold(ff.apply(a.x));
      }
      double sum=0,weighted=0;
      for(int j=0;j<4;j++){
        sum+=e.f.v[j];weighted+=e.f.v[j]*a.x[6*j+1];
      }
      a.action[5]=threshold(sum);a.action[6]=threshold(weighted);a.action[7]=1;
    }else a.action.fill(1);
    if(trace)trace->push_back(a.action);
    a.arrived=e.o.sampled;
    if(a.arrived)for(int m=0;m<M;m++)a.reward[m]=a.action[m]*e.o.observation;
    if(trained&&a.score){
      int i=e.f.i;auto truth=e.evaluation;was_mobile[i]=truth.mobile;
      for(int j=0;j<M;j++){
        auto& b=r[j];bool ok=a.action[j]==truth.truth;b.n++;b.hits+=ok;
        if(!truth.mobile){
          b.stable++;b.stable_ok+=ok;
          runs[j][i]=ok?0:runs[j][i]+1;peak[j][i]=max(peak[j][i],runs[j][i]);
        }
        if(truth.phase==1&&truth.mobile){
          b.moving++;b.moving_ok+=ok;
          if(truth.mobile)changed[j][i]=ok;
        }
        if(step/D==T-1&&truth.mobile){b.pair++;b.both+=changed[j][i]&&ok;}
      }
    }
    ++step;
  }
  if(trained)for(int j=0;j<M;j++)for(int i=0;i<D;i++)
      if(!was_mobile[i]&&peak[j][i]>=4)r[j].longwrong++;
  return r;
}
using History=array<Results,K>;
struct Selection{
 Team weights={Model(0),Model(1),Model(2)};
 int epoch[3]{},dev_hits[3][3]{};int levels=0,total=0;
};
Selection train(){
  vector<Training> train,dev;
  for(int k=113700;k<=113763;k++)for(int env=0;env<K;env++)
    simulate(World(k,env,false),nullptr,k<113748?&train:&dev);
  Selection chosen;chosen.levels=dev.size();chosen.total=train.size();
  Team learn=chosen.weights;mt19937 random(9191);
  for(int epoch=0;epoch<3;epoch++){
    shuffle(train.begin(),train.end(),random);
    for(size_t i=0;i<train.size()/64*64;i++)
      for(auto& net:learn)net.apply(train[i].x,train[i].y);
    for(int j=0;j<3;j++){
      assert(!learn[j].batch);
      int hits=0;for(auto& q:dev)hits+=threshold(learn[j].apply(q.x))==q.y;
      chosen.dev_hits[j][epoch]=hits;
      if(!epoch||hits>chosen.dev_hits[j][chosen.epoch[j]]){
        chosen.epoch[j]=epoch;chosen.weights[j]=learn[j];
      }
    }
  }
  return chosen;
}
void leak_check(const Team& nets){
  for(int env=0;env<K;env++){
    // Dedicated seeds for causal checks, excluded from both tests.
    World original(113892+env,env,true);
    vector<array<int,M>> a,b,c;
    simulate(original,&nets,nullptr,&a);
    for(auto& t:original.events){t.evaluation.truth*=-1;t.evaluation.mobile=!t.evaluation.mobile;}
    simulate(original,&nets,nullptr,&b);
    assert(a==b);
    int at=500;while(!original.events[at].o.sampled)at++;
    assert(at+L<int(a.size()));
    original.events[at].o.observation*=-1;
    simulate(original,&nets,nullptr,&c);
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
void test(const Team& team,int group){
  History summary{};Results total{};
  array<array<int,64>,K+1> delta{};
  array<array<int,64>,4> secondary{};
  for(int i=0;i<64;i++)for(int e=0;e<K;e++){
    World w(113764+64*group+i,e,group);
    Results z=simulate(w,&team,nullptr);
    for(int m=0;m<M;m++){
      assert(z[m].n==(T-16)*D&&z[m].pair==6&&z[m].stable==480);
      summary[e][m].add(z[m]);total[m].add(z[m]);
    }
    delta[e][i]=z[1].hits-z[0].hits;delta[K][i]+=delta[e][i];
    secondary[0][i]+=z[2].hits-z[0].hits;
    secondary[1][i]+=z[1].hits-z[4].hits;
    secondary[2][i]+=z[1].stable_ok-z[0].stable_ok;
    secondary[3][i]+=z[1].both-z[0].both;
  }
  cout<<"{\"overall\":";row(total);
  cout<<",\"environments\":{";
  for(int j=0;j<K;j++){if(j)cout<<",";cout<<"\""<<environments[j]<<"\":";row(summary[j]);}
  cout<<"},\"paired_points\":{";
  mt19937 random(7850+group);
  for(int j=0;j<=K;j++){
    int denominator=64*960*(j==K?K:1);
    vector<int> sums(10000);
    for(int& z:sums)for(int rep=0;rep<64;rep++)z+=delta[j][random()%64];
    sort(sums.begin(),sums.end());
    if(j)cout<<",";
    cout<<"\""<<(j==K?"overall":environments[j])<<"\":["
        <<100.*accumulate(delta[j].begin(),delta[j].end(),0)/denominator<<","
        <<100.*sums[249]/denominator<<","<<100.*sums[9749]/denominator<<"]";
  }
  cout<<"},\"exploratory_paired_points\":{";
  const char* names[4]={"joint_minus_single","separate_minus_separate_frozen","stable_separate_minus_single","both_separate_minus_single"};
  for(int j=0;j<4;j++){
    int den=64*K*(j==3?6:(j==2?480:960));
    vector<int> sums(10000);
    for(int& z:sums)for(int rep=0;rep<64;rep++)z+=secondary[j][random()%64];
    sort(sums.begin(),sums.end());
    if(j)cout<<",";
    cout<<"\""<<names[j]<<"\":["<<100.*accumulate(secondary[j].begin(),secondary[j].end(),0)/den
        <<","<<100.*sums[249]/den<<","<<100.*sums[9749]/den<<"]";
  }
  cout<<"}}";
}
int main(){
  Selection fit=train();leak_check(fit.weights);
  cout<<setprecision(8)<<"{\"train_observed\":"<<fit.total<<",\"dev_observed\":"<<fit.levels
      <<",\"causal_checks\":6,\"dev_selection\":{";
  for(int j=0;j<3;j++){
    if(j)cout<<",";
    cout<<"\""<<methods[j]<<"\":{\"epoch\":"<<fit.epoch[j]+1<<",\"hits\":["
        <<fit.dev_hits[j][0]<<","<<fit.dev_hits[j][1]<<","<<fit.dev_hits[j][2]<<"]}";
  }
  cout<<"},\"test_A\":";test(fit.weights,0);
  cout<<",\"test_B\":";test(fit.weights,1);cout<<"}\n";
}
