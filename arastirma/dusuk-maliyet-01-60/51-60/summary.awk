BEGIN{FS=OFS=",";print "scene,method,budget,n,first_pct,any_hit_pct,first_relay_pct,accepted_correct_pct,opened_pct,next_reward_pct,early_pct,late_pct,distinct"}
NR>1{
 k=$2 OFS $3 OFS $4
 if(!n[k])order[++m]=k
 n[k]++
 for(j=5;j<=13;j++)s[k,j]+=$j
 if($5>$6||$8>$6||$8>$9||$13>16)bad++
}
END{
 if(m!=192||bad)exit 2
 for(i=1;i<=m;i++){
  k=order[i];v=n[k];if(v!=256)exit 3
  printf "%s,%d",k,v
  for(j=5;j<=13;j++)printf ",%.6f",s[k,j]/v/(j==13?1:j==11?.16:j==12?.32:1.28)
  print ""
 }
}
