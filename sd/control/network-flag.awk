# Strict reversible mutation of exactly the [network] Wi-Fi configured flag.
# Source records, CRLF and all unrelated bytes must survive round-trip cmp.
BEGIN{if((from!="0"&&from!="1")||(to!="0"&&to!="1"))bad=1}
{
 raw=$0; line=$0; sub(/\r$/,"",line)
 if(line~/^[ \t]*($|#|;)/){print raw;next}
 if(line~/^[ \t]*\[[A-Za-z0-9_]+\][ \t]*$/){
  sec=line;sub(/^[ \t]*\[/,"",sec);sub(/\][ \t]*$/,"",sec)
  if(seen_sec[sec]++)bad=1;print raw;next
 }
 eq=index(line,"=");if(eq<2||sec==""){bad=1;print raw;next}
 key=substr(line,1,eq-1);gsub(/^[ \t]+|[ \t]+$/,"",key)
 if(key!~/^[A-Za-z0-9_]+$/||seen_key[sec,key]++)bad=1
 val=substr(line,eq+1);gsub(/^[ \t]+|[ \t]+$/,"",val)
 if(key=="has_config_wifi"){
  if(sec!="network"||val!=from||++wifi!=1){bad=1;print raw;next}
  tail=substr(raw,eq+1);match(tail,/[01]/); at=eq+RSTART
  print substr(raw,1,at-1) to substr(raw,at+1);next
 }
 if(key=="has_bind_service"||key=="has_bind_server"){
  if(sec!="network"||val!="0")bad=1
  if(key=="has_bind_service")bind_service++
  else bind_server++
 }
 print raw
}
END{if(bad||wifi!=1||bind_service!=1||bind_server>1||seen_sec["network"]!=1)exit 1}
