BEGIN{FS=OFS=",";print "scene,phase,comparison,n,mean,low95,high95,positive,negative"}
function add(key,x){if(!n[key])ord[++m]=key;n[key]++;s[key]+=x;t[key]+=x*x;p[key]+=x>0;q[key]+=x<0}
NR>1{
 z=$4;u=$2 OFS z OFS
 tail[$3,z]=$14;early[$3,z]=$13;delay[$3,z]=$15;wins[$3,z]=$12
 if($3=="WIRE")add(u "cut_WIRE_pp",($14-$21)/10.24)
 if($3=="WEAVE"){
   add(u "cut_WEAVE_pp",($14-$21)/10.24)
   add(u "WIRE_minus_NEXT_pp",(tail["WIRE",z]-tail["NEXT",z])/10.24)
   add(u "RESET_minus_WIRE_delay",delay["RESET",z]-delay["WIRE",z])
   add(u "WIRE_minus_FULL_pp",(tail["WIRE",z]-tail["FULL",z])/10.24)
   add(u "WEAVE_minus_WIRE_pp",($14-tail["WIRE",z])/10.24)
   add(u "WEAVE_minus_ALLPAIRS_pp",($14-tail["ALLPAIRS",z])/10.24)
   add(u "WEAVE_minus_ALLPAIRS_early_pp",($13-early["ALLPAIRS",z])/5.12)
   add(u "WEAVE_minus_ALLPAIRS_phase_pp",100*($12-wins["ALLPAIRS",z])/$5)
   add(u "COVER_minus_WEAVE_delay",delay["COVER",z]-$15)
   if(z==2)add(u "WEAVE_switch_minus_return_delay",delay["WEAVE",1]-$15)
 }
}
END{for(i=1;i<=m;i++){
 k=ord[i];if(n[k]!=192)exit 1
 v=s[k]/n[k];w=(t[k]-s[k]*v)/(n[k]-1)/n[k];h=1.96*sqrt(w>0?w:0)
 print k,n[k],v,v-h,v+h,p[k]+0,q[k]+0
}}
