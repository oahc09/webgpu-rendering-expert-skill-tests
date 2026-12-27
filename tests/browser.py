"""Optional software-/hardware-labelled visual inspection. Never maps a GPU buffer."""
import argparse, contextlib, functools, http.server, json, tempfile, threading
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--candidate-root',type=Path,required=True);p.add_argument('--browser',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--software',action='store_true');p.add_argument('--headed', action='store_true', help='Use a real compositor window (for example under xvfb-run)');a=p.parse_args()
try:
 from playwright.sync_api import sync_playwright
 from PIL import Image
except ImportError as e: print(json.dumps({'status':'ENV_BLOCKED','reason':str(e)}));raise SystemExit(5)
if not a.browser.is_file():print(json.dumps({'status':'ENV_BLOCKED','reason':'browser executable not found'}));raise SystemExit(5)
root=a.candidate_root.resolve()/'examples/triangle'
if not (root/'index.html').is_file():raise SystemExit('missing candidate')
a.out.mkdir(exist_ok=True,parents=True)
def result(code,**data): print(json.dumps(data));return code
def run():
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
 thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 try:
  with sync_playwright() as pw:
   # Match Chromium's VULKAN_SWIFTSHADER pixel-test mode: both Dawn and compositor use software Vulkan.
   # https://chromium.googlesource.com/chromium/src/+/main/content/test/gpu/gpu_tests/pixel_test_pages.py
   try: b=pw.chromium.launch(executable_path=str(a.browser.resolve()),headless=not a.headed,args=(['--enable-features=Vulkan','--use-angle=swiftshader','--use-vulkan=swiftshader','--use-webgpu-adapter=swiftshader','--disable-vulkan-surface','--enable-unsafe-webgpu'] if a.software else []))
   except Exception as e:return result(5,status='ENV_BLOCKED',reason='browser did not launch: '+str(e).splitlines()[0])
   try:
    page=b.new_page(viewport={'width':520,'height':460},device_scale_factor=1)
    values={}
    for key,query in [('clear','?draw=0'),('triangle','')]:
     page.goto(f'http://localhost:{server.server_port}/'+query)
     el=page.locator('#status');page.wait_for_selector('#status[data-state]',timeout=12000)
     if el.get_attribute('data-state')=='ENV_BLOCKED':return result(5,status='ENV_BLOCKED',reason=el.inner_text())
     if el.get_attribute('data-state')!='QUEUE_COMPLETE':return result(1,status='FAIL',reason=el.inner_text())
     f=a.out/(key+'.png');page.locator('canvas').screenshot(path=str(f))
     with Image.open(f) as im:
      im=im.convert('RGB');values[key]={'center':im.getpixel((192,128)),'corner':im.getpixel((4,4))}
    c,t=values['clear'],values['triangle']
    ok=c['center']==c['corner']==t['corner'] and t['center'][0]>180 and t['center'][0]>t['center'][2]+110
    return result(0 if ok else 1,status='PASS' if ok else 'FAIL',pixels=values,browser=b.version,headed=a.headed,softwareRequested=a.software,physicalGPU='NOT_VERIFIED')
   finally:b.close()
 finally:server.shutdown();server.server_close()
raise SystemExit(run())
