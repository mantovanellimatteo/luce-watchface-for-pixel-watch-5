"""Scrive res/raw/watchface.xml. Uso: python make_xml.py"""
import struct
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "res/raw/watchface.xml"
H, M = "([HOUR_0_11] * 30 + [MINUTE] * 0.5)", "([MINUTE] * 6)"
END = f"({H} >= {M} ? {H} : {H} + 360)"          # settore buio: dai minuti alle ore, in senso orario
C = lambda i: f"[CONFIGURATION.palette.{i}]"      # 0 luce ore, 1 luce minuti, 2 cifre, 3 ombra cifre e always-on, 4 batteria
FULL = 'x="0" y="0" width="450" height="450"'
PIV = 'pivotX="0.5" pivotY="0.5"'
WHITE, SOFT, TRACK = "#FFFBEAF1", "#FFC9A3B5", "#59FFDCEB"

def rot(res, ang, tint="", extra="", w=450):
    t = f' tintColor="{tint}"' if tint else ""
    return f'''<PartImage x="{(450 - w) // 2}" y="0" width="{w}" height="450" {PIV}{t}{extra}>
      <Transform target="angle" value="{ang}" /><Image resource="{res}" /></PartImage>'''

def shadow(color, blend="", spin=""):
    return f'''<PartDraw {FULL} {PIV}{blend}>{spin}<Arc centerX="225" centerY="225" width="226" height="226" startAngle="0" endAngle="360">
      <Stroke color="{color}" thickness="226" cap="BUTT" />
      <Transform target="startAngle" value="{M}" /><Transform target="endAngle" value="{END}" /></Arc></PartDraw>'''

def weave(res, s):
    img = f'<Image resource="{res}" />'
    base = f'<PartImage {FULL} {PIV} alpha="105" blendMode="OVERLAY">'
    ax, ay = "clamp([ACCELEROMETER_ANGLE_X], -45, 45)", "clamp([ACCELEROMETER_ANGLE_Y], -45, 45)"
    g = f'<Gyro angle="{s} * ({ax} * 0.4 + {ay} * 0.22)" x="{s} * {ax} * 0.12" y="{s} * {ay} * 0.12" />'
    return f'''<ListConfiguration id="motion"><ListOption id="eco">{base}{img}</PartImage></ListOption>
      <ListOption id="fluid">{base}{g}{img}</PartImage></ListOption></ListConfiguration>'''

def choose(cid, **options):
    return f'<ListConfiguration id="{cid}">' + "".join(f'<ListOption id="{k}">{v}</ListOption>' for k, v in options.items()) + '</ListConfiguration>'

def group(name, body, size=450, attrs=""):
    return f'<Group name="{name}" x="0" y="0" width="{size}" height="{size}"{attrs}>{body}</Group>'

def picture(res, tint="", alpha=255, size=450, inner=""):
    t = f' tintColor="{tint}"' if tint else ""
    return f'<PartImage x="0" y="0" width="{size}" height="{size}" {PIV} alpha="{alpha}"{t}>{inner}<Image resource="{res}" /></PartImage>'

def field(res, s):
    """Trattini di fondo, appena visibili; in Fluido seguono il polso."""
    ax, ay = "clamp([ACCELEROMETER_ANGLE_X], -45, 45)", "clamp([ACCELEROMETER_ANGLE_Y], -45, 45)"
    g = f'<Gyro angle="{s} * ({ax} * 0.4 + {ay} * 0.22)" />'
    return choose("motion", eco=picture(res, C(3), 46), fluid=picture(res, C(3), 46, inner=g))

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

FONTS = {"rubik": "", "nunito": "n", "tilt": "t", "unbounded": "u"}   # opzione -> prefisso delle immagini
def cell(prefix):
    """Larghezza e altezza della cifra, lette dal PNG."""
    return struct.unpack(">II", (OUT.parent.parent / f"drawable-nodpi/{prefix}0.png").read_bytes()[16:24])
def clock(kind, color):
    """kind: d (attivo) o a (always-on)."""
    def one(p):
        w, h = cell(p + kind); top = 225 - h - 5
        t = lambda y, f: f'<TimeText x="0" y="{y}" width="{2 * w}" height="{h}" format="{f}" hourFormat="SYNC_TO_DEVICE" align="CENTER"><BitmapFont family="{p + kind}" size="{h}" color="{color}" /></TimeText>'
        return f'<DigitalClock x="{225 - w}" y="{top}" width="{2 * w}" height="{2 * h + 10}">{t(0, "hh")}{t(h + 10, "mm")}</DigitalClock>'
    return choose("font", **{k: one(p) for k, p in FONTS.items()})
date = lambda c: text(145, 38, 160, 28, 21, c, param("%s %d", "[DAY_OF_WEEK_S]", "[DAY]"), "NORMAL")
def bitmap(p):
    w, h = cell(p)
    return f'<BitmapFont name="{p}">' + "".join(f'<Character name="{i}" resource="{p}{i}" width="{w}" height="{h}" />' for i in range(10)) + '</BitmapFont>'
fonts = "".join(bitmap(p + k) for p in FONTS.values() for k in "da")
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
light_luce = BLACK + rot("glow_hour", H, C(0)) + rot("glow_minute", M, C(1), ' blendMode="SCREEN"') + weave("silk_a", 1) + weave("silk_b", -1) + shadow("#FF000000")
light_trama = BLACK + rot("dash_hour", H, C(0)) + rot("dash_minute", M, C(1)) + shadow("#FF000000") + field("dash_a", 1) + field("dash_b", -1)
hands = rot("hand_hour", H, w=80) + rot("hand_minute", M, w=80)
digits = group("digits", clock("d", C(2)))
shade = shadow(C(3), ' blendMode="MULTIPLY"', SPIN)      # mai in un gruppo: MULTIPLY deve vedere le cifre sotto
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
analog = picture("ticks", C(3)) + rot("pill_hour", H, C(2), w=40) + rot("pill_minute", M, C(2), w=40) + HUB(C(2))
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
      <ListOption id="luce" displayName="effect_luce" /><ListOption id="trama" displayName="effect_trama" />
    </ListConfiguration>
    <ListConfiguration id="layout" displayName="layout" defaultValue="mixed">
      <ListOption id="mixed" displayName="layout_mixed" /><ListOption id="analog" displayName="layout_analog" /><ListOption id="digital" displayName="layout_digital" />
    </ListConfiguration>
    <ListConfiguration id="font" displayName="font" defaultValue="rubik">
      {"".join(f'<ListOption id="{k}" displayName="font_{k}" />' for k in FONTS)}
    </ListConfiguration>
    <ListConfiguration id="motion" displayName="motion" defaultValue="eco">
      <ListOption id="eco" displayName="motion_eco" /><ListOption id="fluid" displayName="motion_fluid" />
    </ListConfiguration>
  </UserConfigurations>
  <BitmapFonts>{fonts}</BitmapFonts>
  <Scene backgroundColor="#FF000000">
  <Group name="interactive" {FULL}>
    <Variant mode="AMBIENT" target="alpha" value="0" />
    <Group name="light" {FULL} {PIV}>{SPIN}<Reference name="wake" source="angle" defaultValue="0" />
      {choose("effect", luce=group("light_luce", light_luce), trama=group("light_trama", light_trama))}</Group>
    {choose("effect", trama=group("calm", picture("veil_text") + choose("layout", mixed=picture("veil_digits"), digital=picture("veil_digits"))))}
    <Group name="hands" {FULL} {PIV}>{SPIN}{choose("layout", mixed=group("hands_mixed", hands), analog=group("hands_analog", hands))}</Group>
    {choose("layout", mixed=digits, digital=digits, analog=group("analog", analog))}
    {choose("layout", mixed=shade, digital=shade)}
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
