// Runs Kokoro in a worker so the page stays responsive while it speaks.
import { KokoroTTS, env } from './kokoro.web.js';
env.wasmPaths = new URL('./', import.meta.url).href;
let tts = null;
self.onmessage = async ({ data: { id, texts, voice } }) => {
  try {
    tts = tts || await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX', { dtype: 'q8', device: 'wasm' });
    for (const t of texts) { const r = await tts.generate(t, { voice }); self.postMessage({ id, audio: r.audio, sr: r.sampling_rate }, [r.audio.buffer]); }
    self.postMessage({ id, done: true });
  } catch (e) { self.postMessage({ id, err: String((e && e.message) || e) }); }
};
