BEGIN{FS=OFS=",";print "set,arm,false_offset,false_proxy,true_return,true_flip,final_real_proxy,pass"}
NR>1{
 if($19!="PASS"||$4!=96)exit 3
 k=$1 OFS $3;if(!n[k]++)o[++m]=k
 a[k,$2]=$2=="return"?$7:$2=="reverse"?$8:$2=="real_proxy"?$9:$6
}
END{if(m!=8)exit 4;for(i=1;i<=m;i++){
 k=o[i];if(n[k]!=6)exit 5
 x=a[k,"offset"];y=a[k,"proxy"];r=a[k,"return"];f=a[k,"reverse"];h=a[k,"real_proxy"]
 print k,x,y,r,f,h,0+(x<=5&&y<=5&&r>=90&&f>=90&&h>=90)
}}
