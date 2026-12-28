BEGIN{FS=OFS=",";print "scene,arm,n,recall,waste,first,hit,used,accuracy,self,gain_pp,calls,shadow_first,shadow_acc,early,late,fast_rounds,known,distinct,lifetime_calls,positive,shadow_hit"}
function pct(v,d){return d>0?100*v/d:-1}
NR>1{
 k=$2 OFS $3
 if(!n[k])order[++m]=k
 n[k]++
 if($7>$8||$8>$5||$9>$8||$5+$6!=$12/2||$4<$18+$19||$10>65536||$11>65536||$12>512||$14>$5||$21>3840||$22>15||$23>1536||$16>$18||$17>$19||$5>$4||$6>256-$4||$11<0)bad++
 s[k,4]+=pct($5,$4);s[k,5]+=pct($6,256-$4);s[k,6]+=pct($7,$4);s[k,7]+=pct($8,$4);s[k,8]+=pct($9,$4)
 s[k,9]+=pct($10,65536);s[k,10]+=pct($11,65536);s[k,11]+=pct($10-$11,65536)
 s[k,12]+=$12;s[k,13]+=pct($13,$4);s[k,14]+=pct($15,65536);s[k,15]+=pct($16,$18);s[k,16]+=pct($17,$19)
 s[k,17]+=$20;s[k,18]+=$21/256;s[k,19]+=$22;s[k,20]+=$23;s[k,21]+=$24;s[k,22]+=pct($14,$4)
}
END{if(bad||m!=88)exit 2
 for(i=1;i<=m;i++){k=order[i];if(n[k]!=256)exit 3
 printf "%s,%d",k,n[k];for(j=4;j<=22;j++)printf ",%.6f",s[k,j]/n[k];print ""}}
