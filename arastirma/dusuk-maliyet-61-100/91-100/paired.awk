BEGIN{FS=OFS=",";print "n,scene,metric,worlds,mean,low95,high95,pos,zero,neg"}
function add(t,x, k){k=$2 OFS $3 OFS t;if(!n[k])ord[++m]=k;n[k]++;s[k]+=x;q[k]+=x*x;p[k]+=(x>0);z[k]+=(x==0)}
NR>1{
 a=$4
 if($5==0){tot[a]=e[a]=act[a]=probe[a]=quiet[a]=hit[a]=fresh[a]=wrong[a]=back[a]=0;next}
 tot[a]+=25*$10/($6*5);hit[a]+=$9;fresh[a]+=$8;wrong[a]+=$22
 act[a]+=100*$14/($6*5);probe[a]+=100*$15/($6*5);quiet[a]+=100*$23/($6*5)
 if($5>=3){e[a]+=6.25*$12/($11*3);back[a]+=25*$10/($6*3)}
 if($5==5){
   add(a"_marked",tot[a]);add(a"_earlyback",e[a]);add(a"_back",back[a]);add(a"_wrong",wrong[a])
   add(a"_eval",act[a]);add(a"_probe",probe[a]);add(a"_quiet",quiet[a])
   if(!fresh[a])exit 6
   add(a"_fresh",6.25*hit[a]/fresh[a])
   if(a=="blind"){
     r="ready"
     add("two_minus_none_early",e[r]-e["forget"])
     add("two_minus_one_early",e[r]-e["one"])
     add("two_minus_none_back",back[r]-back["forget"])
     add("protected_minus_eager",tot[r]-tot["eager"])
     add("eager_extra_errors",wrong["eager"]-wrong[r])
     add("feedback_benefit",tot[r]-tot["blind"])
     add("probe_saved",probe["broad"]-probe[r])
     add("focus_benefit",tot[r]-tot["broad"])
     add("eval_saved",act["full"]-act[r])
   }
 }}
END{
 if(m!=1746)exit 2
 for(i=1;i<=m;i++){k=ord[i];v=n[k];if(v!=24)exit 3;x=s[k]/v;g=(q[k]-x*s[k])/v/(v-1);h=1.96*sqrt(g>0?g:0)
 print k,v,x,x-h,x+h,p[k],z[k],v-p[k]-z[k]}}
