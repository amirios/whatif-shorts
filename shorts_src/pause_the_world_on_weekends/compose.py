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
f_cap = ImageFont.truetype(SERIF + "CrimsonText-Italic.ttf", 68)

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


sl = np.zeros((H, W, 4), np.uint8); sl[::4, :, 3] = 45; sl[1::4, :, 3] = 25
SCAN = Image.fromarray(sl, "RGBA")


def rewind_fx(img, f):
    rng = np.random.default_rng(f)
    a = np.array(img)
    for _ in range(3):
        y0 = int(rng.integers(0, H - 80)); hgt = int(rng.integers(10, 60)); sh = int(rng.integers(-40, 40))
        a[y0:y0 + hgt] = np.roll(a[y0:y0 + hgt], sh, axis=1)
    y0 = int((f * 37) % H); a[y0:y0 + 6, :, :3] = np.clip(a[y0:y0 + 6, :, :3].astype(int) + 70, 0, 255)
    img = Image.fromarray(a, "RGBA")
    img = Image.blend(img, Image.new("RGBA", img.size, (70, 40, 160, 255)), 0.13)
    img.alpha_composite(SCAN)
    if (f // 8) % 2 == 0:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
        for dx in (0, 46):
            d.polygon([(W - 100 - dx, 320), (W - 100 - dx, 380), (W - 146 - dx, 350)], fill=(0, 0, 0, 200))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
        d = ImageDraw.Draw(img)
        for dx in (0, 46):
            d.polygon([(W - 100 - dx, 320), (W - 100 - dx, 380), (W - 146 - dx, 350)], fill=(255, 255, 255, 255))
        tshadow(img, (W - 96, 392), "REWIND", f_label, (255, 255, 255), anchor="ra", blur=5)
    return img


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
    img.alpha_composite(SCRIM)
    d = ImageDraw.Draw(img)
    hook = sc[0]["n"] / FPS
    k = sm((T - hook + 0.3) / 0.6)
    if k < 0.5:
        yy = 400
        for ln in wrap(d, TITLE, f_title, 900):
            tshadow(img, (W // 2, yy), ln, f_title, (255, 255, 255), anchor="ma", blur=14, sa=235)
            yy += 104
    if k > 0:
        yy = 110
        for ln in wrap(d, TITLE, f_title_s, 900):
            tshadow(img, (W // 2, yy), ln, f_title_s, (240, 240, 245), anchor="ma", blur=6, sa=190)
            yy += 58
        num, ap = A.counter(T)
        cfade = 1 - sm((T - t0 + 0.4) / 0.3)
        if cfade > 0.5: tshadow(img, (90, 300), "W E E K E N D   L E F T", f_label, (190, 225, 255), blur=5)
        if cfade > 0.5: tshadow(img, (84, 322), num, f_num, (255, 110, 110) if A.sinking(T) else (200, 235, 255), blur=10)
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
            for ln in wrap(d, c, f_cap, 900):
                tshadow(img, (W // 2, yy), ln, f_cap, col, anchor="ma", blur=10, sa=240)
                yy += 80
    FZ = sc[1]["start"] + 2.3
    if T >= FZ:  # the world is paused: cool tint + pause badge
        img = Image.blend(img, Image.new("RGBA", img.size, (150, 200, 255, 255)), 0.07 * sm((T - FZ) / 0.3))
        if (T - FZ) % 1.6 < 1.15:
            sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(sh)
            for dx in (0, 30):
                d2.rectangle([W - 140 + dx, 322, W - 124 + dx, 378], fill=(0, 0, 0, 200))
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
            d2 = ImageDraw.Draw(img)
            for dx in (0, 30):
                d2.rectangle([W - 140 + dx, 322, W - 124 + dx, 378], fill=(255, 255, 255, 255))
            tshadow(img, (W - 92, 392), "PAUSED", f_label, (255, 255, 255), anchor="ra", blur=5)
    for st in [x["start"] for x in sc[2:7]] + [FZ]:
        fl = max(0.0, 1 - abs(T - st) / 0.2)
        if fl > 0:
            img = Image.blend(img, Image.new("RGBA", img.size, (255, 248, 240, 255)), 0.3 * fl)
    if T > t0 - 0.6:
        img = Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 255)), img, sm((t0 - T) / 0.6))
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
