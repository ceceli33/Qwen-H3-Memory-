BEGIN{FS=OFS=",";print "size,scene,metric,worlds,mean,low95,high95,positive,zero,negative"}
function add(name,x, k){k=$2 OFS $3 OFS name;if(!n[k])ord[++m]=k;n[k]++;s[k]+=x;ss[k]+=x*x;p[k]+=(x>0);z[k]+=(x==0)}
NR>1{
 k=$4
 if($5==0){a[k]=w[k]=e[k]=r[k]=u[k]=b[k]=0;next}
 a[k]+=100*$9/($2*1280);w[k]+=100*($10+$11+$21)/($2*1280)
 if($6){
   if($5==1)b[k]=100*$9/($7*768)
   if($5==2){e[k]=100*$14/($7*128);r[k]=100*$9/($7*512)}
 }else u[k]+=100*($10+$11+$21)/($2*.75*1280)
 if($4=="local16"&&$5==2&&$6==1){
   for(j=1;j<=13;j++){
     h=substr("hold fixed16 learn archive decoy peer global continuous yoked shuffle onecheck local local16",1)
     split(h,arms," ");t=arms[j]
     add(t"_acc",a[t]);add(t"_work",w[t]);add(t"_early",e[t]);add(t"_first",b[t]);add(t"_back",r[t]);add(t"_otherwork",u[t])
   }
   add("archive-fixed16",a["archive"]-a["fixed16"])
   add("archive-hold",a["archive"]-a["hold"])
   add("archive-global",a["archive"]-a["global"])
   add("archive-peer",a["archive"]-a["peer"])
   add("global-archive_work",w["global"]-w["archive"])
   add("archive-onecheck",a["archive"]-a["onecheck"])
   add("archive-shuffle",a["archive"]-a["shuffle"])
   add("learn-yoked",a["learn"]-a["yoked"])
   add("archive-decoy_early",e["archive"]-e["decoy"])
   add("archive-learn_early",e["archive"]-e["learn"])
   add("local-archive",a["local"]-a["archive"])
   add("archive-local_work",w["archive"]-w["local"])
   add("local-local16",a["local"]-a["local16"])
   add("fixed16-archive_work",w["fixed16"]-w["archive"])
 }}
END{if(m!=1288)exit 2;for(i=1;i<=m;i++){k=ord[i];v=n[k];if(v!=48)exit 3
 x=s[k]/v;g=(ss[k]-v*x*x)/v/(v-1);h=1.96*sqrt(g>0?g:0)
 print k,v,x,x-h,x+h,p[k],z[k],v-p[k]-z[k]}}
