BEGIN{FS=OFS=",";print "case,comparison,n,mean_pp,low95,high95"}
function add(k,d){if(!n[k])keys[++count]=k;n[k]++;s[k]+=d;q[k]+=d*d}
$4==1{
 if($3=="LOCAL"){x=$9;u=$13;add($2 OFS "mute",($13-$14)/10.24)}
 else{add($2 OFS "exact_minus_" $3,100*(x-$9));add($2 OFS "tail_minus_" $3,(u-$13)/10.24)}
}
END{for(i=1;i<=count;i++){
 k=keys[i];if(n[k]!=192)exit 1
 a=s[k]/n[k];v=(q[k]-a*s[k])/(n[k]-1)/n[k];b=1.96*sqrt(v>0?v:0)
 print k,n[k],a,a-b,a+b
}}
