/* CLOCK implementation. Include gate.h first. No external functions. */
#ifndef QHM_FC
#define QHM_FC
static inline unsigned fc_word(const Gate *g){
 const Fast *f=&g->f;
 return ((unsigned)f->hi<<16)|((!f->transient||g->credit>=6)?f->lo:0u);
}
static inline int fc_choose(unsigned word,unsigned a,unsigned b,unsigned tie,int ex,int draw){
 unsigned left=(word>>a)&65537u,right=(word>>b)&65537u;
 return ex?draw:right+tie>left;
}
static inline unsigned fc_expand(unsigned x){
 static const unsigned d[16]={
 0,1,0x100,0x101,0x10000,0x10001,0x10100,0x10101,
 0x1000000,0x1000001,0x1000100,0x1000101,
 0x1010000,0x1010001,0x1010100,0x1010101};
 return d[x];
}
static inline unsigned fc_sign(const Fast *f,unsigned j){
 static const U a[6]={0,0,0,1,1,2},b[6]={1,2,3,2,3,3};
 return j<4?f->plane[j]:~(f->plane[a[j-4]]^f->plane[b[j-4]]);
}
static inline int fc_nibble(unsigned x){
 return (int)((0x4332322132212110ull>>((x&15u)*4u))&15u);
}
static inline int fc_pop8(unsigned x){
 return fc_nibble(x)+fc_nibble(x>>4);
}
static inline int fc_part8(unsigned x,unsigned y,unsigned mask){
 int n=fc_pop8(mask);
 if(n<2)return 0;
 int a=fc_pop8(x&mask),b=fc_pop8(y&mask),c=fc_pop8(x&y&mask);
 int t=4*(n*c-a*b);
 return (t+(t<0?-n/2:n/2))/n;
}
/* Compute both centered sums from the same four counts. */
static inline int fc_part(unsigned x,unsigned y,unsigned mask,int *mass){
 int n=(int)pop(mask);
 if(n<2)return 0;
 int a=(int)pop(x&mask),b=(int)pop(y&mask),c=(int)pop(x&y&mask);
 int t=4*(n*c-a*b);
 *mass+=(4*a*(n-a)+n/2)/n;
 return (t+(t<0?-n/2:n/2))/n;
}
static inline void fc_adjust(Fast *f,unsigned j,unsigned x){
 unsigned y=f->plane[4],bit=1u<<j;
 int m,mass,w=f->link[j];
 if(w&&f->primary!=j+1){
  mass=0;
  if(f->primary){
   unsigned p=fc_sign(f,f->primary-1u);
   m=fc_part(x,y,p,&mass);
   m+=fc_part(x,y,~p,&mass);
  }else m=fc_part(x,y,~0u,&mass);
 }else{
  m=32-2*(int)pop(x^y);mass=32;
 }
 int v=clip((int)f->trace[j]*(256-mass)/256+m,124);
 f->trace[j]=(I)v;
 if(!w&&absq(v)>=56)f->link[j]=(I)(w=v>0?1:-1);
 if(!w)return;
 if(f->asleep&bit){
  if(v*w>=42)f->asleep&=~bit;
  else if(v*w<=-64){f->link[j]=(I)-w;f->asleep&=~bit;}
 }else if(v*w<26)f->asleep|=(unsigned short)bit;
}
/* Append 1..8 pending observations. Saving a partial burst makes a
   standard Gate snapshot. fc_online can resume it at any alignment. */
static inline void fc_append(Fast *f,unsigned xx,unsigned yy,unsigned n){
 unsigned mask=(1u<<n)-1u;
 for(int k=0;k<4;k++)f->plane[k]=(f->plane[k]<<n)|((xx>>(8*k))&mask);
 f->plane[4]=(f->plane[4]<<n)|(yy&mask);
 f->n+=(U)n;
}
static inline void fc_drain(Gate *g){
 Fast *f=&g->f;
 unsigned id=f->transient,mask=f->lo,yy=f->plane[4];
 if(id){
  unsigned j=id-1u,x=fc_sign(f,j);
  int gain;
  if(f->primary&&f->primary!=id){
   unsigned p=fc_sign(f,f->primary-1u)&255u;
   gain=fc_part8(x,yy,p)+fc_part8(x,yy,p^255u);
  }else gain=fc_part8(x,yy,255u);
  if(mask!=route((int)j,1))gain=-gain;
  g->credit=(I)(3*g->credit/4+gain);
 }

 if(f->n<32)return;
 f->n=0;
 for(unsigned j=0;j<10;j++)fc_adjust(f,j,fc_sign(f,j));
 compile_rank(f,1);
 if(id!=f->transient||mask!=f->lo)g->credit=0;
}
static inline void fc_finish8(Gate *g,unsigned xx,unsigned yy){
 fc_append(&g->f,xx,yy,8);
 fc_drain(g);
}
static inline void fc_online(Gate *g,unsigned chosen,int y){
 Fast *f=&g->f;
 for(unsigned i=0;i<4;i++)f->plane[i]=(f->plane[i]<<1)|((chosen>>i)&1u);
 f->plane[4]=(f->plane[4]<<1)|(y>0);
 if(!(++f->n&7))fc_drain(g);
}
#endif
