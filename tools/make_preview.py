"""Interpreta res/raw/watchface.xml e ne disegna le combinazioni (dati d'esempio).
Uso: python make_preview.py [chiave=valore ...]  oppure senza argomenti per l'anteprima del pacchetto.
Copre solo gli elementi usati qui; il giudizio finale resta quello dell'orologio."""
import math, re, sys, xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent; D = ROOT / "res/drawable-nodpi"; N = 450
XML = ET.parse(ROOT / "res/raw/watchface.xml").getroot()
FULL_SCENE = XML.find("Scene")
PAL = {o.get("id"): o.get("colors").split() for o in XML.iter("ColorOption")}
CFG = {c.get("id"): c.get("defaultValue") for c in XML.find("UserConfigurations")}
CHARS = {f.get("name"): {c.get("name"): (c.get("resource"), int(c.get("width")), int(c.get("height"))) for c in f} for f in XML.find("BitmapFonts")}
WEIGHT = {"LIGHT": 300, "NORMAL": 400}
yy, xx = np.mgrid[0:N, 0:N] + .5
DISC = np.hypot(xx - 225, yy - 225) <= 225

SAMPLE = {"day": "mar", "event": "Riunione"}      # dati di esempio, cambiati per le immagini in inglese
@lru_cache(None)
def ternary(e):
    """Da (a ? b : c) alla forma di Python, anche annidata."""
    def cut(t, ch):
        d = 0
        for i, q in enumerate(t):
            d += (q == "(") - (q == ")")
            if q == ch and d == 0: return i
        return -1
    i = cut(e, "?")
    if i >= 0: j = i + cut(e[i:], ":"); return f"({ternary(e[i + 1:j].strip())}) if ({ternary(e[:i].strip())}) else ({ternary(e[j + 1:].strip())})"
    out, i = "", 0
    while i < len(e):
        if e[i] == "(":
            d, j = 1, i + 1
            while d: d += (e[j] == "(") - (e[j] == ")"); j += 1
            out += "(" + ternary(e[i + 1:j - 1]) + ")"; i = j
        else: out += e[i]; i += 1
    return out
class Face:
    def __init__(s, h=10, m=9, sec=32, ambient=False, tilt=(0, 0), wake=None, ahead=None, **cfg):
        wake = (0 if ambient else 1) if wake is None else wake; ahead = wake if ahead is None else ahead
        s.cfg = {**CFG, **cfg}; s.rest = 1 - wake; s.h, s.m, s.sec = h, m, sec; s.ref = {}
        s.src = {"HOUR_0_11": h % 12, "MINUTE": m, "HOUR_0_23": h, "HOUR_1_12": h % 12 or 12, "IS_24_HOUR_MODE": 1, "BATTERY_PERCENT": 78, "STEP_PERCENT": 64, "DAY_OF_WEEK_S": SAMPLE["day"], "DAY": 29, "ACCELEROMETER_X": 9.8 * math.sin(math.radians(tilt[0])), "ACCELEROMETER_Y": 9.8 * math.sin(math.radians(tilt[1])), "REFERENCE.wake": -90 * (1 - wake), "REFERENCE.ahead": -90 * (1 - ahead),
                 "COMPLICATION.RANGED_VALUE_VALUE": 28, "COMPLICATION.RANGED_VALUE_MIN": 19, "COMPLICATION.RANGED_VALUE_MAX": 31}
    def ev(s, e):
        e = ternary(e)
        e = re.sub(r"\[([\w.]+)\]", lambda k: repr(s.src[k[1]]), e)
        return eval(e, {"__builtins__": {}}, dict(clamp=lambda v, a, b: min(max(v, a), b), round=lambda v: math.floor(v + .5), floor=math.floor, numberFormat=lambda f, v: str(int(v)), sin=math.sin, cos=math.cos, rad=math.radians))
    def color(s, c):
        if c.startswith("["): c = PAL[s.cfg["palette"]][int(c[1:-1].split(".")[2])]
        c = c[1:]; c = c if len(c) == 8 else "FF" + c
        v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4, 6)]; return np.array(v[1:]), v[0]
    def attrs(s, e):
        a = dict(e.attrib)
        for t in e.findall("Transform"): a[t.get("target")] = s.ev(t.get("value"))
        for t in e.findall("Gyro"):
            for k in ("x", "y", "angle"):
                if t.get(k): a[k] = float(a.get(k, 0)) + s.ev(t.get(k))
        if s.rest:                                    # 0 sveglio, 1 a riposo, in mezzo la transizione
            for t in e.findall("Variant"):
                k = t.get("target"); d, o = float(t.get("duration", 1)), float(t.get("startOffset", 0)); u = min(1, max(0, (s.rest - o) / d))
                a[k] = float(a.get(k, 255 if k == "alpha" else 0)) * (1 - u) + s.ev(t.get("value")) * u
        return a
    @staticmethod
    def blend(b, l, mode="SRC_OVER", op=1.):
        sa = l[..., 3:] * op; ba = b[..., 3:]; sc, bc = l[..., :3], b[..., :3]
        f = {"SRC_OVER": sc, "SCREEN": sc + bc - sc * bc, "MULTIPLY": sc * bc, "OVERLAY": np.where(bc < .5, 2 * sc * bc, 1 - 2 * (1 - sc) * (1 - bc))}[mode]
        ra = sa + ba * (1 - sa); c = (1 - sa) * ba * bc + (1 - ba) * sa * sc + sa * ba * f
        return np.concatenate([np.where(ra > 1e-6, c / np.maximum(ra, 1e-6), 0), ra], -1)
    def put(s, im, x, y, w, h, tint=None):
        im = im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS); c = Image.new("RGBA", (N, N)); c.paste(im, (round(x), round(y)))
        a = np.asarray(c).astype(float) / 255
        if tint: t, o = s.color(tint); a[..., :3] *= t; a[..., 3] *= o
        return a
    @staticmethod
    def turn(l, ang, cx, cy):
        if abs(ang % 360) < 1e-6: return l
        p = l.copy(); p[..., :3] *= p[..., 3:]
        q = np.dstack([np.asarray(Image.fromarray(p[..., i].astype(np.float32)).rotate(-ang, Image.BICUBIC, center=(cx, cy))) for i in range(4)]).clip(0, 1)
        q[..., :3] = np.where(q[..., 3:] > 1e-4, q[..., :3] / np.maximum(q[..., 3:], 1e-4), 0); return q.clip(0, 1)
    def arc(s, e, ox, oy):
        a = s.attrs(e); st = e.find("Stroke"); cx, cy = float(a["centerX"]) + ox, float(a["centerY"]) + oy; R = float(a["width"]) / 2; w = float(st.get("thickness"))
        a0, a1 = float(a["startAngle"]), float(a["endAngle"]); r = np.hypot(xx - cx, yy - cy); rel = np.mod(np.degrees(np.arctan2(xx - cx, cy - yy)) - a0, 360); span = a1 - a0
        cov = np.clip(w / 2 - np.abs(r - R) + .5, 0, 1); k = np.maximum(r, 1) * np.pi / 180
        cov = cov * (np.clip((span - rel) * k + .5, 0, 1) * np.clip(np.minimum(rel, 360) * k + .5, 0, 1) if span < 359.99 else 1) if span > 1e-6 else cov * 0
        if st.get("cap") == "ROUND" and span > 1e-6:
            for t in (a0, a1): cov = np.maximum(cov, np.clip(w / 2 - np.hypot(xx - cx - R * math.sin(math.radians(t)), yy - cy + R * math.cos(math.radians(t))) + .5, 0, 1))
        c, o = s.color(st.get("color")); out = np.zeros((N, N, 4)); g = st.find("SweepGradient")
        if g is not None:
            (_, o0), (_, o1) = [s.color(q) for q in g.get("colors").split()]; f = np.clip(rel / span, 0, 1); o = o0 + (o1 - o0) * f
        out[..., :3] = c; out[..., 3] = cov * o; return out
    def text(s, e, ox, oy, comp):
        b = e.find(".//BitmapFont")
        if b is not None:
            a = s.attrs(e); res, w, h = CHARS[b.get("family")][s.ev(b.find(".//Parameter").get("expression"))]
            return s.put(img(res), ox + int(a["x"]), oy + int(a["y"]), w, h, b.get("color"))
        a = s.attrs(e); f = e.find(".//Font"); c, _ = s.color(f.get("color")); t = f.find("Template"); ps = []
        for p in t.findall("Parameter"):
            k = p.get("expression"); ps.append(comp.get(k[1:-1], "") if k.startswith("[COMPLICATION.T") else s.ev(k))
        v = t.text % tuple(ps); z = 3; w, h = int(a["width"]), int(a["height"])
        ft = ImageFont.truetype(str(ROOT / "fonts/Rubik.ttf"), round(float(f.get("size")) * z)); ft.set_variation_by_axes([WEIGHT[f.get("weight")]])
        im = Image.new("RGBA", (w * z, h * z), tuple(int(q * 255) for q in c) + (0,)); ImageDraw.Draw(im).text((w * z / 2, h * z / 2), v, font=ft, fill=tuple(int(q * 255) for q in c) + (255,), anchor="mm")
        return s.put(im, ox + int(a["x"]), oy + int(a["y"]), w, h)
    def node(s, e, b, ox=0, oy=0, comp=None):
        t = e.tag; a = s.attrs(e); comp = comp or {}
        if t in ("ListConfiguration", "BooleanConfiguration"):
            for o in e:
                if o.get("id") == s.cfg[e.get("id")]:
                    for c in o: b = s.node(c, b, ox, oy, comp)
            return b
        if t in ("Variant", "Transform", "Reference", "Gyro"): return b
        op = float(a.get("alpha", 255)) / 255
        if op <= 0: return b
        x, y = ox + float(a.get("x", 0)), oy + float(a.get("y", 0)); w, h = int(a.get("width", N)), int(a.get("height", N))
        l = np.zeros((N, N, 4))
        if t in ("Group", "AnalogClock"):
            for c in e:
                if c.get("renderMode") == "MASK": l[..., 3:] *= s.node(c, np.zeros((N, N, 4)), x, y, comp)[..., 3:]
                else: l = s.node(c, l, x, y, comp)
        elif t == "ComplicationSlot":
            sid = a["slotId"]; kind = {"0": "SHORT_TEXT", "1": "RANGED_VALUE", "2": "SHORT_TEXT"}[sid]
            data = {"0": ("68", "bpm"), "1": ("28°", "19 / 31"), "2": ("11:30", SAMPLE["event"])}[sid]
            for c in e.findall("Complication"):
                if c.get("type") == kind:
                    for q in c: l = s.node(q, l, x, y, {"COMPLICATION.TEXT": data[0], "COMPLICATION.TITLE": data[1]})
        elif t == "PartImage": l = s.put(img(e.find("Image").get("resource")), x, y, w, h, a.get("tintColor"))
        elif t == "PartDraw":
            for c in e:
                if c.tag == "Arc": l = s.blend(l, s.arc(c, x, y))
                elif c.tag == "Rectangle": l[...] = 1; l[..., :3] = s.color(c.find("Fill").get("color"))[0]
        elif t == "PartText": l = s.text(e, ox, oy, comp)
        elif t in ("SecondHand", "HourHand", "MinuteHand"):
            l = s.put(img(a["resource"]), x, y, w, h, a.get("tintColor")); a["angle"] = {"SecondHand": s.sec * 6, "HourHand": s.h % 12 * 30 + s.m / 2, "MinuteHand": s.m * 6}[t]
        elif t == "DigitalClock":
            for q in e.findall("TimeText"):
                f = q.find("BitmapFont"); v = f"{(s.h if q.get('format') == 'hh' else s.m):02d}"
                for i, ch in enumerate(v): res, cw, ch_ = CHARS[f.get("family")][ch]; l = s.blend(l, s.put(img(res), x + float(q.get("x")) + i * cw, y + float(q.get("y")), cw, ch_, f.get("color")))
        else: raise SystemExit("elemento non gestito: " + t)
        if t != "PartText": l = s.turn(l, float(a.get("angle", 0)), x + w / 2, y + h / 2)
        return s.blend(b, l, a.get("blendMode", "SRC_OVER"), op)
    def render(s):
        b = np.zeros((N, N, 4)); b[..., 3] = 1
        for e in XML.find("Scene"): b = s.node(e, b)
        return b[..., :3] * DISC[..., None]
@lru_cache(None)
def img(n): return Image.open(D / f"{n}.png").convert("RGBA")
def pic(b): return Image.fromarray((b.clip(0, 1) * 255).round().astype(np.uint8))
def sheet(faces, cols, path):
    rows = -(-len(faces) // cols); im = Image.new("RGB", (cols * 460, rows * 460), (60, 60, 60))
    for i, b in enumerate(faces): im.paste(pic(b), (i % cols * 460 + 5, i // cols * 460 + 5))
    im.save(path)
def lit(b): return (b.max(-1)[DISC] > .04).mean() * 100, b[DISC].mean() * 100
def icon(name, zoom=1., **cfg):
    """Anteprima di un'opzione per l'app Watch: tonda, su fondo trasparente."""
    r = 225 / zoom; im = pic(Face(**cfg).render()).crop([round(225 - r), round(225 - r), round(225 + r), round(225 + r)]).resize((240, 240), Image.LANCZOS)
    m = Image.new("L", (1280, 1280)); ImageDraw.Draw(m).ellipse([4, 4, 1275, 1275], fill=255); im.putalpha(m.resize((240, 240), Image.LANCZOS)); im.save(D / f"opt_{name}.png", optimize=True)
def icons():
    for e in ("none", "rugiada", "silk"): icon("effect_" + e, effect=e, layout="digital", font="nunito_solid")
    for l in ("mixed", "analog", "digital"): icon("layout_" + l, layout=l)
    for f in (o.get("id") for c in XML.find("UserConfigurations") if c.get("id") == "font" for o in c): icon("font_" + f, 1.55, layout="digital", font=f)
    y, x = (np.mgrid[0:1280, 0:1280] + .5 - 640) / 640; c = PAL["canyon"]; t = np.clip(.5 + y * .7, 0, 1)[..., None]; f = Face()
    base = (f.color(c[1])[0] * (1 - t) + f.color(c[0])[0] * t) * .75
    u, v = (x + y) / 2 ** .5, (y - x) / 2 ** .5                                              # foglia in diagonale
    leaf = (np.hypot(u - .34, v) < .62) & (np.hypot(u + .34, v) < .62); vein = (np.abs(u) < .022) & (v > -.3) & (v < .72)
    wave = np.zeros_like(leaf)
    for k in (-.3, 0, .3): wave |= (np.abs(y - k - .1 * np.sin(x * 7.5)) < .055) & (np.abs(x) < .6)
    for n, m in (("eco", (leaf & ~vein) | (vein & (v > .5))), ("fluid", wave)):
        a = np.dstack([np.where(m[..., None], 1., base), np.hypot(x, y) < .99])
        Image.fromarray((a * 255).astype(np.uint8)).resize((240, 240), Image.LANCZOS).save(D / f"opt_motion_{n}.png", optimize=True)
if __name__ == "__main__":
    icons()
    pic(Face().render()).save(D / "preview.png", optimize=True)
