// Runs Kokoro in a worker so the page stays responsive while it speaks.
import { KokoroTTS, env } from './kokoro.web.js';
env.wasmPaths = new URL('./', import.meta.url).href;
let tts = null;
// The model is stored as 8 MB parts (a single 92 MB upload to GitHub kept timing out); put it back together on request.
const _fetch = self.fetch.bind(self);
self.fetch = async (u, o) => { const url = String((u && u.url) || u); if (!/model_quantized\.onnx$/.test(url)) return _fetch(u, o);
  const bufs = []; for (let i = 0; i < 12; i++) { const r = await _fetch(url + '.part' + String(i).padStart(2, '0'), o); if (!r.ok) return r; bufs.push(await r.arrayBuffer()); }
  return new Response(new Blob(bufs), { status: 200, headers: { 'content-type': 'application/octet-stream' } }); };
self.onmessage = async ({ data: { id, texts, voice } }) => {
  try {
    tts = tts || await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX', { dtype: 'q8', device: 'wasm' });
    for (const t of texts) { const r = await tts.generate(t, { voice }); self.postMessage({ id, audio: r.audio, sr: r.sampling_rate }, [r.audio.buffer]); }
    self.postMessage({ id, done: true });
  } catch (e) { self.postMessage({ id, err: String((e && e.message) || e) }); }
};
