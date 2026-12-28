BEGIN{FS=OFS=",";print "n,scene,arm,phase,worlds,accuracy,marked_acc,fresh_acc,early_acc,key_exact,eval_pct,probe_pct,quiet_pct,post_pct,alarm_count,restores,installs,right_same,right_other,wrong,first_diag,first_key"}
NR>1{
 k=$2 OFS $3 OFS $4 OFS $5
 if(NF!=26||$26>$25||$25>$2/4||$6!=256*$2||$7>16*$6||$8>$6/4||$9>16*$8||$10>4*$6||$11!=16*$2||$12>16*$11||$13>$6/4||$14>$6||$16>$6||$17>$16||$18>$19||$19!=$20+$21+$22||$23>$6)bad++
 if(!n[k])ord[++m]=k;n[k]++
 for(i=6;i<=26;i++)s[k,i]+=$i
 if($4=="full")for(i=6;i<=26;i++)ref[$5,i]=$i
 if($4~/^(ready|scan|poll|feed|auto)$/)for(i=6;i<=26;i++)if(i!=14&&i!=23&&ref[$5,i]!=$i)bad++
}
END{
 if(bad||m!=1188)exit 2
 for(i=1;i<=m;i++){k=ord[i];if(n[k]!=24)exit 3
 v=100/s[k,6];f=s[k,8]>0?6.25*s[k,9]/s[k,8]:-1
 print k,n[k],v*s[k,7]/16,v*s[k,10]/4,f,6.25*s[k,12]/s[k,11],4*v*s[k,13],v*s[k,14],v*s[k,15],v*s[k,23],v*s[k,16],s[k,17],s[k,18],s[k,19],s[k,20],s[k,21],s[k,22],s[k,25],s[k,26]
 }}
