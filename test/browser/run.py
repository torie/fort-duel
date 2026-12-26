# runs the game in a browser and stops if a page has an error: python3 run.py join live net duel drag
import subprocess,sys,re
bad=[]
for n in sys.argv[1:]:
    print('=====',n,flush=True);r=subprocess.run([sys.executable,n+'.py'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=600);print(r.stdout,flush=True)
    if r.returncode or re.search(r'^errors \[.+\]$|^(ERR|dupes [1-9])',r.stdout,re.M):bad.append(n)
print('failed:',', '.join(bad) or 'none');sys.exit(bool(bad))
