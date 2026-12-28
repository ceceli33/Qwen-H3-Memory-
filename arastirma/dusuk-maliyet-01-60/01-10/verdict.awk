BEGIN{FS=OFS=",";print "family","panel","test","value","limit","pass"}
FNR==1{next}
FILENAME~/edges.csv$/ {
 for(i=5;i<=18;i++)v[$1,$2,$3,i]=$i
 next
}
FILENAME~/cpu.csv$/{id="cpu."$2; seq[id,++num[id]]=$3;next}
FILENAME~/fused.csv$/||FILENAME~/scale.csv$/{
 id=FILENAME "." $1 "." $4; seq[id,++num[id]]=$9; mem[id]=$7
 if(FILENAME~/fused.csv$/)a[1]=FILENAME;else a[2]=FILENAME
 next
}
function med(id,  n,i,j,t){
 n=num[id];if(!n)exit 2
 for(i=1;i<=n;i++)for(j=i+1;j<=n;j++)if(seq[id,i]>seq[id,j]){
  t=seq[id,j];seq[id,j]=seq[id,i];seq[id,i]=t
 }
 return (seq[id,int((n+1)/2)]+seq[id,int((n+2)/2)])/2
}
function report(f,p,t,x,b,ok){print f,p,t,x,b,ok+0}
END{
 for(i=1;i<=2;i++){
  for(j=0;j<2;j++){
   k=j?"dual":"long"; l=j?"dualnever":"never"
   x=v[i,k,"pack",11];report("recall",i,k".cycle",x,">=72",x>=72)
   x=v[i,l,"pack",13];report("recall",i,l".wrong_wake",x,"<=9",x<=9)
   if(j){x=v[i,k,"pack",12];report("recall",i,k".continuous_q",x,">=72",x>=72)}
   for(m=0;m<2;m++){z=m?"dense":"keep";x=v[i,k,"pack",6]-v[i,k,z,6];report("recall",i,k".early_minus_"z,x,">=-1",x>=-1)}
  }
 }
 x=med("cpu.pack")/med("cpu.keep");report("recall","cpu","relative_time",x,"<1",x<1)
 for(i=1;i<=2;i++)for(n=4;n<=64;n*=2){
  k=a[i]"."n".packed";l=a[i]"."n".scalar";x=med(k)/med(l);y=mem[k]/mem[l]
  f=n>=16?"scale":"diagnostic";lab=i==1?"stream":"buffer"
  report(f,n,lab".time_ratio",x,"<1",x<1)
  report(f,n,lab".space_ratio",y,"<1",y<1)
 }
}
