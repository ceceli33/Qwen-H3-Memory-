BEGIN{FS=OFS=",";print "scene,first_both_minus,n,mean_pp,low95,high95"}
NR>1&&$4==2{
 if($3=="random")pos=0
 value[$3]=$5;names[++pos]=$3
 if($3=="reopen"){
 for(i=1;i<=pos;i++){a=names[i];if(a=="both")continue
 k=$2 OFS a;if(!n[k])order[++m]=k
 d=(value["both"]-value[a])/1.28
 n[k]++;s[k]+=d;v[k]+=d*d}
 }}
END{if(m!=56)exit 2
 for(i=1;i<=m;i++){k=order[i];if(n[k]!=256)exit 3
 x=s[k]/n[k];q=(v[k]-s[k]*x)/(n[k]-1)/n[k];h=1.96*sqrt(q>0?q:0)
 print k,n[k],x,x-h,x+h}}
