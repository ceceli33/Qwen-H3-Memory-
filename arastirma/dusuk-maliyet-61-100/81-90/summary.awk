BEGIN{FS=OFS=",";print "size,scene,arm,phase,marked,worlds,acc,work,early,late,search,duel,focus,wakes_per_group,restores_per_group,chosen_pair,chosen_peer,early_work"}
NR>1{
 k=$2 OFS $3 OFS $4 OFS $5 OFS $6
 if(NF!=21||$8!=$7*($5==0?128:$5==1?768:512)||$7!=($6?$2/4:3*$2/4)||$9>$8||$10+$11+$21>$8||$16>$17||$17>$8||$14>$7*128||$15>$7*128||$18>$7*128)bad++
 if(!n[k])ord[++m]=k;n[k]++
 for(i=7;i<=21;i++)s[k,i]+=$i
 a=$1 OFS $2 OFS $3 OFS $5
 if($4=="learn")cost[a]+=$10+$11
 if($4=="yoked")cost[a]-=$10+$11
}
END{
 for(a in cost)if(cost[a])bad++
 if(bad||m!=1092)exit 2
 for(i=1;i<=m;i++){k=ord[i];if(n[k]!=48)exit 3
 v=100/s[k,8];u=1/s[k,7];b=100*u/128
 print k,n[k],v*s[k,9],v*(s[k,10]+s[k,11]+s[k,21]),b*s[k,14],b*s[k,15],v*s[k,10],v*s[k,11],v*s[k,21],u*s[k,12],u*s[k,13],v*s[k,16],v*s[k,17],b*s[k,18]
 }}
