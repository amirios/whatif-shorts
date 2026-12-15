"""Add title, height counter and captions on top of the 3D frames, encode with the sound mix."""
import json, math, os, re, subprocess, sys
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
f_cap = ImageFont.truetype(SERIF + "CrimsonText-Italic.ttf", 74)
f_big = ImageFont.truetype(SERIF + "CrimsonText-SemiBold.ttf", 128)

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
    b = sh.filter(ImageFilter.GaussianBlur(blur)); img.alpha_composite(b); img.alpha_composite(b)
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill, anchor=anchor)


a = np.zeros((H, W), np.float32)
y = np.arange(H)[:, None]
a += np.clip(1 - y / 600, 0, 1) ** 1.2 * 190
a += np.clip((y - 1280) / 640, 0, 1) ** 1.5 * 175
lay = np.zeros((H, W, 4), np.uint8); lay[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
SCRIM = Image.fromarray(lay, "RGBA")


def caption_now(s, t):
    sents = [x for x in re.split(r'(?<=[.?!"])\s+(?=[A-Z"])', s["parts"][0][1]) if x]
    out = None
    for x, c in zip(sents, s["cues"]):
        if t >= c - 0.04: out = (x, t - c)
    return out


yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
RAD = np.sqrt(((xx_ - W / 2) / (W * .62)) ** 2 + ((yy_ - H / 2) / (H * .60)) ** 2)
VIG = np.clip((RAD - .55) / .75, 0, 1) ** 1.6
GRAIN = np.random.default_rng(3).normal(0, 1, (H + 64, W + 64)).astype(np.float32)


def grade(img, T, f):
    """red alarm pulse, vignette, grain, crash flash, colder picture after the landing"""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    if T > A.S[7]:
        g = a.mean(2, keepdims=True); k = .22; a = a * (1 - k) + g * k; a *= np.array([.96, 1.0, 1.05], np.float32)
    a = (a - 118) * 1.07 + 118
    a *= (1 - .5 * VIG)[..., None]
    red = 0 if A.S[1] <= T < A.C[1][1] + .35 or A.KE < T < A.C[5][1] else (.5 + .5 * math.sin(T * 20.1)) * (.75 if T < A.KE else .4 if T < A.S[7] else 0)
    if red: a += (VIG * red * 120)[..., None] * np.array([1, .06, .04], np.float32)
    o = (f * 37) % 64; a += GRAIN[o:o + H, (f * 53) % 64:(f * 53) % 64 + W, None] * 3.2
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def compose(f):
    T = f / FPS
    s = [x for x in sc if x["start"] <= T + 1e-6][-1]
    t = T - s["start"]
    img = grade(Image.open(f"frames/f{f:05d}.jpg"), T, f)
    img.alpha_composite(SCRIM)
    d = ImageDraw.Draw(img)
    hook = sc[0]["n"] / FPS
    k = sm((T - hook + 0.3) / 0.6)
    if k < 0.5:
        ft = ImageFont.truetype(SERIF + "CrimsonText-SemiBold.ttf", 92); lns = wrap(d, TITLE, ft, 950); tw = max(d.textlength(x, font=ft) for x in lns) / 2 + 44; yy = 372
        pn = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(pn).rounded_rectangle([W / 2 - tw, yy - 16, W / 2 + tw, yy + 100 * len(lns) + 26], 46, fill=(10, 12, 28, 175)); img.alpha_composite(pn)
        for ln in lns: tshadow(img, (W // 2, yy), ln, ft, (255, 255, 255), anchor="ma", blur=14, sa=235); yy += 100
    if k > 0:
        yy = 110
        for ln in wrap(d, TITLE, f_title_s, 900):
            tshadow(img, (W // 2, yy), ln, f_title_s, (240, 240, 245), anchor="ma", blur=6, sa=190)
            yy += 58
        num, ap = A.counter(T)
        if True:
            pw = int(d.textlength(num, font=f_num) + d.textlength(ap, font=f_unit)) + 84
            pn = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(pn).rounded_rectangle([60, 280, 60 + max(pw, 450), 492], 36, fill=(14, 18, 40, int(212 * k)))
            img.alpha_composite(pn)
        cfade = 1
        if cfade > 0.5: tshadow(img, (90, 300), A.label(T), f_label, (190, 225, 255), blur=5)
        if cfade > 0.5: tshadow(img, (84, 322), num, f_num, A.color(T), blur=10)
        nw = d.textlength(num, font=f_num)
        if cfade > 0.5: tshadow(img, (84 + nw + 16, 405), ap, f_unit, (255, 230, 190), blur=8)
    if s["id"] != "s0":
        c = caption_now(s, t)
        if c:
            c, age = c
            fnt = f_cap if len(c) > 12 else f_big      # one-word captions hit harder
            pop = 1 + .12 * max(0, 1 - age / .12)
            yy = 1500 if fnt is f_cap else 1480
            ft = ImageFont.truetype(SERIF + ("CrimsonText-Italic.ttf" if fnt is f_cap else "CrimsonText-SemiBold.ttf"), int(fnt.size * pop))
            for ln in wrap(d, c, ft, 920):
                tshadow(img, (W // 2, yy), ln, ft, (255, 190, 120) if c.startswith('"') else (255, 255, 255), anchor="ma", blur=11, sa=250); yy += 86
    for st in [A.S[1], A.C[4][1] - .1]:
        fl = max(0.0, 1 - abs(T - st) / 0.1)
        if fl > 0: img = Image.blend(img, Image.new("RGBA", img.size, (0, 0, 0, 255)), .7 * fl)
    cr = T - A.S[7]
    if 0 <= cr < .7: img = Image.blend(img, Image.new("RGBA", img.size, (255, 250, 240, 255)), max(0, 1 - cr / .55) ** 1.5)
    if T > t0 - 0.1: img = Image.new("RGBA", img.size, (0, 0, 0, 255))
    return img.convert("RGB")


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for x in sys.argv[2:]:
            compose(int(float(x) * FPS)).save(f"comp_{x}.jpg", quality=88)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", os.environ.get("MIX", "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", sys.argv[1] + ".tmp.mp4"], stdin=subprocess.PIPE)
    for f in range(NF):
        p.stdin.write(compose(f).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        import os; os.replace(sys.argv[1] + ".tmp.mp4", sys.argv[1])
        print("ok", NF)
