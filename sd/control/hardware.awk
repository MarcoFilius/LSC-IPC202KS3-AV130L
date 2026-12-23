# Canonical settings then native sectioned HW template. Only explicit
# profile-0 encoder and sensor fields are changed; rest is verbatim.
NR==FNR {p=index($0,"=");a[substr($0,1,p-1)]=substr($0,p+1);next}
FNR==1 {
 for(i=1;i<=2;i++){
  c=(i==1?"main":"sub");sec=c "_video_0";split(a[c ".resolution"],r,"x")
  v[sec,"width"]=r[1];v[sec,"height"]=r[2];v[sec,"fps"]=a[c ".fps"];v[sec,"goplen"]=a[c ".gop"]
  v[sec,"target_kbps"]=a[c ".bitrate"];v[sec,"max_kbps"]=a[c ".max_bitrate"]
  rc=a[c ".rate_control"];v[sec,"br_mode"]=(rc=="cbr"?0:(rc=="vbr"?1:2));v[sec,"enc_out_type"]=(a[c ".codec"]=="h265"?2:0)
 }
 v["sensor","sensor_inv"]=a["image.sensor_inverted"]
}
/^[ \t]*\[[A-Za-z0-9_]+\][ \t]*\r?$/ {sec=$0;sub(/^[ \t]*\[/,"",sec);sub(/\][ \t]*\r?$/,"",sec);print;next}
{
 raw=$0;line=$0;sub(/\r$/,"",line);eq=index(line,"=")
 if(eq>0){
  k=substr(line,1,eq-1);gsub(/^[ \t]+|[ \t]+$/,"",k)
  if((sec SUBSEP k) in v){
   if(seen[sec,k]++||v[sec,k]=="")bad=1
   val=substr(raw,eq+1);if(val!~/^[ \t]*[0-9]+[ \t]*\r?$/)bad=1
   match(val,/[0-9]+/);print substr(raw,1,eq+RSTART-1) v[sec,k] substr(val,RSTART+RLENGTH);next
  }
 }
 print raw
}
END {if(bad)exit 1;for(k in v)if(seen[k]!=1)exit 1}
