"""Drive scene.html in headless Chrome and write JPEG frames: capture.py <from_frame> <to_frame> | preview t1 t2 ..."""
import base64, json, sys, subprocess, time, os
from playwright.sync_api import sync_playwright

FPS = 30
sc = json.load(open("timing.json"))
starts, t0 = [], 0.0
for s in sc:
    starts.append(t0); t0 += int(round(s["dur"] * FPS)) / FPS
TOTAL = t0
CUES = [[starts[i] + c for c in s['cues']] for i, s in enumerate(sc)]

srv = subprocess.Popen([sys.executable, "-m", "http.server", os.environ.get("PORT", "8765"), "--bind", "127.0.0.1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) if not os.environ.get("NOSERVE") else None
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.on("console", lambda m: print("console:", m.text) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: print("pageerror:", e))
        pg.goto(f"http://127.0.0.1:{os.environ.get('PORT', '8765')}/scene.html")
        pg.wait_for_function("window.ready === true", timeout=120000)
        pg.evaluate("([s,t,c]) => window.setup(s,t,c)", [starts, TOTAL, CUES])
        if sys.argv[1] == "shots": print(pg.evaluate("window.SHOTS.map(a=>a[0]+' '+a[1].toFixed(2)).join(', ')"))
        elif sys.argv[1] == "dbgtex": open("tex.jpg", "wb").write(base64.b64decode(pg.evaluate("window.dbgTex(0)").split(",")[1]))
        elif sys.argv[1] == "preview":
            for tt in sys.argv[2:]:
                d = pg.evaluate(f"window.renderAt({float(tt)})")
                open(f"prev_{float(tt):06.2f}.jpg", "wb").write(base64.b64decode(d.split(",")[1]))
        else:
            a, z = int(sys.argv[1]), int(sys.argv[2])
            t_start = time.time()
            for f in range(a, min(z, int(round(TOTAL * FPS)))):
                d = pg.evaluate(f"window.renderAt({f / FPS})")
                open(f"frames/f{f:05d}.jpg", "wb").write(base64.b64decode(d.split(",")[1]))
                if f % 100 == 0:
                    print(f, round(time.time() - t_start, 1), flush=True)
        b.close()
finally:
    if srv:
        srv.terminate()
