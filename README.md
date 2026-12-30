# Luce - Watchface for Pixel Watch 5

![Tre orologi in 3D con la watchface Luce](docs/hero.jpg)

Una watchface luminosa ed essenziale per Pixel Watch 5: la luce scorre dietro l'ora e accende i fili di seta che incontra. È ispirata a *Trama* (*Weave*) di Google e scritta in Watch Face Format, quindi senza codice in esecuzione.

| Cosa scegli | Opzioni |
|---|---|
| **Effetto** | Luce, Trama |
| **Seta** | Attiva, Disattivata (solo con l'effetto Luce) |
| **Layout** | Misto, Analogico, Digitale |
| **Font delle cifre** | Rubik, Nunito, Nunito pieno, Tilt Neon, Unbounded |
| **Colore** | Cañón, Azzurro, Lime, Viola, Rosa, Salvia, Crema |
| **Movimento** | Eco, Fluido |
| **Complicazioni** | Sinistra, destra e in basso, tutte sostituibili |

Effetto, seta, layout e font danno **33 stili diversi**, ognuno disponibile in 7 colori.

## Effetti

![Confronto tra l'effetto Luce e l'effetto Trama](docs/effetti.jpg)

- **Luce**: riflessi colorati che passano sotto i fili di seta.
- **Trama**: segmenti che si accendono del colore che scorre sotto di loro.

L'effetto cambia anche gli archi: continui e sfumati in Luce, a trattini in Trama.

## Seta

![La stessa schermata con la Seta attiva e disattivata](docs/seta.jpg)

Al buio i fili sono bianchi e quasi trasparenti. Dove passa la luce si accendono, ciascuno con un piccolo alone del suo colore, e dove si incrociano diventano più vivi.

## Layout

![I layout Misto, Analogico e Digitale](docs/layout.jpg)

## Font

![Le cifre in Rubik, Nunito, Nunito pieno, Tilt Neon e Unbounded](docs/font.jpg)

Il font riguarda solo l'ora, quindi non ha effetto nel layout Analogico.

## Colori

![Un orologio e le sette palette come cerchi di colore](docs/palette.jpg)

## Tutte le combinazioni

![Gli undici stili con effetto Luce e Seta attiva](docs/combinazioni_luce.jpg)

![Gli undici stili con effetto Trama](docs/combinazioni_trama.jpg)

## Movimento e always-on

![Eco, Fluido e always-on a confronto](docs/movimento.jpg)

- **Eco** (predefinito): a riposo l'immagine resta ferma.
- **Fluido**: i colori scorrono verso il lato più basso del polso, come un liquido, mentre seta e segmenti restano fermi. Nei layout Misto e Analogico compare anche la lancetta dei secondi.
- **Always-on**: solo contorni sottili, che si spostano di qualche pixel per proteggere lo schermo OLED.
- **Risveglio**: la luce ruota in posizione in circa mezzo secondo.

Eco è la scelta per far durare la batteria. Nella versione 0.1, con l'effetto Luce, in 4 secondi a schermo acceso ha disegnato 0 fotogrammi, contro i 61 di Fluido, che usava circa un terzo di un core del processore. Con la seta e le nuove luci Fluido consuma probabilmente di più: la versione attuale non è ancora stata misurata, e nemmeno la durata della batteria.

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
| `tools/make_assets.py` | Genera cifre, lancette, luce, trama e seta |
| `tools/make_xml.py` | Scrive la watchface |
| `tools/make_preview.py` | Disegna l'anteprima e le icone delle opzioni a partire dalla watchface |
| `bundle.sh` | Crea il pacchetto per il Play Store (serve una propria chiave di firma) |
| `tools/play_store.py` | Crea icona e schermate per il Play Store |
| `tools/infographics/faces.py` | Prepara le schermate per le infografiche |
| `tools/infographics/render.py` | Crea le infografiche 3D con Blender |

Gli script Python richiedono `numpy`, `scipy`, `pillow` e `fonttools`.

## Note

- Luce non raccoglie dati: vedi l'[informativa sulla privacy](PRIVACY.md).
- Le schermate nelle immagini sono disegnate dal file della watchface con dati di esempio. L'orologio in 3D è un modello indicativo.
- I font Rubik, Nunito, Tilt Neon e Unbounded sono distribuiti con licenza SIL Open Font License, inclusa in [`fonts`](fonts).
- Progetto indipendente, non affiliato a Google. Pixel Watch e Wear OS sono marchi di Google LLC.
