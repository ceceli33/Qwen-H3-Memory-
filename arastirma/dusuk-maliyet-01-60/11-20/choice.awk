BEGIN{FS=OFS=","; print "scene,arm,n,offered,taken,changed,allrare,first_n,first_mean,penalty,final,everpair,wrong,any,reward,early,expwins,restwins,test,focus"}
NR>1{
 k=$2 OFS $3
 if($4!=102||$5!=$6+$7||$16!=$18+$19)exit 11
 if(!n[k])ord[++m]=k
 n[k]++; if($10)first[k]++
 for(i=5;i<=21;i++)s[k,i]+=$i
}
END{if(m!=66)exit 2;for(j=1;j<=m;j++){
 k=ord[j];v=n[k];if(v!=192)exit 3
 print k,v,s[k,5]/v,s[k,6]/v,s[k,8]/v,s[k,9]/v,first[k]+0,first[k]?s[k,10]/first[k]:-1,s[k,11]/v,s[k,12],s[k,13],s[k,14],s[k,15],s[k,16]/v/10.24,s[k,17]/v/1.28,s[k,18]/v,s[k,19]/v,s[k,20]<0?-1:s[k,20]/v/.32,s[k,21]
}}
