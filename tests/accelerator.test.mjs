// Run the shipped scripts, not a port of their decision procedure. The GL double
// models transfers and faults, not compilation, actual rendering or performance.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {runInNewContext} from 'node:vm';

const html = readFileSync(new URL('../accelerator/index.html', import.meta.url), 'utf8');
const script = id => html.split(`<script id="${id}">`)[1].split('</script>')[0];
const core = script('meter-core');
const M = runInNewContext(core + '\nMeter');
const series = x => Array(16).fill(x);
const vectors = (a=5000,b=4000) => series().map((_,i) => ({order:i%2 ? 'BA':'AB', A_us:a, B_us:b}));
const decide = (pairs, ref=series(5000)) => M.assess(ref, 'trial', pairs);

test('strict threshold, both orders, exact rank endpoints, paired rather than marginal statistic', () => {
  const p = vectors();
  p[0].B_us = p[1].B_us = 4250; // Exactly 15% is not above goal.
  let result = decide(p);
  assert.equal(result.passed,true);
  assert.deepEqual([...result.interval_pct],[20,20]);
  assert.deepEqual([...result.sign_tail],[137,65536]);
  assert.equal(result.wins.AB,7);
  assert.equal(result.wins.BA,7);
  p[2].B_us = 4250;
  assert.equal(decide(p).checks.lower,false);
  p[1].B_us = 4000;
  result = decide(p);
  assert.equal(result.checks.lower,true);
  assert.equal(result.checks.orders,false);
  assert.equal(result.passed,false);
  const unequal = vectors();
  unequal.forEach((pair,i) => { pair.A_us = i < 8 ? 4000 : 6000; });
  result = decide(unequal);
  assert.ok(Math.abs(result.paired_median_pct - 100/6) < 1e-10);
  assert.equal(result.A.mad_us,1000);
  assert.equal(result.A.in_band,16); // exactly on both edges
  assert.equal(result.interval_pct[0],0);
  assert.equal(result.interval_pct[1],100/3);
});

test('noise, short times, control drift and malformed pairs cannot qualify', () => {
  const noisy = vectors();
  for (const i of [2,6,15]) noisy[i].B_us = 2000;
  const result = decide(noisy);
  assert.equal(result.wins.AB + result.wins.BA,16);
  assert.equal(result.B.in_band,13);
  assert.equal(result.passed,false);
  const ref = series(5000);
  ref.fill(9000,0,3);
  assert.equal(decide(vectors(),ref).checks.stable,false);
  assert.equal(decide(vectors(6100)).checks.control,false);
  assert.equal(decide(vectors(6000)).checks.control,true);
  assert.equal(decide(vectors(5000,999)).checks.floor,false);
  assert.equal(decide(vectors(5000,1000)).passed,true);
  assert.equal(decide(vectors(5000,4250)).checks.median,false);
  for (const value of [0,-1,1.2,NaN,Infinity,true,'4000',null,20000001]) {
    const bad = vectors(); bad[15].A_us = value;
    assert.throws(() => decide(bad),/protocol/);
  }
  const reversed = vectors(); reversed[0].order = 'BA';
  for (const bad of [reversed,vectors().slice(1),Array(16)]) assert.throws(() => decide(bad),/protocol/);
  assert.throws(() => decide(vectors(),series(5000).slice(1)),/protocol/);
  assert.throws(() => M.assess(series(5000),'confirmation',vectors()),/protocol/);
});

test('renderer is at most a coarse hint, even with a detailed or inaccessible string', () => {
  for (const name of ['SwiftShader','llvmpipe','software rasterizer','Microsoft Basic Render Driver']) {
    const gl = {getExtension:() => null, getParameter:() => `private serial ${name}`};
    assert.equal(M.rendererHint(gl),'likely_software');
  }
  assert.equal(M.rendererHint({getExtension:() => ({}),getParameter:() => 'Hardware XYZ'}),'unverified');
  assert.equal(M.rendererHint({getExtension() { throw Error('private'); }}),'unverified');
  assert.throws(() => M.openGL({getContext:() => null}),/unavailable/);
});

// A deterministic clock advances ONLY at upload, draw, finish, readback and
// explicit yields. Three planes are filled independently of Meter.lane/verify.
function bench(options={}) {
  const log = {draws:[], allocated:0, freed:0, closed:false, shader:[], reads:0};
  let time=0, serial=0, current, cells, columns, rows, target, mask, lost, onLoss;
  let stage = '';
  const decoded = new WeakMap();
  const gl = {
    NO_ERROR:0, CONTEXT_LOST_WEBGL:1, COLOR_ATTACHMENT0:10, FRAMEBUFFER_COMPLETE:20,
    VERTEX_SHADER:30, FRAGMENT_SHADER:31, RGBA_INTEGER:40, INT:41,
    getExtension:() => ({UNMASKED_RENDERER_WEBGL:42}),
    getParameter:() => 'SwiftShader private-host /private/path',
    isContextLost:() => !!lost, getError:() => options.glError && serial === 8 ? 9 : 0,
    getShaderParameter:() => !options.shaderError, getProgramParameter:() => true,
    checkFramebufferStatus:() => options.badFrame ? 99 : 20,
    shaderSource(s,source) { s.source=source; if (s.kind === 31) log.shader.push(source); },
    attachShader(p,s) { if (s.kind === 31) p.arm = s.source.includes('int sums[7]') ? 'B' : 'A'; },
    getUniformLocation:(_,name) => name,
    useProgram(program) { current = program; },
    uniform1i(name,v) { if (name === 'stamp') serial = v; },
    drawBuffers(a) { assert.deepEqual([...a],[10,11,12]); },
    viewport(x,y,w,h) { columns=w; rows=h; },
    texSubImage2D(_t,_l,_x,_y,w,h,_f,_type,data) {
      if (w === 36) { assert.deepEqual([...data],[...M.fit()]); return; }
      assert.equal(w,35);
      assert.equal(data.length,w*h);
      assert.equal(h,columns*rows);
      cells=data; mask=0; time+=1;
      if (!decoded.has(data)) {
        decoded.set(data,Array.from({length:h},(_,r) => {
          const scores = M.oracle(data.subarray(35*r,35*r+35));
          return [...scores,scores.indexOf(Math.max(...scores))];
        }));
      }
    },
    drawArrays() {
      assert.equal(serial,log.draws.length+1);
      const arm=current.arm;
      log.draws.push({arm,cells,stage});
      time += arm === 'A' || options.reject === stage ? 3 : 1;
      if (options.timeout === serial) time += 20000;
      if (options.zero === serial) time -= 5;
    },
    finish() { mask=1; time+=.25; },
    readBuffer(attachment) { target=attachment-10; },
    readPixels(x,y,w,h,format,type,out,offset) {
      assert.equal(mask,1 << target);
      mask <<= 1;
      assert.equal(format,40); assert.equal(type,41);
      assert.equal(w,32); assert.equal(h,rows);
      assert.equal(offset,4*w*h*target);
      const outputs = decoded.get(cells);
      for (let r=0; r<w*h; r++) {
        for (let channel=0; channel<4; channel++) {
          const index=4*target+channel;
          out[offset+4*r+channel] = index === 11 ? serial*512+r : outputs[r][index];
        }
      }
      if (target === 2) {
        if (serial === options.damage) out[offset+4*w*h-4+options.channel]++;
        if (serial === options.loss) onLoss();
        if (serial === options.lostFlag) lost=true;
      }
      log.reads++; time+=.25;
    }
  };
  for (const type of ['Texture','Framebuffer','Program','Shader']) {
    gl['create'+type] = kind => { log.allocated++; return {kind}; };
    gl['delete'+type] = () => { log.freed++; };
  }
  for (const op of ['compileShader','linkProgram','bindTexture','texStorage2D','texParameteri',
    'disable','pixelStorei','bindFramebuffer','framebufferTexture2D','activeTexture']) gl[op]=()=>{};
  const canvas = {
    getContext(type) { assert.equal(type,'webgl2'); return gl; },
    addEventListener(name,fn) { assert.equal(name,'webglcontextlost'); onLoss=fn; },
    removeEventListener(name,fn) { assert.equal(fn,onLoss); log.closed=true; }
  };
  const env = {open:() => M.openGL(canvas), now:() => time, pause:async () => { time+=7; },
    progress:e => { stage=e.stage; }, cancelled:() => options.stop === serial ? 'stopped' : ''};
  return {env,log,canvas};
}

test('real controller: inclusive timing, fresh reverse pairs, scored job, restore and bounded report', async () => {
  const {env,log} = bench();
  const {report:r,view} = await M.run(env);
  assert.equal(log.closed,true);
  assert.equal(log.freed,log.allocated);
  assert.equal(log.draws.length,87);
  assert.equal(log.reads,87*3);
  assert.equal(log.shader.length,2);
  assert.notEqual(log.shader[0],log.shader[1]);
  assert.match(log.shader[0],/i < 35/);
  assert.match(log.shader[1],/sums\[s\] \* texelFetch/);
  assert.deepEqual([...r.baseline.samples_us],series(5000));
  for (const phase of ['trial','confirmation']) {
    const rec=r[phase], order=phase === 'trial' ? 'ABBA' : 'BAAB';
    const draws=log.draws.filter(d => d.stage === phase);
    assert.equal(draws.map(d => d.arm).join(''),order.slice(0,2)+order.repeat(8));
    assert.ok(draws.every(d => d.cells === draws[0].cells));
    assert.equal(rec.pairs.length,16);
    assert.ok(rec.pairs.every(p => p.A_us === 5000 && p.B_us === 3000));
    assert.equal(rec.stats.paired_median_pct,40);
    assert.equal(rec.stats.passed,true);
  }
  assert.notDeepEqual(log.draws[19].cells,log.draws[53].cells);
  assert.equal(log.draws.at(-2).cells.length,128*35);
  assert.equal(log.draws.at(-2).arm,'B');
  assert.equal(log.draws.at(-1).arm,'A');
  assert.equal(r.job.correct,128); assert.equal(r.job.us,3000);
  assert.equal(r.restore.correct,320); assert.equal(r.initial,r.final);
  assert.equal(r.decision,'confirmed_for_job'); assert.equal(r.retained,false);
  assert.equal(r.quality.logits_checked,10*(86*320+128));
  assert.equal(view.values.length,12*128);
  const wire=JSON.stringify(r);
  assert.ok(Buffer.byteLength(wire)<16384);
  assert.equal(r.adapter,'likely_software');
  assert.equal(r.physical_gpu_evidence,false); assert.equal(r.native_cpu_evidence,false);
  assert.doesNotMatch(wire,/SwiftShader|private|cells|values|labels|readings|renderer|userAgent|timestamp/i);
});

test('a rejected trial skips confirmation and a failed fresh confirmation cannot bank the trial', async () => {
  for (const reject of ['trial','confirmation']) {
    const {env,log}=bench({reject});
    const {report:r}=await M.run(env);
    assert.equal(r[reject].stats.passed,false);
    assert.equal(r.confirmation === null,reject === 'trial');
    assert.equal(r.decision,'control_for_job');
    assert.equal(r.job.arm,'A'); assert.equal(r.job.correct,128);
    assert.equal(log.draws.filter(d => d.stage === 'job').length,1);
    assert.equal(log.draws.length,reject === 'trial' ? 53 : 87);
    assert.equal(log.closed,true);
  }
});

test('no report after wrong logit, digit, stale row, context loss, cancellation, timeout or setup fault', async () => {
  for (const [options,error] of [
    [{damage:1,channel:0},'mismatch'], [{damage:19,channel:1},'mismatch'],
    [{damage:86,channel:2},'mismatch'], [{damage:87,channel:3},'mismatch'],
    [{loss:87},'lost'], [{lostFlag:25},'lost'], [{stop:10},'stopped'],
    [{timeout:87},'timeout'], [{zero:1},'clock'], [{glError:true},'graphics'],
    [{shaderError:true},'shader'], [{badFrame:true},'framebuffer']
  ]) {
    const {env,log}=bench(options);
    await assert.rejects(M.run(env),e => e instanceof M.Fault && e.message === error);
    assert.equal(log.closed,true);
    assert.equal(log.freed,log.allocated);
    assert.ok(log.draws.length <= 87);
    if (options.damage) assert.equal(log.draws.length,options.damage);
  }
});

test('page waits for Start, only downloads on click, and clears stale evidence on error or reset', async () => {
  class Element {
    dataset={}; listeners={}; children=[]; textContent='';
    addEventListener(name,fn) { this.listeners[name]=fn; }
    setAttribute(key,value) { this[key]=value; }
    getBoundingClientRect() { return {width:260}; }
    append(...nodes) { this.children.push(...nodes); }
    replaceChildren() { this.children=[]; }
    click() { if (!this.disabled) return this.listeners.click?.(); }
    remove() {}
  }
  const nodes=new Map([...html.matchAll(/\bid="([^"]+)"/g)].map(m => [m[1],new Element()]));
  const get=id => nodes.get(id);
  const themes=['light','dark','system'].map(themeChoice => Object.assign(new Element(),{dataset:{themeChoice}}));
  let sim=bench(), opens=0, download;
  const document=Object.assign(new Element(),{
    documentElement:new Element(), body:new Element(), getElementById:get,
    querySelectorAll:() => themes, createElementNS:() => new Element(),
    createElement(tag) {
      if (tag === 'canvas') { opens++; return sim.canvas; }
      return new Element();
    }
  });
  const window=new Element();
  Object.defineProperty(window,'localStorage',{get() { throw Error('denied'); }});
  const URL={createObjectURL(blob) { download=blob; return 'blob:local'; },revokeObjectURL() {}};
  runInNewContext(core+'\n'+script('meter-ui'),{
    document,window,URL,Blob,performance:{now:() => sim.env.now()},setTimeout:fn => fn()
  });
  themes[1].click();
  assert.equal(document.documentElement.dataset.theme,'dark');
  assert.equal(opens,0);
  assert.equal(get('download').disabled,true);
  const pending=get('start').click();
  get('stop').click();
  await pending;
  assert.equal(opens,0);
  assert.equal(get('decision').textContent,'Comparison stopped');
  await get('start').click();
  assert.equal(opens,1);
  assert.equal(get('selection').textContent,'B · Pooled');
  assert.equal(get('rows').children.length,16);
  assert.equal(get('plot').children.filter(n => ['ab','ba'].includes(n.class)).length,16);
  assert.equal(download,undefined);
  get('download').click();
  assert.equal(JSON.parse(await download.text()).job.arm,'B');
  download=undefined;
  sim=bench({damage:86,channel:0});
  await get('start').click();
  assert.equal(get('state').textContent,'No decision · no gain');
  assert.equal(get('rows').children.length,0);
  assert.equal(get('download').disabled,true);
  assert.equal(get('digit').disabled,true);
  get('reset').click();
  assert.equal(get('progress').value,0);
  assert.equal(opens,2);
  assert.equal(download,undefined);
});
