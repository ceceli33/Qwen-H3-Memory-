BEGIN{FS=OFS=",";print "scene,contrast,n,mean_pp,low95,high95"}
function add(k,x){k=$2 OFS k;if(!n[k])ord[++m]=k;n[k]++;s[k]+=x;q[k]+=x*x}
NR>1{
 f[$3]=$4>0?$7*100/$4:0;a[$3]=$10/655.36
 if($3=="trace"){
 add("trace_accuracy_minus_self",a["trace"]-a["self"])
 add("trace_accuracy_minus_shadow",($10-$15)/655.36)
 if($4>0){
 add("trace_first_minus_shadow",100*($7-$13)/$4)
 add("trace_first_minus_uniform",f["trace"]-f["uniform"])
 add("local_first_minus_slow",f["local"]-f["slow"])
 add("local_first_minus_fast",f["local"]-f["fast"])
 }}
 if($3=="traceall")add("trace_minus_traceall",a["trace"]-a["traceall"])
}
END{for(i=1;i<=m;i++){k=ord[i];v=n[k];if(v!=256)exit 2;x=s[k]/v;g=(q[k]-s[k]*x)/(v-1)/v;h=1.96*sqrt(g>0?g:0);print k,v,x,x-h,x+h}}
