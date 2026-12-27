"""Validate pipeline creation and a single ordinary offscreen draw; never reads a GPU resource."""
import argparse, functools, http.server, json, threading
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--candidate-root',type=Path,required=True);p.add_argument('--browser',type=Path,required=True);a=p.parse_args()
try:from playwright.sync_api import sync_playwright
except ImportError:print('{"status":"ENV_BLOCKED","reason":"Playwright absent"}');raise SystemExit(5)
base=a.candidate_root.resolve()/'examples/triangle'
if not a.browser.is_file():print('{"status":"ENV_BLOCKED","reason":"browser absent"}');raise SystemExit(5)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def do_GET(self):
  if self.path=='/harness':
   self.send_response(200); self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(b'<!doctype html><title>Offscreen harness</title>')
  else: super().do_GET()
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(base)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=str(a.browser.resolve()),args=['--enable-unsafe-webgpu','--enable-unsafe-swiftshader','--use-angle=swiftshader','--ignore-gpu-blocklist'])
  try:
   pg=b.new_page()
   pg.goto(f'http://localhost:{server.server_port}/harness')
   import subprocess
   script=Path(__file__).with_name('offscreen-probe.ts')
   stripped=subprocess.run(['node','--disable-warning=ExperimentalWarning','--input-type=module','-e',"import {stripTypeScriptTypes as strip} from 'node:module';import {readFileSync} from 'node:fs';process.stdout.write(strip(readFileSync(process.argv[1],'utf8')))",str(script)],capture_output=True,text=True,check=True)
   result=pg.evaluate(stripped.stdout,(base/'triangle.wgsl').read_text())
   result['browser']=b.version;print(json.dumps(result));rc={'PASS':0,'FAIL':1,'ENV_BLOCKED':5}[result['status']]
  finally:b.close()
finally:server.shutdown();server.server_close()
raise SystemExit(rc)
