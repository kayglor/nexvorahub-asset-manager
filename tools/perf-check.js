// Repeatable speed check of the Asset Manager in headless Chrome (macOS path below).
// Usage: node tools/perf-check.js [url]      default url: https://assets.nexvorahubconnection.com/
// Exits 1 if a figure is over its limit, so it can be run before and after a change.
const { spawn } = require('child_process');
const url = process.argv[2] || 'https://assets.nexvorahubconnection.com/', port = 9555;
const LIMITS = { ready: 3000, calc218: 150, calc10k: 800, calc44k: 3000, render44kReports: 3000 }; // ms; set from the measured results of 4 Dec 2026 with headroom
const probe = `(async()=>{const o={};const nav=performance.getEntriesByType('navigation')[0];o.ready=Math.round(nav.domContentLoadedEventEnd);
const mk=k=>{const t=aaExample();const b=t.slice(1);for(let i=0;i<k;i++)b.forEach(x=>t.push(x.slice()));return t};
for(const [name,k] of [['calc218',0],['calc10k',45],['calc44k',200]]){const t=mk(k);const r=aaImport([{name:'B',table:t}],'b.csv');S.adata=aaStore(Object.assign({},r,{skipped:0}),'B');const t0=performance.now();amCalc();o[name]=Math.round(performance.now()-t0);
if(name==='calc44k'){const t1=performance.now();TAB='reports';render();o.render44kReports=Math.round(performance.now()-t1)}}
return JSON.stringify(o)})()`;
const ch = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--disable-gpu', '--remote-debugging-port=' + port, '--user-data-dir=/tmp/perf-' + port, '--no-first-run', 'about:blank'], { stdio: 'ignore' });
(async () => {
  let tabs; for (let i = 0; i < 50; i++) { try { tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if (tabs.length) break; } catch (e) { /* not up yet */ } await new Promise(r => setTimeout(r, 200)); }
  const ws = new WebSocket(tabs.find(t => t.type === 'page').webSocketDebuggerUrl); let id = 0; const p = {}; ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && p[d.id]) p[d.id](d); };
  await new Promise(r => ws.onopen = r); const send = (method, params = {}) => new Promise(r => { const i = ++id; p[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
  await send('Page.enable'); await send('Page.navigate', { url }); await new Promise(r => setTimeout(r, 2500));
  const r = await send('Runtime.evaluate', { expression: probe, awaitPromise: true, returnByValue: true, timeout: 120000 });
  ch.kill(); const o = JSON.parse(r.result.result.value); let bad = 0;
  for (const k of Object.keys(LIMITS)) { const ok = o[k] <= LIMITS[k]; if (!ok) bad++; console.log((ok ? 'ok   ' : 'SLOW ') + k.padEnd(18) + o[k] + ' ms (limit ' + LIMITS[k] + ')'); }
  console.log(bad ? 'PERF CHECK FAILED' : 'PERF CHECK PASSED'); process.exit(bad ? 1 : 0);
})();
