BEGIN{FS=OFS=",";print "scene,arm,phase,n,correct,tail_pct,muted_pct,cut_pp,early_pct,reward_pct,delay,wrong_steps,remote_steps,opened_roots,scanned_steps,pair_blocks,all_three,ever_opened,recalled,mean_n"}
NR>1{
 key=$1 SUBSEP $2 SUBSEP $3;k=$2 OFS $3 OFS $4
 if(!n[k])o[++m]=k
 n[k]++;if($16>0)op[k]++
 for(i=5;i<=23;i++)s[k,i]+=$i
 if($4==0){any=0;ok=1;ex=0}
 ex+=$20;any=any||$16>0;ok=ok&&$8
 if($4==2){if(ex!=1229)exit 2;total[$2,$3]+=ok;ever[$2,$3]+=any}
}
END{if(m!=210)exit 3
 for(i=1;i<=m;i++){
 k=o[i];split(k,p,",");v=n[k];if(v!=192)exit 4
 print k,v,s[k,8],s[k,14]/v/10.24,s[k,21]/v/10.24,(s[k,14]-s[k,21])/v/10.24,s[k,13]/v/5.12,100*s[k,12]/s[k,5],s[k,15]/v,s[k,10]/v,s[k,11]/v,op[k]+0,s[k,18]/v,s[k,19]/v,total[p[1],p[2]],ever[p[1],p[2]],s[k,17]/v,s[k,5]/v
 }}
