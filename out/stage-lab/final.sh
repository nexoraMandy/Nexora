# final.sh "scene:num ..." : plates -> page shots -> pictures of the proposal
cd "$(dirname "$0")"; P=${OUT:-page/img}; mkdir -p $P
for a in $1; do v/bin/python plate.py ${a%%:*} present & done; wait
v/bin/python - "$1" <<'P'
import json,sys
L=[]
for a in sys.argv[1].split():
    s,n=a.split(':'); W=dict(plate=f'r/{s}-present.webp',fig='f/present_g.webp',win=[-450,4100,-1000,1750],live=1,wait=4500); D=dict(W,plate=f'r/{s}-present-d.webp',win=[-450,1250,-900,1700],d=3,clip=dict(x=0,y=250,width=420,height=470))
    L+=[dict(W,out=f'a/F{n}.png',d=1.5),dict(D,out=f'a/C{n}.png'),dict(W,out=f'a/X{n}.png',w=1920,h=1080)]
json.dump(L,open('f.json','w'))
P
node lab.js f.json
