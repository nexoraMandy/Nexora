# What the real site answers while it analyses: python3 capture.py OUT list.json HOLDER (list: [["NAME", "0x…"], …]; HOLDER: a wallet with the PREMIUM minimum, of whoever asks). Sends them to the queue of nexorapons.app.
import json,sys,time,threading,urllib.request,random,os
OUT=sys.argv[1]; JOBS=json.load(open(sys.argv[2])); HOLD=sys.argv[3]; B='https://nexorapons.app'
os.makedirs(OUT,exist_ok=True); D={'tv':[],'live':{},'full':{},'moves':{},'post':[],'scan':[]}; lk=threading.Lock(); stop=threading.Event()
def call(u,body=None,tries=2):
    for k in range(tries):
        try:
            r=urllib.request.Request(B+u,data=json.dumps(body).encode() if body else None,headers={'user-agent':'nexora-film/0.1','accept':'application/json','content-type':'text/plain;charset=UTF-8'})
            return json.load(urllib.request.urlopen(r,timeout=14))
        except urllib.error.HTTPError as e:
            try: return json.loads(e.read())
            except Exception: pass
        except Exception as e: err=e
        time.sleep(.6)
    return None
now=lambda:int(time.time()*1000)
def loop(fn,ev):
    while not stop.is_set():
        t=time.time(); fn(); stop.wait(max(.1,ev-(time.time()-t)))
def tv():
    d=call('/api/scan?tv=1&j=%d'%random.randrange(10**9))
    if d and d.get('enabled'):
        with lk: D['tv'].append([now(),d])
def scan():
    d=call('/api/scan?_=%d'%random.randrange(10**9))
    if d and d.get('enabled'):
        with lk: D['scan'].append([now(),d])
def job(j):
    i=j['id']; L=D['live'].setdefault(i,[])
    while not stop.is_set():
        d=call('/api/scan?live=%s&_=%d'%(i,random.randrange(10**9)))
        if d and d.get('job'):
            with lk: L.append([now(),d['job']])
            if d['job']['status']=='done': break
        time.sleep(2.2)
    if not stop.is_set():
        d=call('/api/scan?id='+i,tries=4)
        with lk: D['full'][i]=d and d.get('job')
def moves(a,c):
    for k in range(40):
        if stop.is_set(): return
        d=call('/api/moves?a=%s&k=token%s'%(a,'&c='+c if c and c!='robinhood' else ''))
        if d and 'm' in d:
            with lk: D['moves'].setdefault(a,[]).append([now(),d])
        stop.wait(25)
def save():
    with lk: s=json.dumps(D)
    open(OUT+'/run.tmp','w').write(s); os.replace(OUT+'/run.tmp',OUT+'/run.json')
T=[threading.Thread(target=loop,args=a,daemon=True) for a in ((tv,2.5),(scan,5),(save,10))]
for t in T: t.start()
time.sleep(14); J=[]
for n,(s,a) in enumerate(JOBS):
    d=call('/api/scan',{'address':a,'kind':'token','chain':None,'holder':HOLD})
    with lk: D['post'].append([now(),s,a,d])
    print(time.strftime('%H:%M:%S'),s,json.dumps(d)[:230],flush=True)
    if d and d.get('ok'):
        j=d['job']; 
        for f,x in ((job,(j,)),(moves,(a,j.get('chain')))): t=threading.Thread(target=f,args=x,daemon=True); t.start(); (J.append(t) if f is job else 0)
    time.sleep(6 if n==0 else 2)
t0=time.time()
while any(t.is_alive() for t in J) and time.time()-t0<1500:
    time.sleep(15); print(round(time.time()-t0),' '.join('%s:%s:%s:%d'%((L[-1][1].get('symbol') or '?'),L[-1][1]['status'][0],L[-1][1].get('stage'),100*(L[-1][1].get('progress') or 0)) for L in list(D['live'].values()) if L),flush=True)
time.sleep(25); stop.set(); time.sleep(1); save()
for i,j in D['full'].items(): r=(j or {}).get('result') or {}; print(i,(j or {}).get('symbol'),(j or {}).get('chain'),r.get('verdict'),r.get('status'),r.get('passed'),r.get('reasons'),round((j['doneAt']-j['startedAt'])/1000) if j and j.get('doneAt') else '')
