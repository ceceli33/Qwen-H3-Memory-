BEGIN{ FS=OFS=","; print "set","scene","arm","worlds","pre","hit","delay","before","live320","reward","save","cold320","return64","return192","loss64","live1856","save1856","cold1856","old","bytes","cpu_us" }
$1=="seed"{next}
{
 if(NF!=21)exit 2
 k=($1<700000?1:2) FS $3 FS $2
 if(!cnt[k]++)order[++len]=k
 for(i=5;i<=21;i++)s[k,i]+=$i
}
END{
 if(len!=30)exit 3
 for(j=1;j<=len;j++){
  k=order[j];if(cnt[k]!=96)exit 4
  printf "%s,%d",k,cnt[k]
  for(i=5;i<=21;i++){
   f=(i==8||i==9||i==12||i==13||i==14||i==15||i==16||i==18||i==19)?100/32:(i==10?1/320:1)
   count=i==5||i==6||i==11||i==17
   printf ",%s",(k~/COUNTER/&&(count||i==7||i==19))?"":sprintf("%.5f",s[k,i]*f/(count?1:cnt[k]))
  }
  print ""
 }
}
