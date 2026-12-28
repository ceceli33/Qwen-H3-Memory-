BEGIN{FS=OFS=",";print "size,test,value,threshold,decision"}
function test(k,y,t){print i,k,y,t,(y>t?"PASS":"FAIL")}
FILENAME==ARGV[1]&&FNR>1{lo[$1,$2,$3]=$6;v[$1,$2,$3]=$5}
FILENAME==ARGV[2]&&FNR>1{ns[$1,$2]=$3}
END{
 for(i=16;i<=64;i*=4){
 if(!ns[i,"archive"]||!ns[i,"global"]||!v[i,"return","archive_acc"])exit 4
 test("pulse_lower",lo[i,"pulse","archive-fixed16"],0)
 test("weak_lower",lo[i,"weak","archive-fixed16"],0)
 test("return_lower",lo[i,"return","archive-fixed16"],0)
 test("global_accuracy_lower",lo[i,"return","archive-global"],0)
 test("global_work_saved_lower",lo[i,"return","global-archive_work"],0)
 test("yoked_lower",lo[i,"return","learn-yoked"],0)
 test("decoy_early_lower",lo[i,"return","archive-decoy_early"],0)
 test("learn_early_lower",lo[i,"return","archive-learn_early"],0)
 test("local_sensor_lower",lo[i,"sensor","local-archive"],0)
 test("local_sensor_saved_lower",lo[i,"sensor","archive-local_work"],0)
 test("local_return_lower",lo[i,"return","local-archive"],0)
 test("local_return_saved_lower",lo[i,"return","archive-local_work"],0)
 test("stable_margin",2-v[i,"stable","archive_work"],0)
 if(i==64)test("global_ns_over_archive",ns[i,"global"]/ns[i,"archive"],1)
 }}
