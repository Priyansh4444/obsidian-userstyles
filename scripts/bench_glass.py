#!/usr/bin/env python3
"""What each Glass pick costs: GPU busy time and GPU-process CPU per frame, with panels over a moving page at 60 fps.

    python3 scripts/bench_glass.py                 # every pick, one 330x410 menu
    PANELS=8 python3 scripts/bench_glass.py        # eight menus
    SIZE=760x120 python3 scripts/bench_glass.py composer

Linux only: GPU time comes from the DRM counters in /proc/<pid>/fdinfo (i915 and xe). Don't judge a filter by unthrottled
requestAnimationFrame intervals: frames are queued, so those miss nearly all of the GPU work. Needs a Chromium from
Playwright, or CHROME=/path/to/chrome.
"""
import collections, glob, http.server, json, os, subprocess, sys, tempfile, threading, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glass_lens as lens

V = {"none": "brightness(1)", "frosted": "blur(28px) saturate(0.6) brightness(1)", "clear": "blur(9px) saturate(1.8) brightness(1.04)",
     "refracting": lens.css(**lens.ULTRA_MENU), "composer": lens.css(**lens.ULTRA_COMPOSER)}
for extra in filter(None, os.environ.get("EXTRA", "").split(os.pathsep)):     # files holding one backdrop-filter value each
    V[Path(extra).stem] = Path(extra).read_text().strip()
PAGE = """<!doctype html><body style="margin:0;background:#000;overflow:hidden"><style>
#bg{position:absolute;inset:0;will-change:transform}#bg div{position:absolute;width:150px;height:84px;border-radius:8px}
.p{position:absolute;border-radius:14px;background:rgb(0 0 0/.3);backdrop-filter:var(--f)}</style><div id=bg></div><div id=ps></div><script>
const V=__V__,bg=document.getElementById('bg'),ps=document.getElementById('ps');
for(let i=0;i<120;i++){const d=document.createElement('div');d.style.cssText=`left:${(i%12)*160}px;top:${(i/12|0)*100}px;background:linear-gradient(${i*37}deg,hsl(${i*47} 80% 50%),hsl(${i*91} 70% 30%));`;bg.append(d)}
for(let i=0;i<__N__;i++){const d=document.createElement('div');d.className='p';d.style.cssText=`left:${20+(i%4)*350}px;top:${20+(i/4|0)*430}px;width:__W__px;height:__H__px`;ps.append(d)}
let t=0;const raf=()=>new Promise(requestAnimationFrame),post=o=>fetch('/',{method:'POST',body:JSON.stringify(o)});
const step=async()=>{await raf();bg.style.transform=`translateY(${-(t++%100)}px)`};
(async()=>{for(let i=0;i<60;i++)await step();for(let k=0;k<3;k++)for(const n in V){document.body.style.setProperty('--f',V[n]);for(let i=0;i<20;i++)await step();
await post({k:'a'});const s=performance.now();let f=0;while(performance.now()-s<__S__){await step();f++}await post({k:'b',n,f})}post({k:'z'})})()</script>
"""
N=int(os.environ.get("PANELS","1")); W,H_=map(int,os.environ.get("SIZE","330x410").split("x")); SECS=float(os.environ.get("SECS","2.5"))
names=["none"]+sys.argv[1].split(",") if len(sys.argv)>1 else list(V)
HT=PAGE.replace("__V__",json.dumps({n:V[n] for n in names})).replace("__N__",str(N)).replace("__W__",str(W)).replace("__H__",str(H_)).replace("__S__",str(SECS*1000))
def kids(pid):
    out=[pid]
    for p in glob.glob(f"/proc/{pid}/task/*/children"):
        try:
            for c in open(p).read().split(): out+=kids(int(c))
        except OSError: pass
    return out
def sample():
    cl={}; cpu=0
    for pid in kids(proc.pid):
        try: cmd=open(f"/proc/{pid}/cmdline").read()
        except OSError: continue
        if "--type=gpu-process" not in cmd: continue
        f=open(f"/proc/{pid}/stat").read().rsplit(")",1)[1].split(); cpu+=(int(f[11])+int(f[12]))*10
        for fd in glob.glob(f"/proc/{pid}/fdinfo/*"):
            try: t=open(fd).read()
            except OSError: continue
            if "drm-client-id" not in t: continue
            d=dict(l.split(":",1) for l in t.splitlines() if ":" in l); d={k:v.strip() for k,v in d.items()}
            cl[d["drm-client-id"]]=d
    return cl,cpu,time.time()
res=collections.defaultdict(list); done=threading.Event(); st={}
class S(http.server.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.send_header("content-type","text/html"); s.end_headers(); s.wfile.write(HT.encode())
    def do_POST(s):
        m=json.loads(s.rfile.read(int(s.headers["content-length"]))); x=sample()
        if m["k"]=="a": st["s"]=x
        elif m["k"]=="b":
            a=st["s"]; g=0
            for i,d in x[0].items():
                o=a[0].get(i,{})
                if "drm-engine-render" in d: g+=(int(d["drm-engine-render"].split()[0])-int(o.get("drm-engine-render","0").split()[0]))/1e6
                elif "drm-cycles-rcs" in d:
                    dt=int(d["drm-total-cycles-rcs"])-int(o.get("drm-total-cycles-rcs",d["drm-total-cycles-rcs"])); dc=int(d["drm-cycles-rcs"])-int(o.get("drm-cycles-rcs","0"))
                    if dt: g+=dc/dt*(x[2]-a[2])*1000
            res[m["n"]].append((g/m["f"],(x[1]-a[1])/m["f"],m["f"]/(x[2]-a[2])))
        else: done.set()
        s.send_response(200); s.end_headers()
    def log_message(s,*a): pass
h=http.server.ThreadingHTTPServer(("127.0.0.1",0),S); threading.Thread(target=h.serve_forever,daemon=True).start()
C=os.environ.get("CHROME") or sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/*/chrome")))[-1]
profile=tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
proc=subprocess.Popen([C,"--headless=new","--no-first-run",f"--user-data-dir={profile.name}","--ignore-gpu-blocklist","--use-angle=gl-egl","--force-device-scale-factor=1.3333","--window-size=1440,900",f"http://127.0.0.1:{h.server_port}/"],stderr=subprocess.DEVNULL)
ok=done.wait(len(names)*3*(SECS+.6)+25); proc.terminate(); proc.wait(10)
med=lambda l:sorted(l)[len(l)//2]
for n in names:
    if res[n]: g,c,f=(med([r[i] for r in res[n]]) for i in range(3)); print(f"{n:18s} GPU {g:6.2f} ms/frame   gpu-process CPU {c:5.2f} ms/frame   {f:5.1f} fps")
