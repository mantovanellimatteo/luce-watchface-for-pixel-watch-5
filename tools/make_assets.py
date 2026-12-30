"""Genera le immagini neutre (bianco + trasparenza) colorate poi dalla palette.
Uso: python make_assets.py   (richiede numpy, scipy, pillow)"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "res/drawable-nodpi"
N, K = 450, 450 / 400            # K: scala rispetto al mockup da 400 px
LEN_H, LEN_M = 78 * K, 112 * K   # lunghezza lancette
SS = 4                           # supersampling
rng = np.random.default_rng(1)

def save(name, alpha, rgb=(255, 255, 255)):
    a = np.clip(alpha, 0, 1) * 255
    a = np.where(a > 0.5, a + rng.uniform(-.5, .5, a.shape), a)   # dithering anti-bande
    im = np.zeros(a.shape + (4,), np.uint8)
    im[..., :3] = rgb
    im[..., 3] = np.clip(np.round(a), 0, 255)
    im[im[..., 3] == 0] = 0
    Image.fromarray(im).save(OUT / f"{name}.png", optimize=True)

smooth = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
yy, xx = np.mgrid[0:N, 0:N] + .5 - N / 2
R, ANG = np.hypot(xx, yy), np.mod(np.arctan2(xx, -yy), 2 * np.pi)

def glow(name, length, sign):
    p = ANG if sign > 0 else np.mod(-ANG, 2 * np.pi)
    tip = np.maximum(0, R - length)
    soft = smooth(p / np.maximum(tip * .0045, 1e-6) + (tip <= 0))   # penombra oltre la punta
    save(name, .8 * soft * np.exp(-p / .68) * np.exp(-tip / (95 * K))
         * (1 - .8 * smooth((R - 120 * K) / (60 * K))) * (R < N / 2))

def hand(name, length, width, sign, w=80):
    h = N * SS; W = w * SS
    y, x = (np.mgrid[0:h, 0:W] + .5) / SS
    x = (x - w / 2) * sign; y = N / 2 - y              # x>0: lato illuminato
    seg = lambda cx, y0, y1: np.hypot(x - cx, y - np.clip(y, y0, y1))
    cov = lambda d: np.clip(.5 - d * SS, 0, 1)
    core = np.where(x > 0, .85 * np.exp(-x / (5 * K)) * np.exp(-np.maximum(0, y - length) / (7 * K)) * smooth(y / 14), 0)
    edge = cov(seg(0, 11, length + 1) - .95)
    a = np.zeros((h, W)); c = np.zeros((h, W))
    for cv, col in ((core, 1.), (edge, 1.)):
        na = cv + a * (1 - cv)
        c = np.where(na > 0, (cv * col + c * a * (1 - cv)) / np.maximum(na, 1e-6), 0); a = na
    f = lambda m: m.reshape(N, SS, w, SS).mean((1, 3))
    A = f(a); C = np.where(A > 0, f(a * c) / np.maximum(A, 1e-6), 0)
    im = np.dstack([C, C * .93, C * .96, A]) * 255
    Image.fromarray(np.round(im).astype(np.uint8)).save(OUT / f"{name}.png", optimize=True)

def silk(d, width=1.4):
    im = Image.new("L", (N * SS, N * SS)); dr = ImageDraw.Draw(im)
    a = np.linspace(0, 2 * np.pi, 721)
    for k in range(17):                                # rada: una linea ogni 12 px
        r = 9 + 11.6 * k
        rr = (r + 7.5 * np.sin(d * 6 * a + k * .5) * min(1, r / 60)) * K
        pts = np.c_[N / 2 + rr * np.cos(a), N / 2 + rr * np.sin(a)] * SS
        dr.line([tuple(q) for q in pts], fill=255, width=round(width * SS))
    m = np.asarray(im.resize((N, N), Image.LANCZOS)) / 255
    return m * (1 - smooth((R - 196) / 14))

HALO = 22                                        # quanto il bagliore esce dal riquadro della cifra
def halo(prefix, src):
    """Bagliore tenue attorno alle cifre gia' disegnate con prefisso `src`."""
    for c in "0123456789":
        a = np.pad(np.asarray(Image.open(OUT / f"{src}{c}.png"))[..., 3], HALO)
        d = distance_transform_edt(a < 128)
        save(f"{prefix}{c}", .35 * np.exp(-d / 7.5) * (1 - smooth((d - 8) / (HALO - 9))))

def digits(prefix, font, weight, stroke, thin=0.):
    """Cifre: contorno di `stroke` px, oppure piene se stroke = 0 (assottigliate di `thin` px)."""
    def load(size):
        f = ImageFont.truetype(str(ROOT / f"fonts/{font}.ttf"), round(size))
        if weight: f.set_variation_by_axes([weight])
        return f
    f = load(1000); b = f.getbbox("0", anchor="ls"); cap = b[3] - b[1]
    size = min(104 / cap, 116 / max(f.getlength(c) for c in "0123456789")) * SS * 1000   # entro i due archi laterali
    f = load(size); w = int(np.ceil(max(f.getlength(c) for c in "0123456789") / SS + 2)); h = int(np.ceil(cap * size / 1000 / SS)) + 12
    for c in "0123456789":
        im = Image.new("L", (w * SS, h * SS))
        ImageDraw.Draw(im).text((w * SS / 2, (h - 6) * SS), c, font=f, fill=255, anchor="ms")
        inside = np.asarray(im) > 127
        if stroke: m = np.where(inside, 0, np.clip(stroke * SS + .5 - distance_transform_edt(~inside), 0, 1))   # solo esterno
        else: m = np.clip(distance_transform_edt(inside) - thin * SS, 0, 1) if thin else inside * 1.
        save(f"{prefix}{c}", m.reshape(h, SS, w, SS).mean((1, 3)))
    return w, h

# --- modalita' Rugiada -----------------------------------------------------
def strokes(name, items, size=N, rgb=(255, 255, 255)):
    save(name, ink(items, size), rgb)

def ink(items, size=N):
    """items: (x, y, angolo, semilunghezza, spessore, opacita') in pixel."""
    im = Image.new("L", (size * SS, size * SS)); dr = ImageDraw.Draw(im)
    for x, y, b, l, w, o in items:
        dx, dy = np.cos(b) * l, np.sin(b) * l; f = int(255 * min(1, o)); q = w / 2
        dr.line([(x - dx) * SS, (y - dy) * SS, (x + dx) * SS, (y + dy) * SS], fill=f, width=round(w * SS))
        for s in (-1, 1): dr.ellipse([(x + s * dx - q) * SS, (y + s * dy - q) * SS, (x + s * dx + q) * SS, (y + s * dy + q) * SS], fill=f)
    return np.asarray(im).reshape(size, SS, size, SS).mean((1, 3)) / 255

def dashes(n, a0, a1, c, r, l, w, slant):
    """n segni, uno al centro di ogni fetta dell'arco (gradi, 0 = ore 12)."""
    for i in range(n):
        a = np.radians(a0 + (a1 - a0) * (i + .5) / n)
        yield c + r * np.sin(a), c - r * np.cos(a), a + slant, l, w, 1.

strokes("edge_left", dashes(34, 190, 350, 225, 213, 0, 6.6, 0)); strokes("edge_right", dashes(34, 10, 170, 225, 213, 0, 6.6, 0))
strokes("gauge_dots", dashes(17, -135, 135, 42, 32, 0, 5, 0), 84)

SMALL = [(0, -173, 48, 14), (0, 173, 44, 24), (-171, 0, 27, 24), (171, 0, 27, 24)]      # testi piccoli: centro e semiassi
def hush(x, y):
    """Goccia intera piu' tenue se finisce sotto un testo piccolo; nessun riquadro, il disegno continua."""
    d = min(np.hypot(max(abs(x - a) - w, 0), max(abs(y - b) - h, 0)) for a, b, w, h in SMALL)
    return .2 + .8 * float(smooth(d / 16))
def dew(part=1., shift=0.):
    """Gocce a spirale, come i semi di un girasole. part e shift: riflesso, piu' piccolo e in alto a sinistra."""
    for n in range(2, 560):
        r, t = 8.6 * np.sqrt(n), n * np.pi * (3 - 5 ** .5); x, y = r * np.cos(t), r * np.sin(t)
        q = (1.7 + 3.9 * (.5 + .5 * np.sin(r / 21 + 1.3 * np.sin(3 * t)))) * (.75 + .25 * r / 200)
        if r < 200: yield N / 2 + x - shift * q, N / 2 + y - shift * q, 0, 0, 2 * q * part, hush(x, y)
fade = 1 - smooth((R - 186) / 18); d_ = ink(dew()) * fade
save("dew", d_); save("dew_veil", 1 - d_, (0, 0, 0)); save("dew_shine", gaussian_filter(ink(dew(.42, .3)), .5) * fade)
save("rim", smooth((R / 200 - .9) / .12), (0, 0, 0))
# luci che scorrono sotto il disegno: molto piu' grandi dello schermo, cosi' il bordo non entra mai
SEA = 640
sy, sx = (np.mgrid[0:SEA, 0:SEA] + .5 - SEA / 2) / 200
s_ = sy + .35 * sx + .13 * np.sin(2.6 * sx + .6)                                        # riva ondulata, non dritta
band = .07 + .93 * np.exp(-((np.abs(s_) - .64) / .32) ** 2)
low = smooth((s_ + .75) / 1.35)
save("under_top", band * (1 - low)); save("under_low", band * low)
by, bx = (np.mgrid[0:300, 0:300] + .5 - 150) / 150; t_ = np.arctan2(by, bx)
save("blob", smooth(1 - np.hypot(bx, by) / (.82 + .1 * np.sin(2 * t_ + .5) + .07 * np.sin(3 * t_))) ** 1.3)       # goccia di luce

# --- lancette ---------------------------------------------------------------
def baton(name, length, half, tail=20, w=40):
    """Lancetta di sola luce: bagliore bianco di pochi pixel (name), barra piena (name_core), nessun bordo."""
    y, x = (np.mgrid[0:N * SS, 0:w * SS] + .5) / SS; x = x - w / 2; y = N / 2 - y
    d = np.hypot(x, y - np.clip(y, half - tail, length - half)) - half
    m = np.clip(.5 - d * SS, 0, 1).reshape(N, SS, w, SS).mean((1, 3))
    save(name, .75 * gaussian_filter(m, 1.8)); save(name + "_core", m); return m
baton("baton_hour", LEN_H + 4, 8.5)
save("baton_shade", np.clip(.95 * gaussian_filter(baton("baton_minute", LEN_M + 6, 6), 4.5), 0, .62))      # ombra dei minuti, usata solo sopra le ore

# --- Luce del giorno: il sole e il suo controluce ----------------------------
sun = np.hypot(sx, sy) * 200
save("sun", np.exp(-1.7 * (sun / 250) ** 2) * (1 - smooth((sun - 285) / 34))); save("sun_core", .45 * np.exp(-7 * (sun / 250) ** 2))

# --- layout analogico -------------------------------------------------------
def pill(name, y0, y1, half, stroke, fill, w=40):
    """Lancetta a contorno (interno scuro in trasparenza), a ore 12."""
    y, x = (np.mgrid[0:N * SS, 0:w * SS] + .5) / SS; x = x - w / 2; y = N / 2 - y
    d = np.hypot(x, y - np.clip(y, y0 + half, y1 - half)) - half
    f = lambda m: m.reshape(N, SS, w, SS).mean((1, 3))
    ring = f(np.clip(.5 - np.maximum(d, -d - stroke) * SS, 0, 1)); body = fill * f(np.clip(.5 - d * SS, 0, 1))
    A = ring + body * (1 - ring); C = np.where(A > 0, ring / np.maximum(A, 1e-6), 0)
    Image.fromarray(np.round(np.dstack([C, C, C, A]) * 255).astype(np.uint8)).save(OUT / f"{name}.png", optimize=True)
pill("pill_hour_aod", -20, LEN_H + 4, 8.5, 2.2, 1); pill("pill_minute_aod", -20, LEN_M + 6, 6, 2.2, 1)     # always-on: solo contorno
strokes("ticks", ((N / 2 + 176 * np.sin(b), N / 2 - 176 * np.cos(b), b + np.pi / 2, 7, 3.4, 1.) for b in np.radians([30 * i for i in range(12) if i % 3])))
save("hub", np.clip(4 - np.hypot(*(np.mgrid[0:24, 0:24] + .5 - 12)), 0, 1))

glow("glow_hour", LEN_H, 1); glow("glow_minute", LEN_M, -1)
hand("hand_hour", LEN_H, 9, 1); hand("hand_minute", LEN_M, 8, -1)
sa, sb = silk(1), silk(-1); save("silk_a", sa); save("silk_b", sb); save("silk_ab", np.maximum(sa, sb))
ab = np.maximum(sa, sb); knot = gaussian_filter(sa * sb, .8 * K); knot = np.clip(knot / np.percentile(knot[knot > .02], 90), 0, 1); fade = 1 - smooth((R - 196) / 14)
save("silk_bloom", np.clip(.6 * ab + .7 * gaussian_filter(ab, 2.2 * K) + .45 * gaussian_filter(ab, 5.5 * K) + .5 * knot + 1.5 * gaussian_filter(knot, 3.2 * K), 0, 1) * fade)   # alone di ogni filo, piu' vivo agli incroci
save("silk_core", np.clip(.42 * ab + .75 * knot + .5 * gaussian_filter(knot, 1.8 * K), 0, 1) * fade)       # cuore chiaro: gli incroci sono i punti piu' accesi
save("waves", 1 - np.maximum(silk(1, 2), silk(-1, 2)), (0, 0, 0))       # velo per Luce digitale: la luce passa dalle onde
for p, font, weight in (("", "Rubik", 700), ("n", "Nunito", 800), ("u", "Unbounded", 700)):
    print(font, digits(p + "d", font, weight, 2.8), digits(p + "a", font, weight, 2.2), digits(p + "s", font, weight, 0))
print("Nunito pieno", digits("fd", "Nunito", 800, 0))                  # nell'always-on usa il contorno
print("TiltNeon", digits("td", "TiltNeon", None, 0), digits("ta", "TiltNeon", None, 0, 4))
for p in ("", "n", "f", "t", "u"): halo(p + "g", p + "d")
t = np.hypot(*(np.mgrid[0:24, 0:24] + .5 - 12))
save("tip", np.maximum(np.clip(2.6 - t, 0, 1), .95 * np.clip(1 - t / 11, 0, 1) ** 2))
s = np.mgrid[0:N, 0:12][1] + .5 - 6; y = N / 2 - (np.mgrid[0:N, 0:12][0] + .5)
save("hand_second", np.clip(1.4 - np.abs(s), 0, 1) * ((y > -20) & (y < 128)))
