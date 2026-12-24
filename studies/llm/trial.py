"""Real LLM code edits: normal decoding vs n-gram speculation. Rules fixed before measuring.
A fresh server per sample, so no answer can be remembered. Verdict: the lab's own policy.decide()."""
import json, re, sys, time, hashlib
import srv
sys.path.insert(0,'repo')
from inference_lab.inference import measure, model, policy
PLAN=dict(goal_pct=15,pairs=16,seed='inspiron-llm-20261223',incumbent='normal',choice='ngram-mod',
          edits=[['edit1.txt','mask','allowed_cpus',420],['edit2.txt','raw','reading',420]],
          quality='exact same tokens as the first normal run',fresh_server_per_sample=True,confirm='only if the trial qualifies; reverse order',
          max_temp_c=srv.MAXC,deadline_s=790)
EXTRA={'normal':[],'ngram-mod':['--spec-type','ngram-mod']}
T0=time.time(); gold=None; log=open('samples.jsonl','w')
def emit(**k): log.write(json.dumps(k)+'\n'); log.flush()
def prompts():
    for f,a,b,n in PLAN['edits']:
        yield f'Rename `{a}` to `{b}` everywhere in this Python code. Change nothing else. Return only the full updated code in a python code block.\n\n```python\n{open(f).read()}```',n
def sample(name,phase):
    global gold
    if time.time()-T0>PLAN['deadline_s']: raise SystemExit('deadline: incomplete')
    p,args=srv.start(EXTRA[name],f'server-{name}.log')
    try:
        srv.ask('Say hi.',8)
        c=srv.cpu(p); wall=0; toks=[]; text=[]; tm=[]
        for pr,n in prompts():
            w,r=srv.ask(pr,n); wall+=w; toks.append(r['tokens']); text.append(r['content']); tm.append({k:r['timings'].get(k) for k in ('prompt_n','prompt_ms','predicted_n','predicted_ms','draft_n','draft_n_accepted')})
        c=srv.cpu(p)-c; g=srv.gpu()
    finally: srv.stop(p)
    h=hashlib.sha256(json.dumps(toks).encode()).hexdigest()
    if gold is None:
        gold=h; json.dump(dict(text=text,args=args),open('answers.json','w'),indent=1)
        for (f,a,b,_),t in zip(PLAN['edits'],text):
            got=re.search(r'```(?:python)?\n(.*?)```',t,re.S); want=re.sub(rf'\b{a}\b',b,open(f).read())
            print('edit',f,'matches a mechanical rename exactly:',bool(got) and got[1].strip()==want.strip(),flush=True)
    emit(phase=phase,profile=name,wall_ns=wall,cpu_s=c,output=h,timings=tm,gpu=g)
    if g['temp_c']>=srv.MAXC: raise SystemExit('too hot')
    if h!=gold: raise SystemExit(f'QUALITY FAIL: {name} changed the output')
    return dict(wall_ns=wall,cpu_ns=max(1,int(c*1e9)),costs=None,output_sha256=h,placement='unchanged')
# decide() is used unchanged; only its meter-reader output check is replaced with this workload's.
def check(raw,name,batch='tune'): assert raw['output_sha256']==gold and raw['wall_ns']>0
measure.validate_sample=check
def pairs(confirm):
    order=measure.schedule(PLAN['seed'],PLAN['choice'],confirm); out=dict(order=order,A=[],B=[])
    names=dict(A=PLAN['incumbent'],B=PLAN['choice'])
    for i,o in enumerate(order):
        for s in o: out[s].append(sample(names[s],'confirm' if confirm else 'trial'))
        print(i+1,o,f"{out['A'][-1]['wall_ns']/1e9:.3f}s vs {out['B'][-1]['wall_ns']/1e9:.3f}s",flush=True)
    return out
print('plan',hashlib.sha256(json.dumps(PLAN,sort_keys=True).encode()).hexdigest(),json.dumps(PLAN),flush=True)
res=dict(plan=PLAN,idle=srv.gpu())
base=[sample('normal','baseline') for _ in range(16)]; ref=policy.summary(base,'normal'); print('baseline',ref,flush=True)
res['baseline']=ref
for name,conf in (('trial',False),('confirm',True)):
    raw=pairs(conf); v=policy.decide(raw,'normal','ngram-mod',PLAN['seed'],conf,ref,PLAN['goal_pct']); res[name]=v
    json.dump(res,open('result.json','w'),indent=1); print(name,json.dumps(v),flush=True)
    if not v['passed']: break
time.sleep(1); print('after',srv.gpu(),'elapsed',round(time.time()-T0))
