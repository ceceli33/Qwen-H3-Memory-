BEGIN{FS=OFS=",";print "scene,arm,n,reward,early,post,opp,changes,opp128,change128,gapchange,cycle,qkeep,both,anylive,reverse,delay_if_seen,explore,instant,help,harm,allowed,oldchanges,horizon,learned,permit128_pct"}
FNR>1{
 k=$2 OFS $3;if(!n[k])o[++m]=k
 if($8>$7||$10>$9||$20-$21!=$19||$20+$21>$8)exit 9
 n[k]++;for(i=4;i<=25;i++)if(i!=17||$i>=0){v[k,i]+=$i;d[k,i]++}
}
END{
 for(z=1;z<=m;z++){
  k=o[z];printf "%s,%d",k,n[k];
  for(i=4;i<=25;i++)printf ",%.7f",!d[k,i]?-1:(i>=12&&i<=16)||i==25?v[k,i]:v[k,i]/d[k,i]
  printf ",%.5f\n",v[k,9]?v[k,10]*100/v[k,9]:-1
 }
}
