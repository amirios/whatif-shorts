"""Add title, height counter and captions on top of the 3D frames, encode with the sound mix."""
import json, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import alt as A

W, H, FPS = 1080, 1920, 30
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/"
f_title = ImageFont.truetype(SERIF + "CrimsonText-SemiBold.ttf", 96)
f_title_s = ImageFont.truetype(SERIF + "CrimsonText-SemiBold.ttf", 52)
f_num = ImageFont.truetype(SERIF + "CrimsonText-SemiBold.ttf", 160)
f_unit = ImageFont.truetype(SERIF + "CrimsonText-SemiBold.ttf", 64)
f_label = ImageFont.truetype(SERIF + "CrimsonText-Bold.ttf", 36)
f_cap = ImageFont.truetype(SERIF + "CrimsonText-Italic.ttf", 68)

sc = json.load(open("timing.json"))
TITLE = sc[0]["parts"][0][1]
t0 = 0.0
for s in sc:
    s["n"] = int(round(s["dur"] * FPS)); s["start"] = t0; t0 += s["n"] / FPS
NF = int(round(t0 * FPS))


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=font) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = test
    lines.append(cur)
    return lines


def tshadow(img, xy, text, font, fill, anchor="la", blur=8, sa=210):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text(xy, text, font=font, fill=(0, 0, 0, sa), anchor=anchor)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill, anchor=anchor)


a = np.zeros((H, W), np.float32)
y = np.arange(H)[:, None]
a += np.clip(1 - y / 600, 0, 1) ** 1.5 * 140
a += np.clip((y - 1280) / 640, 0, 1) ** 1.5 * 175
lay = np.zeros((H, W, 4), np.uint8); lay[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
SCRIM = Image.fromarray(lay, "RGBA")


yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((xx_ - W / 2) / (W * 0.62)) ** 2 + ((yy_ - H * 0.47) / (H * 0.6)) ** 2)
va = np.clip((_r - 0.82) / 0.2, 0, 1) ** 1.4 * 235
vis = np.zeros((H, W, 4), np.uint8); vis[..., 0] = 8; vis[..., 1] = 14; vis[..., 2] = 30; vis[..., 3] = va.astype(np.uint8)
_streak = np.exp(-((xx_ * 0.8 + yy_ * 0.45 - 520) / 40) ** 2) * np.exp(-((yy_ - 420) / 380) ** 2) * 38
vis[..., :3] = np.where(_streak[..., None] > va[..., None] * 0.2, 255, vis[..., :3]); vis[..., 3] = np.maximum(vis[..., 3], _streak.astype(np.uint8))
VISOR = Image.fromarray(vis, "RGBA")
VIS_IN, VIS_OUT = sc[2]["start"] + 1.6, sc[6]["start"]


def caption_now(s, t):
    out = None
    for p in s["timed"]:
        sents = [x for x in re.split(r"(?<=[.?!])\s+(?=[A-Z])", p["text"]) if x]
        w = [len(x) + 4 for x in sents]
        acc = p["start"]
        for x, wi in zip(sents, w):
            if acc - 0.05 <= t:
                out = (x, p.get("who", "n"))
            acc += p["dur"] * wi / sum(w)
    return out


def compose(f):
    T = f / FPS
    s = [x for x in sc if x["start"] <= T + 1e-6][-1]
    t = T - s["start"]
    img = Image.open(f"frames/f{f:05d}.jpg").convert("RGBA")
    if VIS_IN <= T < VIS_OUT:
        img.alpha_composite(VISOR)
    img.alpha_composite(SCRIM)
    d = ImageDraw.Draw(img)
    hook = sc[0]["n"] / FPS
    k = sm((T - hook + 0.3) / 0.6)
    if k < 1:
        yy = 720
        for ln in wrap(d, TITLE, f_title, 900):
            tshadow(img, (W // 2, yy), ln, f_title, (255, 255, 255), anchor="ma", blur=14, sa=235)
            yy += 104
    if k > 0:
        yy = 110
        for ln in wrap(d, TITLE, f_title_s, 900):
            tshadow(img, (W // 2, yy), ln, f_title_s, (240, 240, 245), anchor="ma", blur=6, sa=190)
            yy += 58
        num, ap = A.counter(T)
        low = A.val(T) < 25
        blinkoff = low and int(T * 4) % 2 == 0
        tshadow(img, (90, 300), "O X Y G E N   ·   R I N G  7", f_label, (255, 120, 110) if low else (120, 220, 255), blur=5)
        ncol = (255, 90, 80) if low else (255, 255, 255)
        if not blinkoff:
            tshadow(img, (84, 322), num, f_num, ncol, blur=10)
            nw = d.textlength(num, font=f_num)
            tshadow(img, (84 + nw + 10, 410), ap, f_unit, ncol, blur=6)
        
    if s["id"] != "s0":
        c = caption_now(s, t)
        if c:
            c, who = c
            col = (255, 196, 120) if who == "c" else (255, 255, 255)
            if who == "c":
                c = "“" + c + "”"
            yy = 1520
            for ln in wrap(d, c, f_cap, 900):
                tshadow(img, (W // 2, yy), ln, f_cap, col, anchor="ma", blur=10, sa=240)
                yy += 80
    for st, col, amt in [(sc[1]["start"], (255, 255, 255), 0.55), (sc[3]["start"], (220, 240, 255), 0.5), (sc[6]["start"], (40, 30, 90), 0.6)]:
        fl = max(0.0, 1 - abs(T - st) / (0.25 if amt > 0.7 else 0.18))
        if fl > 0:
            img = Image.blend(img, Image.new("RGBA", img.size, col + (255,)), amt * fl)
    if A.val(T) < 25 and sc[5]["start"] < T < sc[6]["start"]:
        img = Image.blend(img, Image.new("RGBA", img.size, (255, 30, 30, 255)), 0.12 * (0.5 + 0.5 * np.sin(T * 12.5)))
    if T > t0 - 0.6:
        img = Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 255)), img, sm((t0 - T) / 0.6))
    return img.convert("RGB")


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for x in sys.argv[2:]:
            compose(int(float(x) * FPS)).save(f"comp_{x}.jpg", quality=88)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", sys.argv[1] + ".tmp.mp4"], stdin=subprocess.PIPE)
    for f in range(NF):
        p.stdin.write(compose(f).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        import os; os.replace(sys.argv[1] + ".tmp.mp4", sys.argv[1])
        print("ok", NF)
