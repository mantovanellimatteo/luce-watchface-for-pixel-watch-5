"""Icona e schermate per il Play Store, dalla watchface. Uso: python play_store.py CARTELLA"""
import sys
from multiprocessing import Pool
from pathlib import Path
from PIL import Image
import make_preview as mp
OUT = Path(sys.argv[1])
LANG = {"it-IT": ("mar", "Riunione"), "en-US": ("Tue", "Meeting")}
SHOTS = [dict(), dict(layout="digital", palette="cyan"), dict(effect="rugiada", layout="digital", font="nunito_solid"), dict(layout="analog", palette="lime"),
         dict(layout="digital", font="nunito_solid", palette="violet"), dict(palette="sage", font="nunito_solid"), dict(effect="none", layout="digital", font="tilt", palette="rose"), dict(layout="digital", ambient=True)]
def shot(j):
    lang, i, cfg = j; mp.SAMPLE.update(zip(("day", "event"), LANG[lang]))
    return lang, i, mp.pic(mp.Face(**cfg).render()).convert("RGB")
if __name__ == "__main__":
    with Pool(8) as p: res = p.map(shot, [(l, i, c) for l in LANG for i, c in enumerate(SHOTS, 1)])
    for l, i, im in res:
        d = OUT / l / "schermate"; d.mkdir(parents=True, exist_ok=True); im.resize((900, 900), Image.LANCZOS).save(d / f"{i}.png", optimize=True)
    # icona: quadrante tondo che tocca i bordi, fondo pieno; Google arrotonda da se' gli angoli
    mp.pic(mp.Face(font="nunito_solid").render()).convert("RGB").crop((8, 8, 442, 442)).resize((512, 512), Image.LANCZOS).convert("RGBA").save(OUT / "icona-512.png", optimize=True)
