"""'What if your cat could suddenly talk?' - cozy cinematic short."""
import json, math, os, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/"
f_title = ImageFont.truetype(SERIF + "CrimsonText-SemiBold.ttf", 92)
f_title_s = ImageFont.truetype(SERIF + "CrimsonText-SemiBold.ttf", 52)
f_num = ImageFont.truetype(SERIF + "CrimsonText-SemiBold.ttf", 150)
f_label = ImageFont.truetype(SERIF + "CrimsonText-Bold.ttf", 36)
f_cap = ImageFont.truetype(SERIF + "CrimsonText-Italic.ttf", 66)
f_who = ImageFont.truetype(SERIF + "CrimsonText-Bold.ttf", 32)
AMBER = (255, 196, 120)

scenes = json.load(open("timing.json"))
TITLE = scenes[0]["parts"][0][1]
T0 = 0.0
for s in scenes:
    s["n"] = int(round(s["dur"] * FPS)); s["start"] = T0; T0 += s["n"] / FPS


def sm(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def glow(img, box, color, blur, shape="ellipse"):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    (d.ellipse if shape == "ellipse" else d.rectangle)(box, fill=color)
    lay = lay.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(lay)


def vgrad(c1, c2, h=H, w=W):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c1)[None, None] * (1 - y) + np.array(c2)[None, None] * y
    a = np.repeat(a, w, axis=1)
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


# ---------------- cat drawing ----------------
def cat_sit(img, cx, by, s, col, eyes=0.0, tail=0.0, blink=1.0, rim=None, ear_twitch=0.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # tail
    pts = []
    for i in range(30):
        u = i / 29
        x = cx + s * (0.55 + 0.75 * u)
        y = by - s * 0.05 - s * 0.9 * u ** 1.6 + math.sin(u * 3 + tail) * s * 0.12 * u
        pts.append((x, y))
    d.line(pts, fill=col, width=int(s * 0.16), joint="curve")
    d.ellipse((pts[-1][0] - s * 0.08, pts[-1][1] - s * 0.08, pts[-1][0] + s * 0.08, pts[-1][1] + s * 0.08), fill=col)
    # body
    d.ellipse((cx - s * 0.75, by - s * 1.55, cx + s * 0.75, by + s * 0.05), fill=col)
    d.ellipse((cx - s * 0.55, by - s * 2.05, cx + s * 0.45, by - s * 0.9), fill=col)  # chest
    # head
    hx, hy = cx - s * 0.08, by - s * 2.3
    d.ellipse((hx - s * 0.55, hy - s * 0.48, hx + s * 0.55, hy + s * 0.45), fill=col)
    et = ear_twitch * s * 0.08
    d.polygon([(hx - s * 0.52, hy - s * 0.1), (hx - s * 0.45, hy - s * 0.95 - et), (hx - s * 0.08, hy - s * 0.4)], fill=col)
    d.polygon([(hx + s * 0.52, hy - s * 0.1), (hx + s * 0.45, hy - s * 0.95), (hx + s * 0.08, hy - s * 0.4)], fill=col)
    if rim:
        lay2 = lay.filter(ImageFilter.GaussianBlur(s * 0.06))
        rimlay = Image.new("RGBA", img.size, rim)
        rimlay.putalpha(lay2.getchannel("A").point(lambda a: int(a * 0.55)))
        img.alpha_composite(rimlay.filter(ImageFilter.GaussianBlur(s * 0.05)))
    img.alpha_composite(lay)
    if eyes > 0:
        for ex in (hx - s * 0.22, hx + s * 0.22):
            ey = hy + s * 0.02
            glow(img, (ex - s * 0.2, ey - s * 0.2, ex + s * 0.2, ey + s * 0.2), (170, 255, 150, int(120 * eyes)), s * 0.08)
            ImageDraw.Draw(img).ellipse((ex - s * 0.1, ey - s * 0.08 * blink, ex + s * 0.1, ey + s * 0.08 * blink), fill=(200, 255, 170, int(255 * eyes)))
            ImageDraw.Draw(img).ellipse((ex - s * 0.025, ey - s * 0.07 * blink, ex + s * 0.025, ey + s * 0.07 * blink), fill=(10, 20, 10, int(255 * eyes)))


def cat_curl(img, cx, cy, s, col, breathe):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    b = 1 + 0.03 * breathe
    d.ellipse((cx - s * 1.3, cy - s * 0.6 * b, cx + s * 1.3, cy + s * 0.55), fill=col)
    d.ellipse((cx + s * 0.45, cy - s * 0.75 * b, cx + s * 1.35, cy + s * 0.2), fill=col)  # head
    d.polygon([(cx + s * 0.6, cy - s * 0.5), (cx + s * 0.7, cy - s * 1.1), (cx + s * 0.95, cy - s * 0.65)], fill=col)
    d.polygon([(cx + s * 1.0, cy - s * 0.6), (cx + s * 1.25, cy - s * 1.05), (cx + s * 1.3, cy - s * 0.4)], fill=col)
    d.arc((cx - s * 1.5, cy - s * 0.2, cx + s * 0.9, cy + s * 0.95), 20, 170, fill=col, width=int(s * 0.22))
    img.alpha_composite(lay)


def cat_close(img, t, blink):
    cx, cy, s = W / 2, 980, 420
    col = (14, 12, 22, 255)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse((cx - s * 1.5, cy + s * 0.3, cx + s * 1.5, cy + s * 2.6), fill=col)  # body
    d.ellipse((cx - s, cy - s * 0.85, cx + s, cy + s * 0.8), fill=col)
    d.polygon([(cx - s * 0.95, cy - s * 0.2), (cx - s * 0.8, cy - s * 1.55), (cx - s * 0.2, cy - s * 0.75)], fill=col)
    d.polygon([(cx + s * 0.95, cy - s * 0.2), (cx + s * 0.8, cy - s * 1.55), (cx + s * 0.2, cy - s * 0.75)], fill=col)
    rl = lay.filter(ImageFilter.GaussianBlur(20))
    rim = Image.new("RGBA", img.size, (140, 170, 255, 0))
    rim.putalpha(rl.getchannel("A").point(lambda a: int(a * 0.5)))
    img.alpha_composite(rim.filter(ImageFilter.GaussianBlur(25)))
    img.alpha_composite(lay)
    for ex in (cx - s * 0.4, cx + s * 0.4):
        ey = cy - s * 0.05
        glow(img, (ex - 130, ey - 110, ex + 130, ey + 110), (190, 255, 160, 70), 50)
        ImageDraw.Draw(img).ellipse((ex - 85, ey - 70 * blink, ex + 85, ey + 70 * blink), fill=(205, 245, 150))
        ImageDraw.Draw(img).ellipse((ex - 22, ey - 62 * blink, ex + 22, ey + 62 * blink), fill=(12, 16, 10))
        ImageDraw.Draw(img).ellipse((ex + 20, ey - 40 * blink, ex + 42, ey - 18 * blink), fill=(255, 255, 255, 220))
    # nose + whiskers
    d2 = ImageDraw.Draw(img)
    d2.polygon([(cx - 22, cy + s * 0.32), (cx + 22, cy + s * 0.32), (cx, cy + s * 0.4)], fill=(60, 45, 60))
    for sgn in (-1, 1):
        for k in range(3):
            d2.line((cx + sgn * 60, cy + s * 0.42 + k * 18, cx + sgn * (380 + 20 * math.sin(t + k)), cy + s * 0.3 + k * 45), fill=(120, 130, 170, 140), width=3)


# ---------------- sets (static bases, cached) ----------------
random.seed(2)
CITY = [(random.uniform(250, 830), random.uniform(560, 1250), random.uniform(10, 34), random.choice([(255, 190, 110), (255, 220, 160), (120, 170, 255), (255, 120, 140)])) for _ in range(60)]
DROPS = [(random.uniform(250, 830), random.uniform(500, 1300), random.uniform(3, 8)) for _ in range(70)]
STREAKS = [(random.uniform(250, 830), random.uniform(0, 1), random.uniform(0.25, 0.6)) for _ in range(25)]
_cache = {}


def base(name):
    if name in _cache:
        return _cache[name]
    if name == "window":
        img = vgrad((10, 12, 30), (4, 5, 14))
        d = ImageDraw.Draw(img)
        glow(img, (120, 380, 960, 1420), (60, 80, 150, 140), 120)
        out = vgrad((25, 30, 70), (40, 30, 70), 900, 600)
        img.paste(out, (240, 450))
        for x, y, r, c in CITY:
            glow(img, (x - r, y - r, x + r, y + r), c + (150,), r * 0.7)
        d = ImageDraw.Draw(img)
        d.rectangle((220, 430, 860, 1370), outline=(20, 18, 34), width=36)
        d.rectangle((530, 430, 550, 1370), fill=(20, 18, 34))
        d.rectangle((150, 1360, 930, 1420), fill=(28, 24, 40))  # sill
        d.rectangle((0, 1420, W, H), fill=(8, 8, 16))
    elif name == "kitchen":
        img = vgrad((250, 205, 160), (200, 140, 100))
        d = ImageDraw.Draw(img)
        glow(img, (520, 300, 980, 900), (255, 240, 200, 200), 60, "rect")
        d.rectangle((560, 340, 940, 860), outline=(220, 160, 110), width=20)
        d.rectangle((0, 1250, W, H), fill=(150, 95, 70))
        d.rectangle((0, 1235, W, 1260), fill=(120, 75, 55))
        glow(img, (300, 1270, 1000, 1500), (255, 230, 180, 120), 50)
    elif name == "sofa":
        img = vgrad((95, 70, 120), (220, 130, 110))
        d = ImageDraw.Draw(img)
        glow(img, (650, 250, 1100, 800), (255, 190, 130, 160), 90)
        d.rounded_rectangle((60, 1050, 1020, 1450), radius=60, fill=(70, 45, 75))
        d.rounded_rectangle((20, 950, 240, 1450), radius=70, fill=(60, 38, 66))
        d.rounded_rectangle((840, 950, 1060, 1450), radius=70, fill=(60, 38, 66))
        d.rectangle((0, 1450, W, H), fill=(50, 32, 50))
        d.ellipse((380, 380, 700, 700), fill=(240, 225, 210), outline=(60, 40, 60), width=14)
    elif name == "phone":
        img = vgrad((8, 10, 24), (3, 3, 10))
    elif name == "sunbeam":
        img = vgrad((235, 200, 150), (190, 140, 100))
        d = ImageDraw.Draw(img)
        d.rectangle((0, 1200, W, H), fill=(170, 115, 80))
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([(300, 0), (700, 0), (1080, 1500), (200, 1700)], fill=(255, 245, 210, 110))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(50)))
        d = ImageDraw.Draw(img)
        d.rectangle((90, 300, 450, 800), fill=(250, 235, 200), outline=(200, 150, 110), width=18)
    elif name == "chest":
        img = vgrad((10, 12, 28), (6, 6, 16))
        glow(img, (-200, -200, 700, 900), (90, 110, 190, 110), 150)
        d = ImageDraw.Draw(img)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse((-300, 1500, 1400, 2600), fill=(40, 42, 70, 255))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8)))
    _cache[name] = img
    return img


def set_window(img, t, T, s_id, speaking):
    d = ImageDraw.Draw(img)
    for x, y0, sp in STREAKS:
        y = 450 + ((y0 + T * sp) % 1) * 920
        d.line((x, y, x - 4, y + 60), fill=(200, 210, 255, 70), width=3)
    for x, y, r in DROPS:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 210, 255, 60))
    eyes = 1.0
    blink = 0.12 if (T % 4.3) < 0.15 else 1.0
    cat_sit(img, 400, 1365, 150, (6, 6, 12, 255), eyes=eyes, tail=T * 1.3, blink=blink, rim=(120, 150, 255, 255), ear_twitch=math.sin(T * 7) if speaking else 0)
    if speaking:
        for i in range(3):
            ph = (T * 0.8 + i / 3) % 1
            r = 120 + ph * 260
            d.arc((360 - r, 1010 - r, 360 + r, 1010 + r), 300, 360, fill=(255, 200, 130, int(110 * (1 - ph))), width=4)


def set_kitchen(img, t, T):
    d = ImageDraw.Draw(img)
    random.seed(5)
    for i in range(30):
        x = random.uniform(500, 1000) + 20 * math.sin(T * 0.5 + i)
        y = (random.uniform(300, 1200) - T * 15) % 1000 + 250
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 250, 230, 120))
    # bowl, half empty
    d.ellipse((600, 1290, 860, 1350), fill=(90, 130, 170))
    d.chord((600, 1240, 860, 1400), 0, 180, fill=(70, 110, 150))
    random.seed(6)
    for i in range(9):
        x = random.uniform(640, 820); y = random.uniform(1300, 1325)
        d.ellipse((x - 9, y - 7, x + 9, y + 7), fill=(150, 90, 50))
    tilt = math.sin(T * 2) * 0.3
    cat_sit(img, 360, 1330, 135, (55, 38, 40, 255), eyes=0, tail=T * 1.5, rim=(255, 220, 170, 255), ear_twitch=tilt)


def set_sofa(img, t, T):
    d = ImageDraw.Draw(img)
    cx, cy = 540, 540
    m = (T * 30) % 360
    for ang, ln, w in ((m, 120, 8), (m / 12 + 200, 85, 12)):
        a = math.radians(ang - 90)
        d.line((cx, cy, cx + ln * math.cos(a), cy + ln * math.sin(a)), fill=(60, 40, 60), width=w)
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(60, 40, 60))
    cat_sit(img, 160, 960, 95, (30, 18, 32, 255), eyes=0.9, tail=T, blink=1, rim=(255, 180, 130, 255))


def set_phone(img, t, T):
    d = ImageDraw.Draw(img)
    glow(img, (180, 560, 900, 1500), (120, 170, 255, 90), 120)
    d.rounded_rectangle((330, 640, 750, 1400), radius=50, fill=(20, 22, 30))
    d.rounded_rectangle((348, 658, 732, 1382), radius=40, fill=(170, 200, 255))
    for i in range(6):
        y = 700 + i * 110 - (T * 40) % 110
        d.rounded_rectangle((375, y, 705, y + 80), radius=14, fill=(210, 225, 255))
    k = sm(t / 1.5)
    # cat peeking from the right edge, lit by the screen
    cat_sit(img, 1080 + 260 - k * 240, 1240, 170, (12, 14, 26, 255), eyes=1.0, tail=T, blink=1 if (T % 3) > 0.15 else 0.1, rim=(150, 180, 255, 255))


def set_sunbeam(img, t, T, dur):
    d = ImageDraw.Draw(img)
    cat_curl(img, 540, 1420, 170, (120, 70, 50, 255), math.sin(T * 2.2))
    for i in range(3):
        ph = (T * 0.5 + i / 3) % 1
        x, y = 780 + ph * 60, 1150 - ph * 260
        d.text((x, y), "z", font=f_label, fill=(90, 60, 50, int(220 * (1 - ph))))
    if 0.3 * dur < t < 0.6 * dur and int(t * 9) % 3 == 0:  # camera flashes outside
        glow(img, (90, 300, 450, 800), (255, 255, 255, 230), 30, "rect")


def set_chest(img, t, T):
    blink = 0.1 if (T % 3.6) < 0.18 else (0.55 if T % 7 < 1.2 else 1.0)  # slow "cat kiss" blink
    cat_close(img, T, blink)


# ---------------- text ----------------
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


def mins(clock):
    hm, ap = clock.split()
    h, m = map(int, hm.split(":"))
    return (h % 12 + (12 if ap == "PM" else 0)) * 60 + m


def fmt(mn):
    h, m = divmod(int(mn) % 1440, 60)
    return f"{(h % 12) or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"


def caption_now(s, t):
    out = None
    for p in s["timed"]:
        sents = [x for x in re.split(r"(?<=[.?!])\s+(?=[A-Z])", p["text"]) if x]
        w = [len(x) + 4 for x in sents]
        acc = p["start"]
        for x, wi in zip(sents, w):
            if acc - 0.05 <= t:
                out = (p["who"], x)
            acc += p["dur"] * wi / sum(w)
    return out


def overlay(img, T, s, t, i):
    d = ImageDraw.Draw(img)
    hook = scenes[0]["n"] / FPS
    k = sm((T - hook + 0.3) / 0.6)
    if k < 1:
        y = 700
        for ln in wrap(d, TITLE, f_title, 900):
            tshadow(img, (W // 2, y), ln, f_title, (255, 255, 255), anchor="ma", blur=12, sa=230)
            y += 100
    if k > 0:
        y = 110
        for ln in wrap(d, TITLE, f_title_s, 900):
            tshadow(img, (W // 2, y), ln, f_title_s, (240, 240, 245), anchor="ma", blur=6, sa=190)
            y += 58
        # day + ticking clock
        prev = scenes[i - 1] if i else s
        tt = sm(t / 0.8)
        a_m = mins(prev["clock"]) + (prev["day"] - 1) * 1440
        b_m = mins(s["clock"]) + (s["day"] - 1) * 1440
        cur = a_m + (b_m - a_m) * tt
        day = int(cur // 1440) + 1
        tshadow(img, (90, 290), f"D A Y   {day}", f_label, (255, 220, 170), blur=5)
        tshadow(img, (84, 315), fmt(cur), f_num, (255, 255, 255), blur=10)
    if s["id"] != "s0":
        c = caption_now(s, t)
        if c:
            who, txt = c
            if who == "c":
                txt = "“" + txt + "”"
            lines = wrap(d, txt, f_cap, 900)
            y = 1530
            if who == "c":
                tshadow(img, (W // 2, y - 50), "Y O U R   C A T", f_who, AMBER, anchor="ma", blur=5)
            for ln in lines:
                tshadow(img, (W // 2, y), ln, f_cap, AMBER if who == "c" else (255, 255, 255), anchor="ma", blur=10, sa=240)
                y += 78


_scr = []


def scrim():
    if not _scr:
        a = np.zeros((H, W), np.float32)
        y = np.arange(H)[:, None]
        a += np.clip(1 - y / 560, 0, 1) ** 1.5 * 150
        a += np.clip((y - 1300) / 620, 0, 1) ** 1.5 * 170
        lay = np.zeros((H, W, 4), np.uint8)
        lay[..., 3] = np.clip(a, 0, 255).astype(np.uint8).repeat(W, axis=1) if a.shape[1] == 1 else np.clip(a, 0, 255).astype(np.uint8)
        _scr.append(Image.fromarray(lay, "RGBA"))
    return _scr[0]


def speaking_cat(s, t):
    return any(p["who"] == "c" and p["start"] <= t <= p["start"] + p["dur"] for p in s["timed"])


def frame(T):
    i = max(j for j, x in enumerate(scenes) if x["start"] <= T + 1e-6)
    s = scenes[i]
    t = T - s["start"]
    img = base(s["set"]).copy()
    st = s["set"]
    if st == "window":
        set_window(img, t, T, s["id"], speaking_cat(s, t))
    elif st == "kitchen":
        set_kitchen(img, t, T)
    elif st == "sofa":
        set_sofa(img, t, T)
    elif st == "phone":
        set_phone(img, t, T)
    elif st == "sunbeam":
        set_sunbeam(img, t, T, s["dur"])
    elif st == "chest":
        set_chest(img, t, T)
    img.alpha_composite(scrim())
    overlay(img, T, s, t, i)
    # soft fade between sets
    prev_set = scenes[i - 1]["set"] if i else st
    if prev_set != st and t < 0.35:
        img = Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 255)), img, sm(t / 0.35))
    if i == len(scenes) - 1 and t > s["dur"] - 0.6:
        img = Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 255)), img, sm((s["dur"] - t) / 0.6))
    return img.convert("RGB")




def render_scene(s):
    tmp = f"scenes/{s['id']}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(s["n"]):
        p.stdin.write(frame(s["start"] + k / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"scenes/{s['id']}.mp4")
    print("done", s["id"], flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [frame(T).resize((270, 480)) for T in ts]
        sheet = Image.new("RGB", (270 * min(5, len(ims)), 480 * ((len(ims) + 4) // 5)))
        for j, im in enumerate(ims):
            sheet.paste(im, ((j % 5) * 270, (j // 5) * 480))
        sheet.save("sheet.jpg")
    else:
        for s in scenes:
            if s["id"] in sys.argv[2:]:
                render_scene(s)
