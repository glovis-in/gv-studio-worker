"""Global Vision Studio — दृश्य-इंजन: JSON विवरण से स्टिकमैन/फ़ोन-ऐप वीडियो के दृश्य बनाता है (हिंदी + अंग्रेज़ी)।"""
import math, os, re, subprocess
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_R = os.path.join(HERE, "assets", "fonts", "FreeSans.ttf")
FONT_B = os.path.join(HERE, "assets", "fonts", "FreeSansBold.ttf")
CY = (0.22, 0.82, 0.91); WH = (1, 1, 1); NV = (0.02, 0.07, 0.18); SOFT = (0.8, 0.9, 1)
GREEN = (0.2, 0.85, 0.5); YEL = (1, 0.8, 0.3); PINK = (1, 0.4, 0.5)
COLORS = {"green": GREEN, "yellow": YEL, "cyan": CY, "pink": PINK, "white": WH}
MIN_DUR = {"problem": 6.5, "phone": 8.5, "stats": 6.5, "cards": 6.5, "end": 5.5}


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def seg(t, a, b):
    return ease((t - a) / (b - a)) if b > a else (1.0 if t >= a else 0.0)


# ---------------- टेक्स्ट (PIL + raqm: हिंदी के संयुक्ताक्षर सही) ----------------
_fonts, _surf = {}, {}
_BAD = re.compile("[\U00010000-\U0010ffff✓✔✅️‍]")


def clean(s):
    return _BAD.sub("", str(s)).strip()


def font(size, bold=True):
    k = (int(size), bold)
    if k not in _fonts:
        try:
            _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT_R, int(size), layout_engine=ImageFont.Layout.RAQM)
        except Exception:
            _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT_R, int(size))
    return _fonts[k]


def tw(s, size, bold=True):
    l, t, r, b = font(size, bold).getbbox(clean(s), anchor="ls"); return r - l


def _surface(s, size, col, bold):
    key = (s, int(size), tuple(col), bold)
    if key in _surf:
        return _surf[key]
    f = font(size, bold)
    l, t, r, b = f.getbbox(s, anchor="ls"); pad = 12
    w, h = max(1, r - l + 2 * pad), max(1, b - t + 2 * pad)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), s, font=f, fill=255, anchor="ls")
    a = np.asarray(m, dtype=np.float32) / 255.0
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[..., 0] = (col[2] * 255 * a); arr[..., 1] = (col[1] * 255 * a); arr[..., 2] = (col[0] * 255 * a); arr[..., 3] = (255 * a)
    sf = cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)
    if len(_surf) > 600:
        _surf.clear()
    _surf[key] = (sf, l, t, pad, w - 2 * pad)
    return _surf[key]


def text(c, s, x, y, size, col=WH, bold=True, align="c", maxw=None):
    s = clean(s)
    if not s:
        return 0
    if maxw:
        while size > 18 and tw(s, size, bold) > maxw:
            size -= 2
    sf, l, t, pad, w = _surface(s, size, col, bold)
    px = x - w / 2 if align == "c" else (x if align == "l" else x - w)
    c.set_source_surface(sf, px - pad, y + t - pad); c.paint(); c.new_path()
    return w


def wrap(s, size, maxw, bold=True):
    words, lines, cur = clean(s).split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(t, size, bold) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines


def para(c, s, x, y, size, col=WH, bold=True, maxw=900, lh=1.25, align="c", maxlines=3):
    """लपेटकर टेक्स्ट; अंतिम पंक्ति की नीचे की y लौटाता है।"""
    lines = wrap(s, size, maxw, bold)
    while len(lines) > maxlines and size > 26:
        size -= 4; lines = wrap(s, size, maxw, bold)
    for i, ln in enumerate(lines[:maxlines]):
        text(c, ln, x, y + i * size * lh, size, col, bold, align)
    return y + (min(len(lines), maxlines) - 1) * size * lh


def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()


def ind(n):
    s = str(int(n))
    if len(s) <= 3:
        return s
    h, r, p = s[-3:], s[:-3], []
    while len(r) > 2:
        p.insert(0, r[-2:]); r = r[:-2]
    if r:
        p.insert(0, r)
    return ",".join(p + [h])


# ---------------- स्टिकमैन ----------------
def stick(c, x, y, s=1.0, la=20, ra=-20, ll=12, rl=-12, mood=1, col=WH, lean=0):
    c.set_source_rgb(*col); c.set_line_width(9 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    hip = (x + lean * s, y - 110 * s); sh = (x + lean * s * 1.6, y - 250 * s)

    def limb(p, ang, L):
        a = math.radians(ang); return (p[0] + math.sin(a) * L, p[1] + math.cos(a) * L)
    for ang in (ll, rl):
        c.move_to(*hip); c.line_to(*limb(hip, ang, 110 * s)); c.stroke()
    c.move_to(*hip); c.line_to(*sh); c.stroke()
    for ang in (la, ra):
        m = limb(sh, ang * 0.6, 50 * s); e = limb(m, ang * 1.4, 50 * s)
        c.move_to(*sh); c.line_to(*m); c.line_to(*e); c.stroke()
    hc = (sh[0] + lean * s * 0.3, sh[1] - 42 * s)
    c.new_path(); c.arc(hc[0], hc[1], 36 * s, 0, 7); c.stroke()
    for dx in (-12, 12):
        c.new_path(); c.arc(hc[0] + dx * s, hc[1] - 6 * s, 3 * s, 0, 7); c.fill()
    c.set_line_width(5 * s); c.new_path()
    if mood > 0:
        c.arc(hc[0], hc[1] + 4 * s, 16 * s, 0.2, math.pi - 0.2)
    else:
        c.arc(hc[0], hc[1] + 26 * s, 14 * s, math.pi + 0.3, 2 * math.pi - 0.3)
    c.stroke(); c.new_path()


def phone_body(c, x, y, w, h):
    c.set_source_rgb(0.9, 0.93, 1); rr(c, x, y, w, h, 36); c.fill()
    c.set_source_rgb(*NV); rr(c, x + 12, y + 12, w - 24, h - 24, 28); c.fill()


# ---------------- साझा पृष्ठभूमि/शीर्ष ----------------
class Ctx:
    def __init__(self, brand, lang="en"):
        self.brand, self.lang = brand, lang
        p = os.path.join(HERE, "assets", "logo.png")
        self.logo = cairo.ImageSurface.create_from_png(p) if os.path.exists(p) else None
        self._bg = None

    def logo_at(self, c, x, y, r):
        if not self.logo:
            return
        c.save(); c.translate(x - r, y - r); c.scale(2 * r / 400, 2 * r / 400); c.set_source_surface(self.logo, 0, 0); c.paint(); c.restore()

    def bg(self, c):
        if self._bg is None:
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); k = cairo.Context(s)
            g = cairo.LinearGradient(0, 0, W, H); g.add_color_stop_rgb(0, .03, .07, .18); g.add_color_stop_rgb(1, .05, .2, .42)
            k.set_source(g); k.paint(); k.set_source_rgba(.22, .82, .91, .15); k.set_line_width(3)
            k.arc(950, 160, 260, 0, 7); k.stroke(); k.new_path(); k.arc(950, 160, 170, 0, 7); k.stroke()
            self._bg = s
        c.set_source_surface(self._bg, 0, 0); c.paint()
        self.logo_at(c, 110, 100, 52)
        text(c, self.brand.get("name", "Global Vision"), 180, 114, 40, WH, True, "l")


def caption(c, lt, D, l1, l2=None):
    k = seg(lt, 0.25, 0.8) * (1 - seg(lt, D - 0.5, D - 0.1))
    if k <= 0:
        return
    c.push_group()
    y = para(c, l1, 540, 230, 66, WH, True, 960, 1.15, "c", 2)
    if l2:
        para(c, l2, 540, y + 80, 50, CY, True, 960, 1.15, "c", 2)
    c.pop_group_to_source(); c.paint_with_alpha(k)


def confetti(c, tt, seed=3):
    import random
    r = random.Random(seed)
    for _ in range(60):
        rx, ry, rs = r.random(), r.random(), r.random() * 6
        col = r.choice([(1, .8, .2), CY, (1, .4, .5), WH])
        v = 380 * (0.6 + rs / 10); d = tt * v + ry * 600
        if d < 1500:
            c.set_source_rgb(*col); c.save(); c.translate(rx * W, -50 + d); c.rotate(tt * 3 + rs)
            c.rectangle(-9, -5, 18, 10); c.fill(); c.restore()


# ---------------- दृश्य ----------------
def sc_problem(c, lt, D, sp, cx):
    caption(c, lt, D, sp.get("title", ""), sp.get("subtitle"))
    c.set_source_rgb(.55, .38, .22); rr(c, 80, 1250, 520, 30, 8); c.fill(); c.rectangle(110, 1280, 24, 260); c.fill(); c.rectangle(546, 1280, 24, 260); c.fill()
    if sp.get("prop", "registers") != "none":
        for i, (w_, col) in enumerate([(300, (.8, .3, .3)), (280, (.3, .5, .8)), (260, (.9, .7, .2)), (240, (.3, .7, .4))]):
            c.set_source_rgb(*col); rr(c, 150 - (w_ - 260) / 2, 1250 - (i + 1) * 44, w_, 40, 6); c.fill()
        text(c, sp.get("prop_label", ""), 290, 1250 - 4 * 44 - 14, 34, SOFT, False, "c", 360)
    stick(c, 470, 1540, 1.0, la=-30 + 10 * math.sin(lt * 6), ra=-60, ll=6, rl=-6, mood=-1)
    c.set_source_rgba(.5, .8, 1, .9)
    for i in range(3):
        c.new_path(); c.arc(500 + i * 30, 1235 - ((lt * 120 + i * 70) % 200), 7, 0, 7); c.fill()
    pos = [(640, 1010), (610, 1140), (560, 1270)]
    for i, tx in enumerate((sp.get("notes") or [])[:3]):
        a = seg(lt, 1.0 + i * .6, 1.6 + i * .6)
        if a <= 0:
            continue
        px, py = pos[i]; w_ = min(430, tw(tx, 32) + 50); bob = 8 * math.sin(lt * 2 + i)
        c.push_group(); c.set_source_rgb(1, .88, .3); rr(c, px, py + bob, w_, 70, 10); c.fill()
        text(c, tx, px + w_ / 2, py + bob + 47, 32, (.2, .15, 0), True, "c", w_ - 24)
        c.pop_group_to_source(); c.paint_with_alpha(a)
    for xp in (720, 860, 1000):
        stick(c, xp, 1760, .8, la=15, ra=-15, ll=8, rl=-8, mood=-1, col=SOFT)
    text(c, sp.get("queue_label", ""), 860, 1470, 36, SOFT, False)


def sc_phone(c, lt, D, sp, cx):
    caption(c, lt, D, sp.get("title", ""), sp.get("subtitle"))
    py = 1750 - seg(lt, 0.1, 1.5) * (1750 - 560); x0 = 290
    phone_body(c, x0, py, 500, 880); sx, sy = x0 + 12, py + 12
    c.save(); rr(c, sx, sy, 476, 856, 28); c.clip()
    text(c, sp.get("header", ""), 540, sy + 90, 40, CY, True, "c", 400)
    c.set_source_rgba(1, 1, 1, .1); rr(c, sx + 40, sy + 130, 396, 170, 16); c.fill()
    text(c, sp.get("card1", ""), sx + 238, sy + 190, 34, WH, False, "c", 360)
    text(c, sp.get("card2", ""), sx + 238, sy + 260, 64, WH, True, "c", 360)
    t_press, t_paid = 3.4, 3.9
    press = seg(lt, t_press, t_press + .25) * (1 - seg(lt, t_press + .55, t_press + .9)); paid = seg(lt, t_paid, t_paid + .5)
    chips = (sp.get("chips") or [])[:3]
    for i, l in enumerate(chips):
        c.set_source_rgba(1, 1, 1, .12); rr(c, sx + 40 + i * 132, sy + 330, 124, 50, 12); c.fill()
        text(c, l, sx + 102 + i * 132, sy + 365, 24, WH, False, "c", 110)
    if paid < 1:
        c.set_source_rgb(.15 + .07 * press, .85 - .1 * press, .5); rr(c, sx + 60, sy + 400, 356, 110, 55); c.fill()
        text(c, sp.get("button", ""), sx + 238, sy + 475, 46, NV, True, "c", 320)
    if paid > 0:
        c.set_source_rgba(.2, .85, .5, paid); c.new_path(); c.arc(540, sy + 560, 90 * paid, 0, 7); c.fill()
        c.set_source_rgba(1, 1, 1, paid); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.new_path(); c.move_to(495, sy + 560); c.line_to(530, sy + 595); c.line_to(595, sy + 520); c.stroke()
        if paid > .9:
            text(c, sp.get("success", ""), 540, sy + 690, 42, (.5, 1, .7), True, "c", 400)
        rec = seg(lt, 4.8, 5.6)
        if rec > 0 and sp.get("footer"):
            c.set_source_rgba(1, 1, 1, .95 * rec); rr(c, sx + 50, sy + 720 + (1 - rec) * 60, 376, 110, 14); c.fill()
            text(c, sp["footer"], sx + 238, sy + 790 + (1 - rec) * 60, 38, NV, True, "c", 340)
    c.restore()
    if 2.2 < lt < t_press + 1.1:
        k = seg(lt, 2.2, 3.3)
        c.new_path(); c.set_source_rgb(1, .85, .7); c.arc(540 + (1 - k) * 250, sy + 455 + (1 - k) * 250 + press * 10, 28, 0, 7); c.fill()
    if lt > t_paid + .6:
        confetti(c, lt - t_paid - .6)
        stick(c, 150, 1800, .85, la=150, ra=-150, ll=10, rl=-10, mood=1)


def sc_stats(c, lt, D, sp, cx):
    caption(c, lt, D, sp.get("title", ""), sp.get("subtitle"))
    c.set_source_rgba(1, 1, 1, .08); rr(c, 70, 420, 940, 820, 36); c.fill()
    text(c, sp.get("label", ""), 110, 510, 40, SOFT, False, "l", 860)
    k = seg(lt, 0.7, 3.0); val = float(sp.get("value", 0)) * k
    text(c, f"{sp.get('prefix', '')}{ind(val)}{sp.get('suffix', '')}", 110, 620, 96, CY, True, "l", 600)
    bars = sp.get("bars") or [.45, .6, .52, .78, .7, .95]; labs = sp.get("bar_labels") or [""] * len(bars)
    n = len(bars); bw = min(110, int(780 / n) - 25); gap = (800 - n * bw) / max(1, n - 1) if n > 1 else 0
    for i, b in enumerate(bars):
        h = 380 * float(b) * seg(lt, 1.2 + i * .25, 2.0 + i * .25); x = 130 + i * (bw + gap)
        c.set_source_rgb(*CY) if i == n - 1 else c.set_source_rgba(.22, .82, .91, .5)
        rr(c, x, 1190 - h, bw, h, 10); c.fill()
        if labs[i]:
            text(c, labs[i], x + bw / 2, 1228, 26, SOFT, False, "c", bw + gap)
    chip = seg(lt, 3.3, 3.9)
    if chip > 0 and sp.get("chip"):
        w_ = min(420, tw(sp["chip"], 40) + 60)
        c.set_source_rgba(.2, .85, .5, chip); rr(c, 1010 - w_ - 40, 520, w_, 80, 40); c.fill()
        text(c, sp["chip"], 1010 - 40 - w_ / 2, 577, 38, NV, True, "c", w_ - 30)
    jump = abs(math.sin((lt - 3.8) * 5)) * 40 if lt > 3.8 else 0
    stick(c, 300, 1850 - jump, .95, la=160 if lt > 3.8 else 20, ra=-160 if lt > 3.8 else -20, ll=10, rl=-10)
    l1, l2 = sp.get("line1", ""), sp.get("line2", "")
    para(c, l1, 760, 1650, 38, SOFT, False, 520, 1.2, "c", 2)
    para(c, l2, 760, 1715, 46, WH, True, 520, 1.2, "c", 2)


def sc_cards(c, lt, D, sp, cx):
    caption(c, lt, D, sp.get("title", ""), sp.get("subtitle"))
    cards = (sp.get("cards") or [])[:4]; n = len(cards); step = 250 if n <= 3 else 225; hh = 205 if n <= 3 else 190
    for i, cd in enumerate(cards):
        col = COLORS.get(cd.get("c", "cyan"), CY)
        k = seg(lt, 0.8 + i * .8, 1.5 + i * .8); off = (1 - k) * 120; y = 470 + i * step
        c.push_group(); c.set_source_rgba(1, 1, 1, .1); rr(c, 70, y + off, 940, hh, 26); c.fill()
        c.set_source_rgb(*col); rr(c, 70, y + off, 16, hh, 8); c.fill()
        text(c, cd.get("h", ""), 120, y + off + 85, 46, WH, True, "l", 840)
        text(c, cd.get("s", ""), 120, y + off + 150, 38, col, False, "l", 840)
        c.pop_group_to_source(); c.paint_with_alpha(k)
    yb = 470 + n * step + 20
    k = seg(lt, 0.8 + n * .8, 1.4 + n * .8)
    if k > 0 and sp.get("footer"):
        c.push_group(); para(c, sp["footer"], 540, min(yb + 60, 1470), 50, CY, True, 940, 1.2, "c", 2); c.pop_group_to_source(); c.paint_with_alpha(k)
    tj = 1.0 + n * .8 + .8
    jump = abs(math.sin((lt - tj) * 5)) * 35 if lt > tj else 0
    for i, xp in enumerate([300, 540, 780]):
        stick(c, xp, 1830 - (jump if i != 1 else jump * .6), .75, la=150 if lt > tj else 20, ra=-150 if lt > tj else -20, ll=8, rl=-8, col=(.85, .92, 1))


def sc_end(c, lt, D, sp, cx):
    b = cx.brand
    cx.logo_at(c, 540, 400, 140)
    text(c, b.get("name", "Global Vision"), 540, 640, 110, WH, True, "c", 940)
    c.set_source_rgb(*CY); c.set_line_width(6); c.move_to(340, 690); c.line_to(740, 690); c.stroke()
    y = para(c, sp.get("product_line", ""), 540, 810, 58, CY, True, 940, 1.15, "c", 2)
    for i, ln in enumerate((sp.get("lines") or [])[:3]):
        text(c, ln, 540, y + 90 + i * 55, 38, WH, False, "c", 940)
    pulse = 1 + .04 * math.sin(lt * 5)
    c.save(); c.translate(540, 1230); c.scale(pulse, pulse); c.set_source_rgb(*CY); rr(c, -260, -60, 520, 120, 60); c.fill()
    text(c, b.get("url", "glovis.in"), 0, 22, 62, NV, True, "c", 460); c.restore()
    text(c, (b.get("phone_label", "Call: ") + b.get("phone", "")).strip(), 540, 1420, 52, WH)
    text(c, b.get("tagline", ""), 540, 1780, 34, SOFT, False, "c", 960)


SCENES = {"problem": sc_problem, "phone": sc_phone, "stats": sc_stats, "cards": sc_cards, "end": sc_end}


def draw_scene(c, cx, sp, lt, D):
    c.save(); cx.bg(c)
    a = seg(lt, 0, 0.35) * (1 - seg(lt, D - 0.35, D))
    c.push_group(); SCENES[sp["type"]](c, lt, D, sp, cx); c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()


def render_scene(cx, sp, D, out):
    tmp = out + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-an", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    for i in range(int(round(D * FPS))):
        draw_scene(c, cx, sp, i / FPS, D); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg ने दृश्य नहीं बनाया")
    os.replace(tmp, out)


def cover(cx, spec, out_jpg):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); cx.bg(c)
    cx.logo_at(c, 540, 520, 170)
    para(c, spec.get("product", ""), 540, 860, 96, WH, True, 940, 1.15, "c", 3)
    para(c, spec.get("hook", ""), 540, 1230, 52, CY, True, 900, 1.2, "c", 3)
    text(c, cx.brand.get("url", "glovis.in"), 540, 1700, 56, SOFT, True)
    s.write_to_png(out_jpg + ".png"); Image.open(out_jpg + ".png").convert("RGB").save(out_jpg, quality=90); os.remove(out_jpg + ".png")
