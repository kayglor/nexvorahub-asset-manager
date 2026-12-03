# NexvoraHub Asset Manager (standalone)

`index.html` is one self-contained file: open it in a browser. Data stays in the browser.

- `build.py` extracts the asset engine from `../live/app/src/app.html` (the Studio's `aa*` functions and the helpers they need) and joins it to `shell.html`, writing `index.html`. Run `python3 build.py` after any engine change.
- `shell.html` is this app's own interface: Data, Story, Analysis, Advice, Reports.
- `test.js` + `test-case.js`: `node test.js` (example register) or `node test.js --real` (the data-centre files in Downloads). Node is at `~/.local/node/bin`.

Not yet done: own GitHub repo, own domain, CSP and security headers, fonts, licence/contact pages. Images and scanned PDFs are filed as evidence only (no OCR).
