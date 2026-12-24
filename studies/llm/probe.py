import srv
print('idle',srv.gpu())
def run(p,label,**kw):
    for name,pr,n in srv.tasks():
        w,r=srv.ask(pr,n,**kw); t=r['timings']; g=srv.gpu()
        print(f"{label:22}{name:9} wall={w/1e9:.2f}s n={t['predicted_n']} tok/s={t['predicted_per_second']:.1f} draft={t.get('draft_n')}/{t.get('draft_n_accepted')} out={srv.sha(r['tokens'])} stop={r.get('stop_type')} {g}",flush=True)
        if g['temp_c']>=srv.MAXC: raise SystemExit('too hot')
for label,extra in [('plain',[]),('draft n8',['-md',srv.DRAFT,'-ngld','all','--spec-type','draft-simple','--spec-draft-n-max','8']),('ngram-mod',['--spec-type','ngram-mod'])]:
    p,a=srv.start(extra,label.replace(' ','_')+'.log')
    try:
        run(p,label); run(p,label)
        if label=='draft n8':
            for kw in ({'speculative.n_max':0},{'speculative.types':'none'},{'speculative.n_max':4}): run(p,str(list(kw.items())[0]),**kw)
    finally: srv.stop(p)
print('after',srv.gpu())
