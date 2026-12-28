BEGIN{FS=OFS=",";print "arm,n,mean_requests_per_block,mean_unique_per_block,peak,mean_all,covered_all_120,met,mean_first_capped,mean_unique_at_first_if_met,ever_live,mean_live_capped,final"}
NR>1{k=$2;n[k]++;for(i=3;i<=13;i++)s[k,i]+=$i
 if($6>peak[k])peak[k]=$6
 if($7==120)all[k]++}
END{for(k in n){v=n[k];if(v!=192)exit 1
 print k,v,s[k,4]/s[k,3],s[k,5]/v,peak[k],s[k,7]/v,all[k]+0,s[k,8],s[k,9]/v,(s[k,8]?s[k,10]/s[k,8]:"NA"),s[k,11],s[k,12]/v,s[k,13]}}
