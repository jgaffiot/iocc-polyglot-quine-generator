/* ./prog > out ; out is one file, five tongues, each telling itself */
#include <stdio.h>
char b[1<<15],*t=
"#/*\ns=\"\"\"\n=\n=;$d=q(\1);for(split q(,),$d){print$_==1?$d:chr$"
"_}\n__END__\n\"\n=begin\nd=\1\nIFS=,\nfor c in $d\ndo\nif test 1 ="
" $c\nthen\nprintf %s \"$d\"\nelse\nprintf \\\\$(printf %03o $c)\nf"
"i\ndone\nexit\n=end\nd=\"\1\"\nd.split(\",\").each{|c|print(c==\"1"
"\" ? d : c.to_i.chr)}\n__END__\n\"\"\"\nd=\"\1\"\nimport sys\nfor "
"c in d.split(\",\"):sys.stdout.write(d if c==\"1\" else chr(int(c)"
"))\ns='''\n*/\n#include <stdio.h>\nchar*d=\"\1\";\nint main(){char"
"*p=d;int n;while(*p){n=0;while(*p>47)n=10*n+*p++-48;if(n==1)fputs("
"d,stdout);else putchar(n);if(*p)p++;}return 0;}/*\n'''\n#*/\n";
int main(){char*p=t;int i=0;for(;*p;p++)i+=sprintf(b+i,i?",%d":"%d",*p);
for(p=t;*p;p++)*p-1?putchar(*p):fputs(b,stdout);
return!!t;}
