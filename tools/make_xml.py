"""Scrive res/raw/watchface.xml. Uso: python make_xml.py"""
import struct
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "res/raw/watchface.xml"
H, M = "([HOUR_0_11] * 30 + [MINUTE] * 0.5)", "([MINUTE] * 6)"
END = f"({H} >= {M} ? {H} : {H} + 360)"          # settore buio: dai minuti alle ore, in senso orario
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

def choose(cid, **options):
    return f'<ListConfiguration id="{cid}">' + "".join(f'<ListOption id="{k}">{v}</ListOption>' for k, v in options.items()) + '</ListConfiguration>'

def group(name, body, size=450, attrs=""):
    return f'<Group name="{name}" x="0" y="0" width="{size}" height="{size}"{attrs}>{body}</Group>'

def picture(res, tint="", alpha=255, size=450, inner=""):
    t = f' tintColor="{tint}"' if tint else ""
    return f'<PartImage x="0" y="0" width="{size}" height="{size}" {PIV} alpha="{alpha}"{t}>{inner}<Image resource="{res}" /></PartImage>'

# --- luce fluida: la trama resta ferma, sotto scorrono i colori ---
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
    """I colori sotto la trama. In Eco sono fermi; in Fluido scivolano verso il lato basso, ognuno col suo passo."""
    eco = pour("under_top", 640, top, alpha) + pour("under_low", 640, low, alpha, blend=SCREEN)
    fluid = (pour("under_top", 640, top, alpha, f"-0.8 * {AX}", f"0.7 * {AY}", f"-0.8 * {AX}")
             + pour("under_low", 640, low, alpha, f"-1.4 * {AX}", f"1.3 * {AY}", f"-0.4 * {AX} + 0.4 * {AY}", SCREEN) + drops(top, low, drop))
    return choose("motion", eco=group("sea_eco", eco), fluid=group("sea_fluid", fluid))
def through(res, body, alpha):
    """Lascia passare le luci solo dove c'e' la trama (maschera)."""
    m = f'<PartImage {FULL} {PIV} renderMode="MASK"><Image resource="{res}" /></PartImage>'
    return group("through_" + res, body + m, attrs=f' alpha="{alpha}"')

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
    """Arco da 270 gradi in un riquadro 84x84: continuo per Luce, a trattini per Trama."""
    end = f"-135 + 270 * {frac}"
    cut = f"-135 + 18 * round(15 * {frac})"
    luce = f'''<PartDraw {BOX}>{track()}{arc((42, 42), 32, -135, 135, 4.8, color, ("endAngle", end))}{arc((42, 42), 32, -139, 135, 5, "#FF000000", None, UP)}</PartDraw>
      {tip(42, 42, 32, "(" + end + ")", color, 84, 84)}'''
    trama = picture("gauge_dash", color, 255, 84) + cover((42, 42), 32, 13, 84, -135, 135, ("startAngle", cut)) + picture("gauge_dash", SOFT, 70, 84)
    return group("arc", choose("effect", luce=group("arc_luce", luce, 84), trama=group("arc_trama", trama, 84)), 84) + labels(value, label)
empty_gauge = lambda: group("arc", choose("effect", luce=f"<PartDraw {BOX}>{track()}</PartDraw>", trama=picture("gauge_dash", SOFT, 70, 84)), 84)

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
    <Complication type="RANGED_VALUE">{gauge(RV, color, param("%s", "[COMPLICATION.TEXT]"), param("%s", "[COMPLICATION.TITLE]"))}</Complication>
    <Complication type="SHORT_TEXT">{empty_gauge()}{labels(param("%s", "[COMPLICATION.TEXT]"), param("%s", "[COMPLICATION.TITLE]"))}</Complication>
    <Complication type="EMPTY" />
  </ComplicationSlot>'''
FIT = "com.fitbit.FitbitMobile/com.fitbit.complications.offloadable.heartrate.OffloadableHeartRateComplicationDataSourceService"
WEA = "com.google.android.apps.weather/com.google.android.wearable.weather.pixel.ui.complications.currentweather.CWComplicationService"
bottom = f'''<ComplicationSlot slotId="2" name="slot_bottom" displayName="slot_bottom" x="145" y="374" width="160" height="50" supportedTypes="SHORT_TEXT EMPTY">
    <DefaultProviderPolicy defaultSystemProvider="NEXT_EVENT" defaultSystemProviderType="SHORT_TEXT" />
    <BoundingBox x="0" y="0" width="160" height="50" />
    <Variant mode="AMBIENT" target="alpha" value="0" />
    <Complication type="SHORT_TEXT">{text(10, 0, 140, 19, 14.5, SOFT, param("%s", "[COMPLICATION.TITLE]"), "NORMAL")}{text(20, 19, 120, 28, 22, WHITE, param("%s", "[COMPLICATION.TEXT]"), "NORMAL")}</Complication>
    <Complication type="EMPTY" />
  </ComplicationSlot>'''

FONTS = {"rubik": "", "nunito": "n", "nunito_solid": "f", "tilt": "t", "unbounded": "u"}   # opzione -> prefisso delle immagini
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
fonts = "".join(bitmap(p) for p in dict.fromkeys(name(p, k) for p in FONTS.values() for k in "dag"))
TURN = -70                                       # gradi percorsi dalla luce al risveglio
WAKE = f"(1 - [REFERENCE.wake] / {TURN})"         # da 0 a 1 durante il risveglio, poi fisso a 1
SPIN = f'<Variant mode="AMBIENT" target="angle" value="{TURN}" interpolation="EASE_OUT" />'
BAT, STEP = f"([BATTERY_PERCENT] / 100 * {WAKE})", f"(clamp([STEP_PERCENT] / 100, 0, 1) * {WAKE})"

# id, luce ore, luce minuti, cifre, ombra cifre, batteria. Solo canyon ha il secondo colore originale:
# negli altri il colore principale (dallo screenshot) e' la luce dei minuti, il resto e' provvisorio.
PALETTES = [("canyon", "FF7A45", "FE006F", "FFE0EA", "CD4684", "FFBED7"), ("cyan", "4E8DFF", "86F1FF", "E6FCFF", "3F93A6", "C2F7FF"),
            ("lime", "1FC78A", "92FD00", "F0FFDC", "5E9A1C", "D3FF93"), ("violet", "FF6FC4", "AD5FFB", "F3E8FF", "8A55BF", "DCC0FF"),
            ("rose", "FF9A62", "FF297C", "FFE4EC", "CC4A78", "FFC2D6"), ("sage", "C2B36A", "7C9458", "F1F6E6", "71865A", "CBD8B4"),
            ("cream", "D99C6C", "EFDFD0", "FFF8F1", "9A8876", "F3E7DB")]
palettes = "".join(f'<ColorOption id="{i}" displayName="palette_{i}" colors="{" ".join("#FF" + c for c in cs)}" />' for i, *cs in PALETTES)

BLACK = f'<PartDraw {FULL}><Rectangle {FULL}><Fill color="#FF000000" /></Rectangle></PartDraw>'
UNLIT = picture("silk_ab", "#FFFFFFFF", 36)
def ignite(name, colors, pale, bloom, core):
    """Dove la luce tocca la Seta ogni linea si accende: alone del suo colore e cuore quasi bianco."""
    return group(name, through("silk_bloom", colors, bloom) + through("silk_core", pale, core))
def rays(low, top, drop=110):
    return rot("glow_hour", H, low) + rot("glow_minute", M, top, SCREEN) + choose("motion", fluid=group("drops", drops(top, low, drop)))
light_luce = (BLACK + rays(C(0), C(1))
              + choose("silk", on=weave("silk_a")) + choose("silk", on=weave("silk_b"))
              + choose("silk", on=ignite("lit_hands", rays(C(0), C(1)), rays(C(2), C(2)), 215, 230)) + shadow("#FF000000")
              + choose("silk", on=group("silk_shade", UNLIT)))     # Seta al buio: bianca, quasi trasparente
light_trama = (BLACK + rot("dash_hour", H, C(0)) + rot("dash_minute", M, C(1)) + shadow("#FF000000") + picture("dash_ab", C(3), 46)
               + choose("motion", fluid=group("flow", through("dash_ab", lights(C(1), C(0), 255), 100))))
def under(mesh, top, low, alpha, veil):
    """Digitale: le luci sotto un velo traforato (onde o trattini), che resta fermo."""
    return BLACK + lights(top, low, alpha) + picture(mesh, "", veil) + picture("rim")
bare = BLACK + lights(C(1), C(0), 150, 90) + picture("rim")                          # Luce digitale senza Seta
under_luce = choose("silk", on=group("silk_on", under("waves", C(1), C(0), 255, 140) + UNLIT
                    + ignite("lit_sea", lights(C(1), C(0), 255), lights(C(2), C(2), 255), 180, 185)), off=group("silk_off", bare))
under_trama = under("mesh", C(4), C(0), 225, 255)
light = choose("effect", luce=group("light_luce", light_luce), trama=group("light_trama", light_trama))
hands = rot("hand_hour", H, w=80) + rot("hand_minute", M, w=80)
digits = group("digits", clock("d", C(2)))
glow = group("glow", halo(C(2)))
MASK = ' renderMode="MASK"'                      # Misto: cifre chiare nella luce, colorate in ombra, senza toccare cio' che sta sotto
lit_digits = group("digits_lit", halo(C(2)) + clock("d", C(2)) + shadow("#FFFFFFFF", MASK, SPIN, f"({H} >= {M} ? {H} - 360 : {H})", M))
dark_digits = group("digits_dark", halo(C(3)) + clock("d", C(3)) + shadow("#FFFFFFFF", MASK, SPIN))
two_tone = group("digits_mixed", lit_digits + dark_digits)
digits_aod = group("digits_aod", clock("a", C(3)))
edge_luce = f'''<PartDraw {FULL}>{arc((225, 225), 215, 190, 350, 2.4, TRACK)}{arc((225, 225), 215, 10, 170, 2.4, TRACK)}
      {arc((225, 225), 215, 190, 350, 6, C(4), ("endAngle", f"190 + 160 * {BAT}"))}
      {arc((225, 225), 215, 10, 170, 6, C(1), ("startAngle", f"170 - 160 * {STEP}"))}
      {arc((225, 225), 215, 188, 350, 7, "#FF000000", None, UP)}{arc((225, 225), 215, 10, 172, 7, "#FF000000", None, DOWN)}</PartDraw>
    {tip(225, 225, 215, f"(190 + 160 * {BAT})", C(4), 450, 450)}{tip(225, 225, 215, f"(170 - 160 * {STEP})", C(1), 450, 450)}'''
CUT = lambda v: f"160 / 26 * round(26 * {v})"
edge_trama = (picture("edge_left", C(4)) + picture("edge_right", C(1))
              + cover((225, 225), 213, 20, 450, 190, 350, ("startAngle", f"190 + {CUT(BAT)}")) + cover((225, 225), 213, 20, 450, 10, 170, ("endAngle", f"170 - {CUT(STEP)}"))
              + picture("edge_left", SOFT, 60) + picture("edge_right", SOFT, 60))
HUB = lambda c: f'<PartImage x="213" y="213" width="24" height="24" tintColor="{c}"><Image resource="hub" /></PartImage>'
batons = rot("baton_hour", H, C(2), w=40) + rot("baton_hour_core", H, C(0), w=40) + rot("baton_minute", M, C(2), w=40) + rot("baton_minute_core", M, C(1), w=40) + HUB(C(2))
analog = picture("ticks", C(3)) + batons
analog_aod = rot("pill_hour_aod", H, C(3), w=40) + rot("pill_minute_aod", M, C(3), w=40)
def second(res, w, tint=C(4)):
    return f'''<SecondHand resource="{res}" x="{(450 - w) // 2}" y="0" width="{w}" height="450" {PIV} tintColor="{tint}"><Sweep frequency="15" /></SecondHand>'''
def seconds(*hs):
    return f'<AnalogClock {FULL}><Variant mode="AMBIENT" target="alpha" value="0" />{"".join(hs)}</AnalogClock>'

sweep = choose("effect", luce=seconds(second("hand_second", 12)), trama=seconds(second("dash_second", 450), second("hand_second", 12)))

xml = f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="450" height="450" clipShape="CIRCLE">
  <Metadata key="CLOCK_TYPE" value="DIGITAL" /><Metadata key="PREVIEW_TIME" value="10:09:32" />
  <UserConfigurations>
    <ColorConfiguration id="palette" displayName="palette" defaultValue="canyon">
      {palettes}
    </ColorConfiguration>
    <ListConfiguration id="effect" displayName="effect" defaultValue="luce">
      <ListOption id="luce" displayName="effect_luce" icon="opt_effect_luce" /><ListOption id="trama" displayName="effect_trama" icon="opt_effect_trama" />
    </ListConfiguration>
    <ListConfiguration id="silk" displayName="silk" defaultValue="on">
      <ListOption id="on" displayName="silk_on" icon="opt_silk_on" /><ListOption id="off" displayName="silk_off" icon="opt_silk_off" />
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
  <Group name="interactive" {FULL}>
    <Variant mode="AMBIENT" target="alpha" value="0" />
    <Group name="light" {FULL} {PIV}>{SPIN}<Reference name="wake" source="angle" defaultValue="0" />
      {choose("layout", mixed=group("light_mixed", light), analog=group("light_analog", light), digital=group("light_digital", choose("effect", luce=group("under_luce", under_luce), trama=group("under_trama", under_trama))))}</Group>
    <Group name="hands" {FULL} {PIV}>{SPIN}{choose("layout", mixed=group("hands_mixed", hands), analog=group("hands_analog", hands))}</Group>
    {choose("effect", luce=group("glow_luce", choose("layout", digital=glow)), trama=group("glow_trama", choose("layout", digital=group("glow_color", halo(C(1))))))}
    {choose("layout", mixed=two_tone, digital=group("digits_digital", choose("effect", luce=digits, trama=group("digits_trama", clock("d", C(1))))), analog=group("analog", analog))}
    {choose("layout", mixed=group("batons", batons, attrs=f" {PIV}").replace(">", ">" + SPIN, 1))}
    {choose("effect", luce=group("edge_luce", edge_luce), trama=group("edge_trama", edge_trama))}
    {date(WHITE)}
  </Group>
  {side(0, 12, "slot_left", FIT, "SHORT_TEXT", "HEART_RATE", "SHORT_TEXT", C(1))}
  {side(1, 354, "slot_right", WEA, "RANGED_VALUE", "SUNRISE_SUNSET", "SHORT_TEXT", C(0))}
  {bottom}
  {choose("motion", fluid=group("seconds", choose("layout", mixed=group("seconds_mixed", sweep), analog=group("seconds_analog", sweep))))}
  <Group name="always_on" {FULL} alpha="0">
    <Variant mode="AMBIENT" target="alpha" value="205" />
    <Transform target="x" value="[MINUTE] % 5 - 2" /><Transform target="y" value="floor([MINUTE] / 5) % 5 - 2" />
    {choose("layout", mixed=digits_aod, digital=digits_aod, analog=group("analog_aod", analog_aod))}
    {date(C(3))}
  </Group>
  </Scene>
</WatchFace>
'''
xml = xml.replace('" >= ', '" &gt;= ').replace(">= (", "&gt;= (")
OUT.write_text(xml, encoding="utf-8")
