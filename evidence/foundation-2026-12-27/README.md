# Foundation observations, 2026-12-27
This is a public reproducibility record, not a release signature. Candidate 4c3b91cb0845557ac8e73d5a34024e82cb453a1e; test code 60d8aafdd159a9c2b497ad5dde77c2c970c78817. Evidence was appended separately so its own commit cannot self-reference.

- Offline: 80 known prompts and 80 mandatory hard-rule pointers; five deliberately corrupted receipts rejected and one valid control accepted. No blind generalization claim.
- WebIDL: exact W3C dated source, 207 top-level declarations via webidl2@24.5.0. Removing GPUQueue fails audit with its name. This is not total member or CTS coverage.
- W01: Chromium 152 software path compiled the WGSL, created the pipeline and submitted one real three-vertex draw to an offscreen 64×64 attachment; queue completed without validation error. No texture contents were read.
- Visible canvas: neither Chromium 143 nor 152 produced output to compare in this environment. On 152 the first compositor error named a missing SharedImageBackingFactory for the canvas swap texture. A working offscreen pipeline does not clear this gate.
- W02: pure negotiation and generation ownership tests only. A model of stale callbacks is not actual hardware recovery.
- For the browser cases, browser-runtime means the extracted @sparticuz/chromium@152.0.0 (Chromium 152.0.7977.0); browser143 means @sparticuz/chromium@143.0.4 (Chromium 143.0.7499.0), each using its matching SwiftShader. No binaries are bundled. Python 3.12.16, Node 24.24.0. The suite did not use hosted CI.

`receipt.json` records both passes and failed render attempts. Verifying its integrity must not be interpreted as eight passed gates. For the extraction audit, developer-tools/snapshot.mjs was a byte-for-byte working copy of the candidate's tools/registry/snapshot.mjs for local dependency resolution; reference.idl was the extracted dated WebIDL and mutated-index.json had only the interface GPUQueue entry removed.
