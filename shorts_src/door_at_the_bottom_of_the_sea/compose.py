"""Add title, height counter and captions on top of the 3D frames, encode with the sound mix."""
import json, os, re, subprocess, sys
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
f_cap = ImageFont.truetype(SERIF + "CrimsonText-Italic.ttf", 76)

sc = json.load(open("timing.json"))
TITLE = sc[0]["parts"][0][1].replace(",", "")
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


def balanced(d, text, font, maxw):  # same number of lines, as even as possible (no orphan word)
    n = len(wrap(d, text, font, maxw)); w = maxw
    while w > 200 and len(wrap(d, text, font, w - 20)) == n: w -= 20
    return wrap(d, text, font, w)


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
    assert len(sents) == len(s["cues"]), s["id"]
    out = None
    for x, a, b in zip(sents, s["cues"], s["ends"]):
        if a - 0.06 <= t < b + 0.55: out = (x, "n")
    return out


_S = [x['start'] for x in sc]
FLASH = [(_S[4], (205, 245, 255), 0.75)] + [(_S[5] + d, (255, 248, 240), 0.3) for d in (2.22, 3.17, 4.38)] + [(_S[6] + 1.75, (255, 244, 225), 0.3)]


def compose(f):
    T = f / FPS
    s = [x for x in sc if x["start"] <= T + 1e-6][-1]
    t = T - s["start"]
    img = Image.open(f"frames/f{f:05d}.jpg").convert("RGBA")
    img.alpha_composite(SCRIM)
    d = ImageDraw.Draw(img)
    hook = sc[0]["n"] / FPS
    k = sm((T - hook + 0.3) / 0.6)
    if k < 0.5:
        yy = 400
        pn = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(pn).rounded_rectangle([90, 360, W - 90, 752], 60, fill=(14, 18, 40, 150)); img.alpha_composite(pn)
        for ln in balanced(d, TITLE, f_title, 900):
            tshadow(img, (W // 2, yy), ln, f_title, (255, 255, 255), anchor="ma", blur=14, sa=235)
            yy += 104
    if k > 0:
        yy = 110
        for ln in balanced(d, TITLE, f_title_s, 900):
            tshadow(img, (W // 2, yy), ln, f_title_s, (240, 240, 245), anchor="ma", blur=6, sa=190)
            yy += 58
        num, ap = A.counter(T)
        if T < t0 - 0.2:
            pw = int(d.textlength(num, font=f_num) + d.textlength(ap, font=f_unit)) + 84
            pn = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(pn).rounded_rectangle([60, 280, 60 + max(pw, 450), 492], 36, fill=(14, 18, 40, int(212 * k)))
            img.alpha_composite(pn)
        cfade = 1 - sm((T - t0 + 0.2) / 0.2)
        if cfade > 0.5: tshadow(img, (90, 300), A.label(T), f_label, (190, 225, 255), blur=5)
        if cfade > 0.5: tshadow(img, (84, 322), num, f_num, A.color(T), blur=10)
        nw = d.textlength(num, font=f_num)
        if cfade > 0.5: tshadow(img, (84 + nw + 16, 405), ap, f_unit, (255, 230, 190), blur=8)
    if s["id"] not in ("s0",):
        c = caption_now(s, t)
        if c:
            c, who = c
            col = (255, 196, 120) if who == "c" else (255, 255, 255)
            if who == "c":
                c = "“" + c + "”"
            yy = 1520
            for ln in balanced(d, c, f_cap, 920):
                tshadow(img, (W // 2, yy), ln, f_cap, col, anchor="ma", blur=10, sa=240)
                yy += 84
    for st, col, amt in FLASH:
        fl = max(0.0, 1 - abs(T - st) / 0.15)
        if fl > 0:
            img = Image.blend(img, Image.new("RGBA", img.size, col + (255,)), amt * fl)
    if T > t0 - 0.35:
        img = Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 255)), img, sm((t0 - T) / 0.35))
    return img.convert("RGB")


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        for x in sys.argv[2:]:
            compose(int(float(x) * FPS)).save(f"comp_{x}.jpg", quality=88)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", os.environ.get("MIX", "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-maxrate", "12M", "-bufsize", "20M", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-af", "volume=7.5dB,alimiter=limit=0.82:attack=3:release=60:level=false,aresample=48000", "-shortest", sys.argv[1] + ".tmp.mp4"], stdin=subprocess.PIPE)
    for f in range(NF):
        p.stdin.write(compose(f).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        import os; os.replace(sys.argv[1] + ".tmp.mp4", sys.argv[1])
        print("ok", NF)
