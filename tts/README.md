# Self-hosted voice (Kokoro-82M)

Open-source text-to-speech run in the visitor's browser; nothing is sent to a third party. All files are served from this folder.

- `kokoro.web.js`: kokoro-js 1.2.1 (Apache-2.0, includes transformers.js and phonemizer). Two lines patched: the model host and the voice-file URL now point at `tts/models/` here instead of huggingface.co.
- `ort-wasm-simd-threaded.jsep.*`: ONNX Runtime Web files from @huggingface/transformers 3.5.1 (MIT).
- `models/onnx-community/Kokoro-82M-v1.0-ONNX/`: the quantised model (Apache-2.0) and two voices: `af_heart` (female), `am_michael` (male).

Limits: about 100 MB on first use (then cached by the browser); runs on one CPU thread, so a 3-minute video takes a few minutes to voice. To add a voice, copy its `.bin` from the same Hugging Face repo into `voices/`.
