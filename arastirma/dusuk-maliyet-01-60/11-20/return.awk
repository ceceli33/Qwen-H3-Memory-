BEGIN{FS=OFS=",";print "scene,arm,n,reward,early,late,gap,cycle,qkeep,both,anyreturn,delay_if_seen,probes,changes,earlychanges,gapchanges,reverse"}
FNR>1{
 k=$2 OFS $3;if(!n[k])ord[++m]=k
 n[k]++;for(i=4;i<=19;i++)if(i!=14||$i>=0){s[k,i]+=$i;d[k,i]++}
}
END{
 for(j=1;j<=m;j++){
  k=ord[j];printf "%s,%d",k,n[k];
  for(i=4;i<=19;i++)if(i<8||i>=10){
   cnt=(i>=10&&i<=13)||i==19
   if(!d[k,i]||(cnt&&s[k,i]<0))printf ","
   else if(cnt)printf ",%d",s[k,i]
   else printf ",%.5f",s[k,i]/d[k,i]
  }
  print ""
 }
}
