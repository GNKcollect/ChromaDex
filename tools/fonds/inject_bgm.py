import json,re
import os
H=os.path.dirname(os.path.abspath(__file__))
M=json.load(open(os.path.join(H,'motifs.json')))
js=json.dumps(M,ensure_ascii=False,separators=(',',':'))
p=os.path.join(H,'..','..','docs','index.html');s=open(p).read()
n=len(re.findall(r'\nvar BGM=.*?;\n',s))
assert n==1
s=re.sub(r'\nvar BGM=.*?;\n',lambda m:'\nvar BGM='+js+';\n',s,count=1)
open(p,'w').write(s);print('ok',len(js))
