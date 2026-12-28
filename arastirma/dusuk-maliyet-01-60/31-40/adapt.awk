BEGIN{FS=OFS=",";print "scene,arm,reward,open,net,wrong,first32,fast_rate,low_rate,bytes,ns,both_minus_net,low95,high95"}
NR>1{
 k=$2 OFS $3;if(!n[k])o[++m]=k
 n[k]++;for(j=4;j<=13;j++)sum[k,j]+=$j
 net[$1,$3]+=$6/4;pk[$1]=1
}
END{if(m!=32)exit 2
 for(i=1;i<=m;i++){
  k=o[i];if(n[k]!=192)exit 3;split(k,f,",");name=f[2]
  printf "%s",k
  for(j=4;j<=13;j++)if(j!=9){printf ",%.6f",sum[k,j]/n[k];all[name,j]+=sum[k,j]/(n[k]*4)}
  print ",,,"
 }
 for(i=1;i<=8;i++){
  split(o[i],f,",");a=f[2];avg=0;s=0;z=0
  for(x in pk){d=net[x,"both"]-net[x,a];avg+=d;s+=d*d;z++}
  if(z!=192)exit 4
  avg/=z;v=(s-z*avg*avg)/(z-1)/z;h=1.96*sqrt(v>0?v:0)
  print "mean",a,all[a,4],all[a,5],all[a,6],"","",all[a,10],all[a,11],all[a,12],all[a,13],avg,avg-h,avg+h
 }
}
