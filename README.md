# webgpu-rendering-expert-skill-tests
Public, offline, black-box developer tests for the companion skill. Python 3.11+. Checkout the candidate and this suite independently. Run:
```sh
python tests/public.py --candidate-root ../webgpu-rendering-expert-skill
```
The suite calls the public CLI in a separate process from a temporary directory with Unicode and spaces, constructs its own receipts and corrupts one property at a time. The public route corpus measures known examples only, not blind generalization, hardware or visual correctness.

The optional Playwright browser check serves **only** the candidate's triangle folder on localhost and compares screenshots for clear-only and draw. Pass a browser executable and an external evidence directory; it never downloads a browser or reads a GPU buffer. Exit 5 means the browser/device cannot run the exercise, not that visuals passed.

Run `node tests/device.mjs ../webgpu-rendering-expert-skill` (Node 24+) for W02 pure negotiation and generation tests. Passing these mocks is not actual device recovery. The WebIDL audit and timing-label guard live under the candidate's tools/registry, not in the optional visual harness.

For a render submission without a visible surface: `python tests/offscreen.py --candidate-root ../webgpu-rendering-expert-skill --browser /path/to/chromium`. This test compiles the actual WGSL, creates the actual pipeline and submits one triangle to a 64×64 render attachment. It never inspects those pixels and cannot replace the canvas screenshot comparison.
