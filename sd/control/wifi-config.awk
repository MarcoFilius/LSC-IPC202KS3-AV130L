# Derived from the previous project's strict canonical Wi-Fi parser.
# Limit the first AV130 trial to characters safe in the stock shell-based
# Wi-Fi connection path. No credentials in errors or command-line arguments.
{sub(/\r$/,""); if(NR==1 && substr($0,1,3)==sprintf("%c%c%c",239,187,191)) $0=substr($0,4)}
/^[ \t]*($|#|;)/ {next}
/^[ \t]*\[wifi\][ \t]*$/ {if(section++) bad=1; next}
{
 if(section!=1) {bad=1;next}
 eq=index($0,"=");if(eq<2){bad=1;next}
 k=substr($0,1,eq-1);gsub(/^[ \t]+|[ \t]+$/,"",k);v=substr($0,eq+1)
 if(k!="mode" && k!="ssid" && k!="password"){bad=1;next}
 if(seen[k]++) {bad=1;next};a[k]=v
}
END{
 if(bad||section!=1||a["mode"]!="sd"||!seen["ssid"]||!seen["password"])exit 1
 s=a["ssid"];p=a["password"]
 if(length(s)<1||length(s)>32||s!~/^[A-Za-z0-9_][A-Za-z0-9_.@+-]*$/||s=="YOUR_WIFI")exit 1
 if(length(p)<8||length(p)>63||p!~/^[A-Za-z0-9_.@+-]+$/||p=="YOUR_PASSWORD")exit 1
 print "ssid=" s;print "password=" p
}
