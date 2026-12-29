# Luce - Watchface for Pixel Watch 5

![Tre orologi in 3D con la watchface Luce](docs/hero.jpg)

Una watchface luminosa ed essenziale per Pixel Watch 5: la luce nasce dalle lancette e attraversa le cifre. È ispirata a *Trama* (*Weave*) di Google e scritta in Watch Face Format, quindi senza codice in esecuzione.

| Cosa scegli | Opzioni |
|---|---|
| **Effetto** | Luce, Trama |
| **Layout** | Misto, Analogico, Digitale |
| **Font delle cifre** | Rubik, Nunito, Tilt Neon, Unbounded |
| **Colore** | Cañón, Azzurro, Lime, Viola, Rosa, Salvia, Crema |
| **Movimento** | Eco, Fluido |
| **Complicazioni** | Sinistra, destra e in basso, tutte sostituibili |

Effetto, layout e font danno **18 stili diversi**, ognuno disponibile in 7 colori.

## Effetti

![Confronto tra l'effetto Luce e l'effetto Trama](docs/effetti.jpg)

L'effetto cambia anche gli archi: continui e sfumati in Luce, a trattini in Trama.

## Layout

![I layout Misto, Analogico e Digitale](docs/layout.jpg)

## Font

![Le cifre in Rubik, Nunito, Tilt Neon e Unbounded](docs/font.jpg)

Il font riguarda solo l'ora, quindi non ha effetto nel layout Analogico.

## Colori

![Un orologio e le sette palette come cerchi di colore](docs/palette.jpg)

## Tutte le combinazioni

![I nove stili con effetto Luce](docs/combinazioni_luce.jpg)

![I nove stili con effetto Trama](docs/combinazioni_trama.jpg)

## Movimento e always-on

![Eco, Fluido e always-on a confronto](docs/movimento.jpg)

- **Eco** (predefinito): a riposo l'immagine resta ferma.
- **Fluido**: la trama segue il polso. Nei layout Misto e Analogico compare anche la lancetta dei secondi.
- **Always-on**: solo contorni sottili, che si spostano di qualche pixel per proteggere lo schermo OLED.
- **Risveglio**: la luce ruota in posizione in circa mezzo secondo.

Misure su Pixel Watch 5, effetto Luce, 4 secondi a schermo acceso:

| | Eco | Fluido |
|---|---|---|
| Fotogrammi disegnati | 0 | 61 |
| Uso di un core del processore | circa 1,5% | circa 33% |

È una prova breve e riguarda solo il processore, non la durata della batteria.

## Com'è fatta

![I cinque livelli della watchface separati](docs/livelli.jpg)

L'arco a sinistra è la batteria, quello a destra i passi. Le complicazioni iniziali sono battito, meteo e prossimo evento.

## Installazione

Serve un orologio con Wear OS 6 o successivo. La watchface è disegnata e provata su Pixel Watch 5.

1. Scarica `luce.apk` dall'[ultima release](https://github.com/mantovanellimatteo/luce-watchface-for-pixel-watch-5/releases/latest).
2. Attiva **Debug wireless** sull'orologio, collegalo al computer con `adb` e installa:

   ```bash
   adb install -r luce.apk
   ```

3. Tieni premuto sul quadrante, scegli **Luce** e apri la personalizzazione.

### Compilarla da sé

Servono Android SDK (build-tools 36.0.0 e platform android-36) e Java. Il pacchetto viene creato in `build/luce.apk`:

```bash
./build.sh
```

Un pacchetto compilato da te ha una firma diversa: per passare dall'uno all'altro va prima disinstallata la versione presente.

## Modificarla

`res/raw/watchface.xml` e le immagini sono generati: cambia gli script, non i file.

| Script | Cosa fa |
|---|---|
| `tools/make_assets.py` | Genera cifre, lancette, luce e trama |
| `tools/make_xml.py` | Scrive la watchface |
| `tools/make_preview.py` | Disegna l'anteprima a partire dalla watchface |
| `tools/infographics/faces.py` | Prepara le schermate per le infografiche |
| `tools/infographics/render.py` | Crea le infografiche 3D con Blender |

Gli script Python richiedono `numpy`, `scipy`, `pillow` e `fonttools`.

## Note

- Le schermate nelle immagini sono disegnate dal file della watchface con dati di esempio. L'orologio in 3D è un modello indicativo.
- I font Rubik, Nunito, Tilt Neon e Unbounded sono distribuiti con licenza SIL Open Font License, inclusa in [`fonts`](fonts).
- Progetto indipendente, non affiliato a Google. Pixel Watch e Wear OS sono marchi di Google LLC.
