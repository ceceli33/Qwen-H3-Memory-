BEGIN{FS=OFS=",";print "scene,comparison,n,mean_delta,lower95,upper95,positive,negative"}
function add(id,v){if(!n[id])o[++m]=id;n[id]++;s[id]+=v;s2[id]+=v*v;pos[id]+=v>0;neg[id]+=v<0}
FNR==1{f++;next}
f==1{
 k=$1","$2
 if($3=="RANDOM"){fin[k]=$12;early[k]=$17;wins[k]=$16;ev[k]=$6;sp[k]=$18}
 if($3=="ACTIVE"){
    if(!(k in fin))exit 3
    add($2",final_active_random_pp",100*($12-fin[k]))
    add($2",early_active_random_pp",($17-early[k])/1.28)
    add($2",reward_active_random_pp",($16-wins[k])/10.24)
    add($2",informative_count",$6-ev[k])
    add($2",explore_wins",$18-sp[k])
 }
}
f==2{
 k=$1","$2
 a[k,$3]=$5
 if($3=="rankkeep"){
  for(i=1;i<=5;i++){
    split("keep pack off rankkeep dense",z," ")
    add($2",early_fast_"z[i]"_pp",a[k,"fast"]-a[k,z[i]])
  }
 }
}
f==3{
 if(($4-a[$1","$2,"fast"])^2>1e-10)exit 4
 add($2",erased_n_per_world",$3)
 add($2",early_fast_deleted_pp",$6)
 add($2",post_fast_deleted_pp",$7)
 add($2",actiondiff_count",$8)
}
END{
 if(m!=123)exit 5
 for(i=1;i<=m;i++){
  k=o[i];v=s[k]/n[k];b=(s2[k]-s[k]*v)/(n[k]-1)/n[k]
  h=1.96*sqrt(b<0?0:b)
  print k,n[k],v,v-h,v+h,pos[k]+0,neg[k]+0
 }
}
