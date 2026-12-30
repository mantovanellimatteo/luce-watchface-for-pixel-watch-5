"""Scrive res/raw/watchface.xml. Uso: python make_xml.py"""
import struct
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "res/raw/watchface.xml"
H, M = "([HOUR_0_11] * 30 + [MINUTE] * 0.5)", "([MINUTE] * 6)"
END = f"({H} >= {M} ? {H} : {H} + 360)"          # settore buio: dai minuti alle ore, in senso orario
# Risveglio: niente si muove, il quadrante si accende a strati: ora, lancette, archi e dati, infine la luce.
# Le transizioni di sistema (Variant) durano circa mezzo secondo e non di piu'; un'Animation invece prosegue da sola. Riparte a ogni risveglio
# perche' l'espressione dipende dal perno. A riposo il perno non basta: lo spegnimento resta affidato ai Variant di "interactive" e degli slot.
PIN = '''<Group name="pin_wake" x="224" y="224" width="2" height="2" pivotX="0.5" pivotY="0.5"><Variant mode="AMBIENT" target="angle" value="90" duration="0.1" /><Reference name="wake" source="angle" defaultValue="0" />
    <PartDraw x="0" y="0" width="2" height="2"><Rectangle x="0" y="0" width="2" height="2"><Fill color="#FF000000" /></Rectangle></PartDraw></Group>'''
STEPS = dict(hands=(.9, "0.4 0 0.6 1"), data=(1.4, "0.6 0 0.6 1"), light=(2.4, "0.6 0 0.5 1"))      # secondi, curva: piu' e' alta la prima cifra, piu' tardi parte
def lit(step, name, body, w=450, h=450, off=""):
    """Strato che si accende col suo tempo. off: a riposo si spegne prima degli altri, in questa frazione della transizione."""
    d, c = STEPS[step]; inner = f'<Group name="{name}" x="0" y="0" width="{w}" height="{h}"><Transform target="alpha" value="[REFERENCE.wake] &gt; 45 ? 0 : 255"><Animation duration="{d}" interpolation="CUBIC_BEZIER" controls="{c}" fps="30" /></Transform>{body}</Group>'
    return f'<Group name="{name}_off" x="0" y="0" width="{w}" height="{h}"><Variant mode="AMBIENT" target="alpha" value="0" duration="{off}" />{inner}</Group>' if off else inner
C = lambda i: f"[CONFIGURATION.palette.{i}]"      # 0 luce ore, 1 luce minuti, 2 cifre, 3 ombra cifre e always-on, 4 batteria
FULL = 'x="0" y="0" width="450" height="450"'
PIV = 'pivotX="0.5" pivotY="0.5"'
WHITE, SOFT, TRACK = "#FFFBEAF1", "#FFEBD9E2", "#59FFDCEB"

def rot(res, ang, tint="", extra="", w=450):
    t = f' tintColor="{tint}"' if tint else ""
    return f'''<PartImage x="{(450 - w) // 2}" y="0" width="{w}" height="450" {PIV}{t}{extra}>
      <Transform target="angle" value="{ang}" /><Image resource="{res}" /></PartImage>'''

def shadow(color, blend="", spin="", a0=M, a1=END):
    return f'''<PartDraw {FULL} {PIV}{blend}>{spin}<Arc centerX="225" centerY="225" width="226" height="226" startAngle="0" endAngle="360">
      <Stroke color="{color}" thickness="226" cap="BUTT" />
      <Transform target="startAngle" value="{a0}" /><Transform target="endAngle" value="{a1}" /></Arc></PartDraw>'''

def weave(res):
    return f'<PartImage {FULL} {PIV} alpha="190" blendMode="OVERLAY"><Image resource="{res}" /></PartImage>'

MASK = ' renderMode="MASK"'

def choose(cid, **options):
    return f'<ListConfiguration id="{cid}">' + "".join(f'<ListOption id="{k}">{v}</ListOption>' for k, v in options.items()) + '</ListConfiguration>'

def effects(luce, rugiada):
    """Dove Niente e Seta coincidono (archi e complicazioni) si usa la stessa versione liscia."""
    return choose("effect", none=luce, rugiada=rugiada, silk=luce)

def group(name, body, size=450, attrs=""):
    return f'<Group name="{name}" x="0" y="0" width="{size}" height="{size}"{attrs}>{body}</Group>'

def picture(res, tint="", alpha=255, size=450, inner=""):
    t = f' tintColor="{tint}"' if tint else ""
    return f'<PartImage x="0" y="0" width="{size}" height="{size}" {PIV} alpha="{alpha}"{t}>{inner}<Image resource="{res}" /></PartImage>'

# --- luce fluida: il disegno resta fermo, sotto scorrono i colori ---
AX, AY = "(clamp([ACCELEROMETER_X], -9.8, 9.8) * 6)", "(clamp([ACCELEROMETER_Y], -7, 9.8) * 6 - 20)"   # X > 0: lato sinistro in basso; Y > 0: ore 6 in basso; -20: polso in posizione di lettura
def pour(res, size, tint, alpha, x="", y="", angle="", blend="", cx=225, cy=225):
    g = f'<Gyro x="{x}" y="{y}" angle="{angle}" />' if x else ""
    return f'<PartImage x="{cx - size // 2}" y="{cy - size // 2}" width="{size}" height="{size}" {PIV} alpha="{alpha}" tintColor="{tint}"{blend}>{g}<Image resource="{res}" /></PartImage>'
SCREEN = ' blendMode="SCREEN"'
def drops(top, low, alpha):
    """Due gocce di luce: corrono piu' dei corpi principali e girano in modo diverso."""
    return (pour("blob", 300, top, alpha, f"-2.2 * {AX}", f"1.7 * {AY}", f"1.5 * {AX}", SCREEN, 200, 190)
            + pour("blob", 300, low, alpha, f"-1.1 * {AX} + 1.3 * {AY}", f"1.0 * {AY} + 1.5 * {AX}", f"-1.2 * {AX}", SCREEN, 255, 265))
def lights(top, low, alpha, drop=150):
    return daylight(group("sky_day", day_lights(top, low, alpha, drop)), group("sky_palette", palette_lights(top, low, alpha, drop)))
def palette_lights(top, low, alpha, drop):
    """I colori sotto il disegno. In Eco sono fermi; in Fluido scivolano verso il lato basso, ognuno col suo passo."""
    eco = pour("under_top", 640, top, alpha) + pour("under_low", 640, low, alpha, blend=SCREEN)
    fluid = (pour("under_top", 640, top, alpha, f"-0.8 * {AX}", f"0.7 * {AY}", f"-0.8 * {AX}")
             + pour("under_low", 640, low, alpha, f"-1.4 * {AX}", f"1.3 * {AY}", f"-0.4 * {AX} + 0.4 * {AY}", SCREEN) + drops(top, low, drop))
    return choose("motion", eco=group("sea_eco", eco), fluid=group("sea_fluid", fluid))
def through(res, body, alpha):
    """Lascia passare le luci solo attraverso il disegno (maschera)."""
    m = f'<PartImage {FULL} {PIV} renderMode="MASK"><Image resource="{res}" /></PartImage>'
    return group("through_" + res, body + m, attrs=f' alpha="{alpha}"')

# --- Luce del giorno: quattro momenti che sfumano uno nell'altro ---
T = "([HOUR_0_23] + [MINUTE] / 60)"
up = lambda a, b: f"clamp(({T} - {a}) / {b - a}, 0, 1)"
down = lambda a, b: f"clamp(({b} - {T}) / {b - a}, 0, 1)"
#        peso nell'arco della giornata                       posizione     colore    forza  quanto tinge
DAY = [(f"({up(4.5, 6.5)} * {down(7.5, 11)})",             (-150, 120), "FFB45A", .85, .75),     # alba
       (f"({up(7.5, 11)} * {down(15, 18.5)})",             (0, -165),   "FFE7BE", .74, .60),     # mezzogiorno
       (f"({up(15, 18.5)} * {down(19.5, 21.5)})",          (155, 105),  "FF6A2B", .95, .85),     # tramonto
       (f"({up(19.5, 21.5)} + {down(4.5, 6.5)})",          (95, -140),  "3F55FF", .62, .80)]     # notte
blend = lambda f: "(" + " + ".join(f"{f(d)} * {d[0]}" for d in DAY) + ")"
SUN_X, SUN_Y, POWER = blend(lambda d: d[1][0]), blend(lambda d: d[1][1]), blend(lambda d: d[3])
def daylight(on, off):
    return f'<BooleanConfiguration id="daylight"><BooleanOption id="TRUE">{on}</BooleanOption><BooleanOption id="FALSE">{off}</BooleanOption></BooleanConfiguration>'
def tinted(draw, strength=1.):
    """Stessa immagine nei colori del momento, sopra quella della palette. draw(colore, trasparenza)."""
    return "".join(draw("#FF" + d[2], f'<Transform target="alpha" value="{round(255 * d[4] * strength)} * {d[0]}" />') for d in DAY)
def orb(res, side, tint, alpha, fluid, kx, ky):
    """Luce che segue l'ora (side: 1 il sole, -0.8 il controluce) e, in Fluido, anche il polso."""
    px, py = f"{side} * {SUN_X}", f"{side} * {SUN_Y}"
    move = (f'<Gyro x="{px} + {kx} * {AX}" y="{py} + {ky} * {AY}" />' if fluid else
            f'<Transform target="x" value="-95 + {px}" /><Transform target="y" value="-95 + {py}" />')
    return f'<PartImage x="-95" y="-95" width="640" height="640" {PIV} tintColor="{tint}"{SCREEN if res == "sun_core" else ""}>{alpha}{move}<Image resource="{res}" /></PartImage>'
def day_lights(top, low, alpha, drop):
    fade = lambda k: f'<Transform target="alpha" value="{round(alpha * k)} * {POWER}" />'
    def sky(fluid):
        a, b = (-.8, .7), (-1.4, 1.3); out = orb("sun", -.8, top, fade(.62), fluid, *a) + orb("sun", 1, low, fade(1), fluid, *b)
        if low != top: out += tinted(lambda c, t: orb("sun", 1, c, t, fluid, *b), alpha / 255) + orb("sun_core", 1, "#FFFFFFFF", fade(1), fluid, *b)
        return out + (drops(top, low, drop) if fluid else "")
    return choose("motion", eco=group("day_eco", sky(False)), fluid=group("day_fluid", sky(True)))

def text(x, y, w, h, size, color, body, weight="LIGHT"):
    return f'''<PartText x="{x}" y="{y}" width="{w}" height="{h}"><Text align="CENTER" ellipsis="TRUE" maxLines="1">
      <Font family="rubik" size="{size}" color="{color}" weight="{weight}">{body}</Font></Text></PartText>'''

def param(t, *ps):
    return f'<Template>{t}' + "".join(f'<Parameter expression="{p}" />' for p in ps) + '</Template>'

def tip(cx, cy, r, ang, color, w, h):
    a = f"rad({ang})"
    return f'''<PartImage x="0" y="0" width="36" height="36" tintColor="{color}">
      <Transform target="x" value="{cx - 18} + {r} * sin({a})" /><Transform target="y" value="{cy - 18} - {r} * cos({a})" />
      <Image resource="tip" /></PartImage>'''

def arc(c, r, a0, a1, w, color, moving=None, grad=None):
    t = f'<Transform target="{moving[0]}" value="{moving[1]}" />' if moving else ""
    g = f'<SweepGradient centerX="{c[0]}" centerY="{c[1]}" startAngle="{a0}" endAngle="{a1}" colors="{grad}" positions="0 1" />' if grad else ""
    return f'''<Arc centerX="{c[0]}" centerY="{c[1]}" width="{2 * r}" height="{2 * r}" startAngle="{a0}" endAngle="{a1}">
      <Stroke color="{color}" thickness="{w}" cap="{"BUTT" if grad else "ROUND"}">{g}</Stroke>{t}</Arc>'''
UP, DOWN = "#A6000000 #00000000", "#00000000 #A6000000"   # velo nero: l'arco nasce dal buio

BOX = 'x="0" y="0" width="84" height="84"'
track = lambda: arc((42, 42), 32, -135, 135, 2.2, TRACK)
labels = lambda v, l: text(12, 25, 60, 31, 24, WHITE, v, "NORMAL") + text(12, 60, 60, 18, 13.5, SOFT, l, "NORMAL")
def gauge(frac, color, value, label):
    """Arco da 270 gradi in un riquadro 84x84: continuo per Luce, a gocce per Rugiada."""
    end = f"-135 + 270 * {frac}"
    cut = f"-135 + 270 / 17 * round(17 * {frac})"
    luce = f'''<PartDraw {BOX}>{track()}{arc((42, 42), 32, -135, 135, 4.8, color, ("endAngle", end))}{arc((42, 42), 32, -139, 135, 5, "#FF000000", None, UP)}</PartDraw>
      {tip(42, 42, 32, "(" + end + ")", color, 84, 84)}'''
    rugiada = picture("gauge_dots", color, 255, 84) + cover((42, 42), 32, 13, 84, -135, 135, ("startAngle", cut)) + picture("gauge_dots", SOFT, 70, 84)
    return group("arc", effects(group("arc_luce", luce, 84), group("arc_rugiada", rugiada, 84)), 84) + labels(value, label)
empty_gauge = lambda: group("arc", effects(f"<PartDraw {BOX}>{track()}</PartDraw>", picture("gauge_dots", SOFT, 70, 84)), 84)

def cover(c, r, w, size, a0, a1, moving):
    """Nero che nasconde i trattini non ancora raggiunti."""
    return f'''<PartDraw x="0" y="0" width="{size}" height="{size}"><Arc centerX="{c[0]}" centerY="{c[1]}" width="{2 * r}" height="{2 * r}" startAngle="{a0}" endAngle="{a1}">
      <Stroke color="#FF000000" thickness="{w}" cap="BUTT" /><Transform target="{moving[0]}" value="{moving[1]}" /></Arc></PartDraw>'''

RV = "clamp(([COMPLICATION.RANGED_VALUE_VALUE] - [COMPLICATION.RANGED_VALUE_MIN]) / ([COMPLICATION.RANGED_VALUE_MAX] - [COMPLICATION.RANGED_VALUE_MIN]), 0, 1)"
def side(sid, x, name, provider, ptype, system, stype, color):
    return f'''<ComplicationSlot slotId="{sid}" name="{name}" displayName="{name}" x="{x}" y="183" width="84" height="84" supportedTypes="RANGED_VALUE SHORT_TEXT EMPTY">
    <DefaultProviderPolicy primaryProvider="{provider}" primaryProviderType="{ptype}" defaultSystemProvider="{system}" defaultSystemProviderType="{stype}" />
    <BoundingOval {BOX} />
    <Variant mode="AMBIENT" target="alpha" value="0" />
    <Complication type="RANGED_VALUE">{lit("data", "wake_range", gauge(RV, color, param("%s", "[COMPLICATION.TEXT]"), param("%s", "[COMPLICATION.TITLE]")), 84, 84)}</Complication>
    <Complication type="SHORT_TEXT">{lit("data", "wake_short", empty_gauge() + labels(param("%s", "[COMPLICATION.TEXT]"), param("%s", "[COMPLICATION.TITLE]")), 84, 84)}</Complication>
    <Complication type="EMPTY" />
  </ComplicationSlot>'''
FIT = "com.fitbit.FitbitMobile/com.fitbit.complications.offloadable.heartrate.OffloadableHeartRateComplicationDataSourceService"
WEA = "com.google.android.apps.weather/com.google.android.wearable.weather.pixel.ui.complications.currentweather.CWComplicationService"
bottom = f'''<ComplicationSlot slotId="2" name="slot_bottom" displayName="slot_bottom" x="145" y="374" width="160" height="50" supportedTypes="SHORT_TEXT EMPTY">
    <DefaultProviderPolicy defaultSystemProvider="NEXT_EVENT" defaultSystemProviderType="SHORT_TEXT" />
    <BoundingBox x="0" y="0" width="160" height="50" />
    <Variant mode="AMBIENT" target="alpha" value="0" />
    <Complication type="SHORT_TEXT">{lit("data", "wake_bottom", text(10, 0, 140, 19, 14.5, SOFT, param("%s", "[COMPLICATION.TITLE]"), "NORMAL") + text(20, 19, 120, 28, 22, WHITE, param("%s", "[COMPLICATION.TEXT]"), "NORMAL"), 160, 50)}</Complication>
    <Complication type="EMPTY" />
  </ComplicationSlot>'''

FONTS = {"rubik": "", "nunito": "n", "nunito_solid": "f", "tilt": "t", "unbounded": "u"}   # opzione -> prefisso delle immagini
SOLID = ("f", "t")                               # Nunito pieno e Tilt Neon non hanno un interno vuoto: prendono solo una sfumatura
def cell(prefix):
    """Larghezza e altezza della cifra, lette dal PNG."""
    return struct.unpack(">II", (OUT.parent.parent / f"drawable-nodpi/{prefix}0.png").read_bytes()[16:24])
name = lambda p, kind: "na" if p + kind == "fa" else p + kind         # Nunito pieno diventa contorno nell'always-on
def clock(kind, color):
    """kind: d (attivo) o a (always-on)."""
    def one(p):
        p = name(p, kind); w, h = cell(p); top = 225 - h - 5
        t = lambda y, f: f'<TimeText x="0" y="{y}" width="{2 * w}" height="{h}" format="{f}" hourFormat="SYNC_TO_DEVICE" align="CENTER"><BitmapFont family="{p}" size="{h}" color="{color}" /></TimeText>'
        return f'<DigitalClock x="{225 - w}" y="{top}" width="{2 * w}" height="{2 * h + 10}">{t(0, "hh")}{t(h + 10, "mm")}</DigitalClock>'
    return choose("font", **{k: one(p) for k, p in FONTS.items()})
HOUR = "([IS_24_HOUR_MODE] ? [HOUR_0_23] : [HOUR_1_12])"
def halo(color):
    """Bagliore dietro le cifre: una cifra per volta, perche' ogni immagine esce dal proprio riquadro."""
    def one(p):
        w, h = cell(p + "d"); W, H_ = cell(p + "g"); m = (W - w) // 2; out = ""
        for x, y, e in ((225 - w, 220 - h, f"floor({HOUR} / 10)"), (225, 220 - h, f"{HOUR} % 10"), (225 - w, 230, "floor([MINUTE] / 10)"), (225, 230, "[MINUTE] % 10")):
            out += f'''<PartText x="{x - m}" y="{y - m}" width="{W}" height="{H_}"><Text align="CENTER"><BitmapFont family="{p}g" size="{H_}" color="{color}">
              <Template>%s<Parameter expression="numberFormat(&quot;0&quot;, {e})" /></Template></BitmapFont></Text></PartText>'''
        return group(f"halo_{p or 'r'}", out)
    return choose("font", **{k: one(p) for k, p in FONTS.items()})
date = lambda c: text(145, 38, 160, 28, 21, c, param("%s %d", "[DAY_OF_WEEK_S]", "[DAY]"), "NORMAL")
def bitmap(p):
    w, h = cell(p)
    return f'<BitmapFont name="{p}">' + "".join(f'<Character name="{i}" resource="{p}{i}" width="{w}" height="{h}" />' for i in range(10)) + '</BitmapFont>'
fonts = "".join(bitmap(p) for p in dict.fromkeys([name(p, k) for p in FONTS.values() for k in "dag"] + [p + "s" for p in FONTS.values() if p not in SOLID]))
BAT, STEP = f"([BATTERY_PERCENT] / 100 )", f"clamp([STEP_PERCENT] / 100, 0, 1)"

# id, luce ore, luce minuti, cifre, ombra cifre, batteria. Solo canyon ha il secondo colore originale:
# negli altri il colore principale (dallo screenshot) e' la luce dei minuti, il resto e' provvisorio.
PALETTES = [("canyon", "FF7A45", "FE006F", "FFE0EA", "CD4684", "FFBED7"), ("cyan", "4E8DFF", "86F1FF", "E6FCFF", "3F93A6", "C2F7FF"),
            ("lime", "1FC78A", "92FD00", "F0FFDC", "5E9A1C", "D3FF93"), ("violet", "FF6FC4", "AD5FFB", "F3E8FF", "8A55BF", "DCC0FF"),
            ("rose", "FF9A62", "FF297C", "FFE4EC", "CC4A78", "FFC2D6"), ("sage", "C2B36A", "7C9458", "F1F6E6", "71865A", "CBD8B4"),
            ("cream", "D99C6C", "EBC48F", "FFF8F1", "9A8876", "F3E7DB")]
palettes = "".join(f'<ColorOption id="{i}" displayName="palette_{i}" colors="{" ".join("#FF" + c for c in cs)}" />' for i, *cs in PALETTES)

BLACK = f'<PartDraw {FULL}><Rectangle {FULL}><Fill color="#FF000000" /></Rectangle></PartDraw>'
UNLIT = picture("silk_ab", "#FFFFFFFF", 36)
def ignite(name, colors, pale, bloom, core):
    """Dove la luce tocca la Seta ogni linea si accende: alone del suo colore e cuore quasi bianco."""
    return group(name, through("silk_bloom", colors, bloom) + through("silk_core", pale, core))
def rays(low, top, drop=110):
    hour = lambda c="", t="": rot("glow_hour", H, c).replace("<Transform", t + "<Transform", 1)
    warm = daylight(group("hour_day", tinted(hour)), group("hour_palette", "")) if low != top else ""
    return rot("glow_hour", H, low) + warm + rot("glow_minute", M, top, SCREEN) + choose("motion", fluid=group("drops", drops(top, low, drop)))
light_none = BLACK + rays(C(0), C(1)) + shadow("#FF000000")
light_silk = (BLACK + rays(C(0), C(1)) + weave("silk_a") + weave("silk_b")
              + ignite("lit_hands", rays(C(0), C(1)), rays(C(2), C(2)), 215, 230) + shadow("#FF000000") + UNLIT)     # Seta al buio: bianca, quasi trasparente
def drops_lit(name, colors, pale):
    """Gocce accese dalla luce, ognuna con il suo riflesso chiaro."""
    return group(name, through("dew", colors, 255) + through("dew_shine", pale, 200))
light_rugiada = (BLACK + group("dew_mist", rays(C(0), C(1)), attrs=' alpha="75"') + drops_lit("dew_hands", rays(C(0), C(1)) + rays(C(0), C(1)), rays(C(2), C(2)))
                 + shadow("#FF000000") + picture("dew", "#FFFFFFFF", 28))
def under(mesh, top, low, alpha, veil):
    """Digitale: le luci sotto un velo traforato (onde o trattini), che resta fermo."""
    return BLACK + lights(top, low, alpha) + picture(mesh, "", veil) + picture("rim")
under_none = BLACK + lights(C(1), C(0), 150, 90) + picture("rim")
under_silk = under("waves", C(1), C(0), 255, 140) + UNLIT + ignite("lit_sea", lights(C(1), C(0), 255), lights(C(2), C(2), 255), 180, 185)
under_rugiada = under("dew_veil", C(1), C(0), 255, 225) + picture("dew", "#FFFFFFFF", 26) + through("dew_shine", lights(C(2), C(2), 255), 190)
light = choose("effect", none=group("light_none", light_none), rugiada=group("light_rugiada", light_rugiada), silk=group("light_silk", light_silk))
hands = rot("hand_hour", H, w=80) + rot("hand_minute", M, w=80)
digits = group("digits", clock("d", C(2)))
glow = group("glow", halo(C(2)), attrs=' alpha="150"')
def veil(color, alpha):
    return f'<PartDraw {FULL} alpha="{alpha}"><Rectangle {FULL}><Fill color="{color}" /></Rectangle></PartDraw>'
def glass(colors, shade, soft, over):
    """Vetro satinato piatto: dentro la cifra passa il colore della luce, non il disegno. over: le cifre vere e proprie."""
    def one(k, p):
        full = p in SOLID; s = p + ("d" if full else "s"); w, h = cell(s)
        t = lambda y, f: f'<TimeText x="0" y="{y}" width="{2 * w}" height="{h}" format="{f}" hourFormat="SYNC_TO_DEVICE" align="CENTER"><BitmapFont family="{s}" size="{h}" color="#FFFFFFFF" /></TimeText>'
        cut = f'<DigitalClock x="{225 - w}" y="{220 - h}" width="{2 * w}" height="{2 * h + 10}"{MASK}>{t(0, "hh")}{t(h + 10, "mm")}</DigitalClock>'
        pane = group("glass_" + k, (colors if full else BLACK + colors + shade + veil(C(2), 40)) + cut, attrs=f' alpha="{soft if full else 255}"')
        return group("digits_" + k, over + pane if full else pane + over)
    return choose("font", **{k: one(k, p) for k, p in FONTS.items()})
glass_sea = glass(lights(C(1), C(0), 205, 110), "", 75, digits)
# Misto: cifre chiare nella luce, colorate in ombra, senza toccare cio' che sta sotto
lit_digits = group("digits_lit", halo(C(2)) + clock("d", C(2)) + shadow("#FFFFFFFF", MASK, "", f"({H} >= {M} ? {H} - 360 : {H})", M))
dark_digits = group("digits_dark", halo(C(3)) + clock("d", C(3)) + shadow("#FFFFFFFF", MASK))
two_tone = group("digits_mixed", glass(rays(C(0), C(1)), shadow("#FF000000"), 60, lit_digits + dark_digits))
digits_aod = group("digits_aod", clock("a", C(3)))
edge_luce = f'''<PartDraw {FULL}>{arc((225, 225), 215, 190, 350, 2.4, TRACK)}{arc((225, 225), 215, 10, 170, 2.4, TRACK)}
      {arc((225, 225), 215, 190, 350, 6, C(4), ("endAngle", f"190 + 160 * {BAT}"))}
      {arc((225, 225), 215, 10, 170, 6, C(1), ("startAngle", f"170 - 160 * {STEP}"))}
      {arc((225, 225), 215, 188, 350, 7, "#FF000000", None, UP)}{arc((225, 225), 215, 10, 172, 7, "#FF000000", None, DOWN)}</PartDraw>
    {tip(225, 225, 215, f"(190 + 160 * {BAT})", C(4), 450, 450)}{tip(225, 225, 215, f"(170 - 160 * {STEP})", C(1), 450, 450)}'''
CUT = lambda v: f"160 / 34 * round(34 * {v})"
edge_rugiada = (picture("edge_left", C(4)) + picture("edge_right", C(1))
              + cover((225, 225), 213, 20, 450, 190, 350, ("startAngle", f"190 + {CUT(BAT)}")) + cover((225, 225), 213, 20, 450, 10, 170, ("endAngle", f"170 - {CUT(STEP)}"))
              + picture("edge_left", SOFT, 60) + picture("edge_right", SOFT, 60))
HUB = lambda c: f'<PartImage x="213" y="213" width="24" height="24" tintColor="{c}"><Image resource="hub" /></PartImage>'
core = lambda c, t="": rot("baton_hour_core", H, c, w=40).replace("<Transform", t + "<Transform", 1)
crossing = group("crossing", rot("baton_shade", M, "#FF000000", w=40) + rot("baton_hour_core", H, "", MASK, w=40))      # ombra solo dove le lancette si incrociano
batons = (rot("baton_hour", H, "#FFFFFFFF", w=40) + core(C(0)) + daylight(group("baton_day", tinted(core)), group("baton_palette", "")) + crossing
          + rot("baton_minute", M, "#FFFFFFFF", w=40) + rot("baton_minute_core", M, C(1), w=40) + HUB(C(2)))
analog = picture("ticks", C(3)) + batons
analog_aod = rot("pill_hour_aod", H, C(3), w=40) + rot("pill_minute_aod", M, C(3), w=40)
def second(res, w, tint=C(4)):
    return f'''<SecondHand resource="{res}" x="{(450 - w) // 2}" y="0" width="{w}" height="450" {PIV} tintColor="{tint}"><Sweep frequency="15" /></SecondHand>'''
def seconds(*hs):
    return f'<AnalogClock {FULL}><Variant mode="AMBIENT" target="alpha" value="0" />{"".join(hs)}</AnalogClock>'

sweep = seconds(second("hand_second", 12))

xml = f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="450" height="450" clipShape="CIRCLE">
  <Metadata key="CLOCK_TYPE" value="DIGITAL" /><Metadata key="PREVIEW_TIME" value="10:09:32" />
  <UserConfigurations>
    <ColorConfiguration id="palette" displayName="palette" defaultValue="canyon">
      {palettes}
    </ColorConfiguration>
    <BooleanConfiguration id="daylight" displayName="daylight" defaultValue="TRUE" />
    <ListConfiguration id="effect" displayName="effect" defaultValue="silk">
      <ListOption id="none" displayName="effect_none" icon="opt_effect_none" /><ListOption id="rugiada" displayName="effect_rugiada" icon="opt_effect_rugiada" /><ListOption id="silk" displayName="effect_silk" icon="opt_effect_silk" />
    </ListConfiguration>
    <ListConfiguration id="layout" displayName="layout" defaultValue="mixed">
      <ListOption id="mixed" displayName="layout_mixed" icon="opt_layout_mixed" /><ListOption id="analog" displayName="layout_analog" icon="opt_layout_analog" /><ListOption id="digital" displayName="layout_digital" icon="opt_layout_digital" />
    </ListConfiguration>
    <ListConfiguration id="font" displayName="font" defaultValue="rubik">
      {"".join(f'<ListOption id="{k}" displayName="font_{k}" icon="opt_font_{k}" />' for k in FONTS)}
    </ListConfiguration>
    <ListConfiguration id="motion" displayName="motion" defaultValue="eco">
      <ListOption id="eco" displayName="motion_eco" icon="opt_motion_eco" /><ListOption id="fluid" displayName="motion_fluid" icon="opt_motion_fluid" />
    </ListConfiguration>
  </UserConfigurations>
  <BitmapFonts>{fonts}</BitmapFonts>
  <Scene backgroundColor="#FF000000">
  {PIN}
  <Group name="interactive" {FULL}>
    <Variant mode="AMBIENT" target="alpha" value="0" />
    {lit("light", "wake_light", group("light", choose("layout", mixed=group("light_mixed", light), analog=group("light_analog", light), digital=group("light_digital", choose("effect", none=group("under_none", under_none), rugiada=group("under_rugiada", under_rugiada), silk=group("under_silk", under_silk))))), off=0.5)}
    {lit("light", "wake_edges", group("hands", choose("layout", mixed=group("hands_mixed", hands), analog=group("hands_analog", hands))), off=0.5)}
    {choose("layout", digital=glow)}
    {choose("layout", mixed=two_tone, digital=group("digital_glass", glass_sea), analog=group("analog", analog))}
    {lit("hands", "wake_batons", choose("layout", mixed=group("batons", batons)), off=0.8)}
    {lit("data", "wake_arcs", effects(group("edge_luce", edge_luce), group("edge_rugiada", edge_rugiada)), off=0.7)}
    {date(WHITE)}
  </Group>
  {side(0, 12, "slot_left", FIT, "SHORT_TEXT", "HEART_RATE", "SHORT_TEXT", C(1))}
  {side(1, 354, "slot_right", WEA, "RANGED_VALUE", "SUNRISE_SUNSET", "SHORT_TEXT", C(0))}
  {bottom}
  {choose("motion", fluid=group("seconds", '<Variant mode="AMBIENT" target="alpha" value="0" />' + lit("data", "wake_seconds", choose("layout", mixed=group("seconds_mixed", sweep), analog=group("seconds_analog", sweep)))))}
  <Group name="always_on" {FULL} alpha="0">
    <Variant mode="AMBIENT" target="alpha" value="205" duration="0.5" />
    <Transform target="x" value="[MINUTE] % 5 - 2" /><Transform target="y" value="floor([MINUTE] / 5) % 5 - 2" />
    {choose("layout", mixed=digits_aod, digital=digits_aod, analog=group("analog_aod", analog_aod))}
    {date(C(3))}
  </Group>
  </Scene>
</WatchFace>
'''
xml = xml.replace('" >= ', '" &gt;= ').replace(">= (", "&gt;= (")
OUT.write_text(xml, encoding="utf-8")
