"""python3 render.py sb [scene ...]          -> PROJ/sb/<scene>.jpg (last frame of each scene)
   python3 render.py anim WI NW [scene ...]  -> PROJ/frames/%06d.jpg at 24 fps (worker WI of NW)
   needs env PROJ (project folder) and SCENES (module name inside PROJ, e.g. women_scenes)"""
import sys, os, asyncio, importlib
from playwright.async_api import async_playwright
KIT = os.path.dirname(os.path.abspath(__file__)); PROJ = os.environ["PROJ"]
sys.path[:0] = [KIT, PROJ]
S = importlib.import_module(os.environ["SCENES"])
FPS = 24
mode = sys.argv[1]
if mode == "anim": wi, nw, only = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
else: wi, nw, only = 0, 1, sys.argv[2:]
sc = S.SCENES; ends = [t for _, t, _ in sc[1:]] + [S.TAG_AT]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        jobs = []
        for (n, t0, fn), t1 in zip(sc, ends):
            if only and n not in only: continue
            if mode == "sb": jobs.append((n, fn, t0, t1, None))
            else:
                f0, f1 = round(t0 * FPS), round(t1 * FPS)
                for c in range(f0, f1, 240): jobs.append((n, fn, t0, t1, (c, min(c + 240, f1))))
        out = os.path.join(PROJ, "sb" if mode == "sb" else "frames"); os.makedirs(out, exist_ok=True)
        for k, (n, fn, t0, t1, rng) in enumerate(jobs):
            if k % nw != wi: continue
            path = os.path.join(KIT, f"_{os.environ['SCENES']}_{wi}_{n}.html"); open(path, "w").write(fn())
            await pg.goto("file://" + path); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(150)
            await pg.evaluate(f"(()=>{{const c=document.getElementById('cam'); if(!c.dataset.keys) c.dataset.keys='{t0},960,540,1;{t1},960,540,1.035';}})()")
            if mode == "sb":
                await pg.evaluate(f"setT({t1 - 0.3})"); await pg.wait_for_timeout(60)
                await pg.screenshot(path=os.path.join(out, f"{n}.jpg"), type="jpeg", quality=85)
            else:
                for f in range(*rng):
                    p_ = os.path.join(out, f"{f:06d}.jpg")
                    if os.path.exists(p_): continue
                    await pg.evaluate(f"setT({f / FPS})")
                    await pg.screenshot(path=p_, type="jpeg", quality=88)
            print(n, flush=True)
        await b.close()
asyncio.run(main())
