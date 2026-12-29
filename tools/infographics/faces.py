"""Disegna da watchface.xml le schermate usate nelle infografiche. Uso: python faces.py CARTELLA"""
import sys
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from make_preview import Face, FULL_SCENE, ROOT, pic
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FONTS = ["rubik", "nunito", "tilt", "unbounded"]
STYLES = [(e, l, f) for e in ("luce", "trama") for l, f in [("mixed", f) for f in FONTS] + [("digital", f) for f in FONTS] + [("analog", "rubik")]]
JOBS = [(f"{e}_{l}_{f}_{p}", dict(effect=e, layout=l, font=f, palette=p)) for e, l, f in STYLES for p in ["canyon"]]
JOBS += [(f"fluid_{l}", dict(effect="trama", layout=l, motion="fluid", palette="canyon")) for l in ("mixed", "analog")]
JOBS += [(f"aod_{l}", dict(layout=l, ambient=True, palette="canyon")) for l in ("mixed", "analog")]

def job(j):
    pic(Face(**j[1]).render()).resize((900, 900), Image.LANCZOS).save(OUT / f"{j[0]}.png")

def layers():
    """I livelli separati, su fondo trasparente, per la vista esplosa."""
    f = Face(palette="canyon"); z = lambda: np.zeros((450, 450, 4))
    inter = {g.get("name"): g for g in FULL_SCENE.iter("Group")}
    parts = {"light": [inter["light"]], "hands": [inter["hands"]], "digits": [inter["digits"]], "arcs": [inter["edge_luce"]], "data": FULL_SCENE.findall("ComplicationSlot") + inter["interactive"].findall("PartText")}
    for n, es in parts.items():
        b = z()
        for e in es: b = f.node(e, b)
        Image.fromarray((b.clip(0, 1) * 255).round().astype(np.uint8)).resize((900, 900), Image.LANCZOS).save(OUT / f"layer_{n}.png")

if __name__ == "__main__":
    for name, src, w in (("title", "Unbounded", 400), ("label", "Rubik", 500), ("text", "Rubik", 400)):
        t = TTFont(ROOT / f"fonts/{src}.ttf"); instantiateVariableFont(t, {"wght": w}).save(OUT / f"{name}.ttf")
    layers()
    with Pool(8) as p: p.map(job, JOBS, chunksize=4)
    print(len(JOBS), "schermate")
