BEGIN{FS=OFS=",";print "scene,comparison,n,mean,low95,high95,npositive,nnegative"}
function add(k,x){if(!n[k])o[++m]=k;n[k]++;s[k]+=x;s2[k]+=x*x;pos[k]+=x>0;neg[k]+=x<0}
NR==1{next}
{
 if($1!=prev||$2!=scene){
   if(prev&&cnt!=13)exit 2
   prev=$1;scene=$2;cnt=0;ex=$18
 }
 if(ex!=$18)exit 3
 name[++cnt]=$3
 early[$3]=$5;last[$3]=$6;ch[$3]=$8;inst[$3]=$19
 if(cnt==13){
   for(i=1;i<=cnt;i++){
    j=name[i];if(j=="LEARN")continue
    add(scene",early_vs_"j,early["LEARN"]-early[j])
    add(scene",post_vs_"j,last["LEARN"]-last[j])
    add(scene",changes_vs_"j,ch["LEARN"]-ch[j])
   }
   add(scene",immediate_vs_muted_same_state",inst["LEARN"])
   add(scene",immediate_fast_vs_muted_same_state",inst["FAST"])
 }
}
END{if(m!=380||cnt!=13)exit 4
 for(i=1;i<=m;i++){
 k=o[i];if(n[k]!=192)exit 5
 v=s[k]/n[k];b=(s2[k]-s[k]*v)/(n[k]-1)/n[k];h=1.96*sqrt(b<0?0:b)
 print k,n[k],v,v-h,v+h,pos[k]+0,neg[k]+0
 }}
