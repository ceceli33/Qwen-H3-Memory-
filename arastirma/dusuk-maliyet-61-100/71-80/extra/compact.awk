BEGIN{FS=OFS=",";print "scene,n,tiny_pp,protected_pp,wake_pp,awoke_pct,expanded_pct,mean_payload_B,wake_minus_protected_pp,low95,high95,checked"}
FILENAME!=ARGV[3]&&FNR>1&&$3=="frozen"{ref[$1,$2]+=$11-$12;next}
FILENAME==ARGV[3]&&FNR>1{
 k=$2;if(!n[k])ord[++m]=k
 if(ref[$1,k]!=$7||$9!=12288||$11<0||$11>1536||NF!=11)bad++
 n[k]++;t[k]+=$7;p[k]+=$8;w[k]+=$10;awake[k]+=($11<1536);time[k]+=1536-$11
 mem[k]+=$5+$3*(1536-$11)/1536;tests[k]+=$6
 d=100*($10-$8)/$9;z[k]+=d*d
}
END{if(bad||m!=7)exit 2;for(i=1;i<=m;i++){k=ord[i];v=n[k];if(v!=256)exit 3
 a=100/(v*12288);x=a*(w[k]-p[k]);g=(z[k]-v*x*x)/(v-1)/v;h=1.96*sqrt(g>0?g:0)
 print k,v,t[k]*a,p[k]*a,w[k]*a,100*awake[k]/v,100*time[k]/(1536*v),mem[k]/v,x,x-h,x+h,tests[k]}}
