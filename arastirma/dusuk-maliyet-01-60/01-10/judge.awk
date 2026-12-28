BEGIN{ FS=OFS=","; print "set","scene","arm","worlds","reward","early","late","gap","learn","sleep","cycle","qkeep","woke","anyreturn","pair","delay_if_seen","both","active" }
$1=="seed"{next}
{
 if(NF!=17)exit 2
 k=($1<700000?1:2) FS $2 FS $3
 if(!cnt[k]++)order[++len]=k
 for(i=4;i<=17;i++)if($i>=0){s[k,i]+=$i;v[k,i]++}
}
END{
 if(len!=100)exit 3
 for(j=1;j<=len;j++){
  k=order[j];if(cnt[k]!=96)exit 4
  printf "%s,%d",k,cnt[k]
  for(i=4;i<=17;i++)printf ",%s",v[k,i]?sprintf("%.5f",i<=7||i==15||i==17?s[k,i]/v[k,i]:s[k,i]):""
  print ""
 }
}
