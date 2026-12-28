BEGIN{FS=OFS=",";print "scene,contrast,n,mean_pp,low95,high95,positive,zero,negative"}
function add(k,x){k=$2 OFS k;if(!n[k])ord[++m]=k;n[k]++;s[k]+=x;q[k]+=x*x;p[k]+=(x>0);z[k]+=(x==0)}
function delta(a,b){add(a"-"b,d[a]-d[b])}
NR>1{
 if($3=="self"&&!$4){root=$1;scene=$2}
 if($1!=root||$2!=scene)bad++
 if(!$4){d[$3]=0;hit[$3]=0}
 x=100*($11-$12)/(4*$5);d[$3]+=x/2;hit[$3]+=50*$8/$5
 if($3=="joint")add("joint-"($4?"B":"A"),x)
 if($3=="split"&&$4){
 delta("joint","self");delta("joint","give");delta("joint","ask");delta("joint","onlyA");delta("joint","onlyB")
 delta("joint","single");delta("joint","fixed");delta("joint","sham")
 delta("joint","short");delta("joint","mid");delta("joint","long")
 delta("frozen","split");delta("listen","joint");delta("listen","blind")
 delta("guard","listen");delta("guard","self");delta("gate","self")
 add("target_joint-random",hit["joint"]-hit["random"])
 }}
END{if(bad||m!=140)exit 4;for(i=1;i<=m;i++){k=ord[i];v=n[k];if(v!=128)exit 2;x=s[k]/v;g=(q[k]-s[k]*x)/(v-1)/v;h=1.96*sqrt(g>0?g:0);print k,v,x,x-h,x+h,p[k],z[k],v-z[k]-p[k]}}
