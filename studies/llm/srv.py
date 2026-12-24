"""Temporary loopback llama-server plus request helper. Everything dies with this process."""
import ctypes, json, os, signal, subprocess, time, urllib.request, hashlib
BIN='/opt/completetech/bin/llama-server'; M='/opt/completetech/models/'
TARGET=M+'qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf'; DRAFT=M+'qwen2.5-1.5b-instruct-q4_k_m.gguf'
PORT=18977; MAXC=85
def die(): 
    os.setsid(); ctypes.CDLL(None).prctl(1, signal.SIGKILL)
def gpu():
    v=subprocess.run(['nvidia-smi','--query-gpu=temperature.gpu,memory.used,power.draw,clocks.sm','--format=csv,noheader,nounits'],capture_output=True,text=True).stdout.split(',')
    return dict(temp_c=int(v[0]),mem_mib=int(v[1]),power_w=float(v[2]),clock_mhz=int(v[3]))
def start(extra, log):
    args=[BIN,'-m',TARGET,'--host','127.0.0.1','--port',str(PORT),'-ngl','all','-c','4096','-np','1','--offline','-fit','off',*extra]
    p=subprocess.Popen(args,stdout=open(log,'w'),stderr=subprocess.STDOUT,preexec_fn=die)
    for _ in range(240):
        if p.poll() is not None: raise SystemExit('server exited: '+open(log).read()[-2500:])
        try:
            if urllib.request.urlopen(f'http://127.0.0.1:{PORT}/health',timeout=1).status==200: return p,args
        except Exception: time.sleep(.25)
    stop(p); raise SystemExit('server not ready')
def stop(p):
    if p.poll() is None:
        p.terminate()
        try: p.wait(15)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
def cpu(p):
    f=open(f'/proc/{p.pid}/stat').read().rsplit(')',1)[1].split(); return (int(f[11])+int(f[12]))/os.sysconf('SC_CLK_TCK')
def ask(prompt, n, **kw):
    body=dict(prompt=f'<|im_start|>system\nYou are a careful engineering assistant.<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n',
              n_predict=n,temperature=0,top_k=1,seed=1,cache_prompt=False,return_tokens=True,**kw)
    q=urllib.request.Request(f'http://127.0.0.1:{PORT}/completion',json.dumps(body).encode(),{'Content-Type':'application/json'})
    t=time.perf_counter_ns(); r=json.load(urllib.request.urlopen(q,timeout=60)); w=time.perf_counter_ns()-t
    return w,r
def tasks():
    c,d=open('src_code.txt').read(),open('src_readme.txt').read()
    return [('refactor',f'Rename the function `usage` to `resource_usage` everywhere in this Python code. Return only the full updated code.\n\n```python\n{c}\n```',420),
            ('summary',f'Summarise this README for a new contributor in five short bullet points.\n\n{d}',180)]
sha=lambda x: hashlib.sha256(json.dumps(x).encode()).hexdigest()[:16]
