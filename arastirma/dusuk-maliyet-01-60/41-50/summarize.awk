BEGIN{FS=OFS=",";print "case,mode,phase,n,exact,all3,any_life,any_phase,first,early_pct,tail_pct,cut_pp,whole_pct,old2,a_final,probes,checks,votes,active,wrong_snap"}
NR==1{next}
{
 k=$2 OFS $3 OFS $4;g=$2 OFS $3
 if(!n[k])order[++m]=k
 n[k]++
 if($4==0){ok=1;ever=0}
 ok=ok&&$9;ever=ever||$11
 if($4==2){all[g]+=ok;any[g]+=ever}
 for(j=5;j<=22;j++)s[k,j]+=$j
 if($3=="LOCAL"){ref[$4]=$0;sub(",LOCAL,",",EVENT,",ref[$4])}
 if($3=="EVENT"&&ref[$4]!=$0)bad++
}
END{
 if(m!=216||bad)exit 3
 for(i=1;i<=m;i++){
  k=order[i];v=n[k];if(v!=192)exit 4
  split(k,a,",");g=a[1] OFS a[2]
  print k,v,s[k,9],all[g],any[g],s[k,11],s[k,10]/v,s[k,15]/v/5.12,s[k,13]/v/10.24,(s[k,13]-s[k,14])/v/10.24,s[k,12]*100/s[k,5],s[k,21],s[k,22],s[k,17]/v,s[k,18]/v,s[k,19]/v,s[k,8]/v,s[k,16]/v
 }
}
