BEGIN{FS=OFS=",";print "scene,arm,n,acc,work,marked_acc,individual_minus_arm_pp,lo95,hi95"}
NR>1{
 k=$2 OFS $3;if(!n[k])ord[++m]=k
 acc=100*$5/$4;if($3=="individual")base=acc
 d=base-acc;n[k]++;s[k]+=acc;w[k]+=100*$6/$4;t[k]+=100*$8/$7
 x[k]+=d;q[k]+=d*d
}
END{if(m!=35)exit 2;for(i=1;i<=m;i++){
 k=ord[i];v=n[k];if(v!=64)exit 3;h=x[k]/v;g=(q[k]-h*x[k])/(v-1)/v;a=1.96*sqrt(g>0?g:0)
 print k,v,s[k]/v,w[k]/v,t[k]/v,h,h-a,h+a}}
