/* Used only with Bridge's local endpoint. Reuse complete clone mask.
   Until the first disagreement, an exact twin can make all hypotheses tie.
   Give priority to an endpoint which actually diverges on the chosen input. */
static inline void compare_train(Check40 *s,BWord x,int y){
    int id=b_link(s);
    if(id&&rival40(s)&&s->plane[8]==0){
        int a=b_abs(id)-1,left=a/64,right=a%64;
        BWord now=x^(0ull-(BWord)bit40(x,right));
        BWord diff=read40(s->plane+2)&(now^read40(s->plane));
        if(diff){
            int j=4;while(!bit40(diff,j))j++;
            int sign=bit40(read40(s->plane),j)?-1:1;
            s->plane[4]=(unsigned)(256+(id<0?-1:1)*sign*(1+64*left+j));
            s->plane[8]=64;
        }
    }
    train40(s,x,y);
}
