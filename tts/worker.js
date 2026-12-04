// Runs Kokoro in a worker so the page stays responsive while it speaks.
import { KokoroTTS, env } from './kokoro.web.js';
env.wasmPaths = new URL('./', import.meta.url).href;
let tts = null;
// The model is stored as 8 MB parts (a single 92 MB upload to GitHub kept timing out); put it back together on request.
const _fetch = self.fetch.bind(self);
// The joined model is kept in the browser's Cache Storage, so it is downloaded once per device; a lock makes the parallel workers wait for the first one instead of each downloading 92 MB.
const stitch = async (url, o) => {
  const bufs = []; for (let i = 0; i < 12; i++) { const r = await _fetch(url + '.part' + String(i).padStart(2, '0'), o); if (!r.ok) return r; bufs.push(await r.arrayBuffer()); }
  return new Response(new Blob(bufs), { status: 200, headers: { 'content-type': 'application/octet-stream' } }); };
self.fetch = async (u, o) => { const url = String((u && u.url) || u); if (!/model_quantized\.onnx$/.test(url)) return _fetch(u, o);
  if (!self.caches || !self.navigator || !navigator.locks) return stitch(url, o); // shortcut: older browsers download it each time
  return navigator.locks.request('nvx-tts-model', async () => { const c = await caches.open('nvx-tts-model-v1'), hit = await c.match(url); if (hit) return hit;
    const r = await stitch(url, o); if (r.ok) { try { await c.put(url, r.clone()); } catch (e) { /* storage full: still use it this time */ } } return r; }); };
self.onmessage = async ({ data: { id, texts, voice, speed } }) => {
  try {
    tts = tts || await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX', { dtype: 'q8', device: 'wasm' });
    for (const t of texts) { const r = await tts.generate(t, { voice, speed: speed || 1 }); self.postMessage({ id, audio: r.audio, sr: r.sampling_rate }, [r.audio.buffer]); }
    self.postMessage({ id, done: true });
  } catch (e) { self.postMessage({ id, err: String((e && e.message) || e) }); }
};
