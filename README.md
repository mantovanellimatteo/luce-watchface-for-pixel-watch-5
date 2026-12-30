# Luce - Watchface for Pixel Watch 5

![Tre orologi in 3D con la watchface Luce](docs/hero.jpg)

Una watchface luminosa ed essenziale per Pixel Watch 5: la luce scorre dietro l'ora e accende i fili di seta che incontra. È ispirata a *Trama* (*Weave*) di Google e scritta in Watch Face Format, quindi senza codice in esecuzione.

| Cosa scegli | Opzioni |
|---|---|
| **Effetto** | Niente, Rugiada, Seta |
| **Layout** | Misto, Analogico, Digitale |
| **Font delle cifre** | Rubik, Nunito, Nunito pieno, Tilt Neon, Unbounded |
| **Colore** | Cañón, Azzurro, Lime, Viola, Rosa, Salvia, Crema |
| **Movimento** | Eco, Fluido |
| **Complicazioni** | Sinistra, destra e in basso, tutte sostituibili |

Effetto, layout e font danno **33 stili diversi**, ognuno disponibile in 7 colori.

## Effetti

![Gli effetti Niente, Rugiada e Seta a confronto](docs/effetti.jpg)

La luce c'è sempre: l'effetto decide che cosa incontra.

- **Niente**: solo il bagliore colorato.
- **Rugiada**: gocce disposte a spirale, come i semi di un girasole. Anche gli archi sono fatti di gocce.
- **Seta**: fili sottili, che diventano più vivi dove si incrociano.

Al buio gocce e fili sono bianchi e quasi trasparenti; dove passa la luce prendono il suo colore.

## Layout

![I layout Misto, Analogico e Digitale](docs/layout.jpg)

## Font

![Le cifre in Rubik, Nunito, Nunito pieno, Tilt Neon e Unbounded](docs/font.jpg)

Il font riguarda solo l'ora, quindi non ha effetto nel layout Analogico.

## Colori

![Un orologio e le sette palette come cerchi di colore](docs/palette.jpg)

## Tutte le combinazioni

![Gli undici stili senza effetto](docs/combinazioni_niente.jpg)

![Gli undici stili con effetto Rugiada](docs/combinazioni_rugiada.jpg)

![Gli undici stili con effetto Seta](docs/combinazioni_seta.jpg)

## Movimento e always-on

![Eco, Fluido e always-on a confronto](docs/movimento.jpg)

- **Eco** (predefinito): a riposo l'immagine resta ferma.
- **Fluido**: i colori scorrono verso il lato più basso del polso, come un liquido, mentre seta e gocce restano ferme. Nei layout Misto e Analogico compare anche la lancetta dei secondi.
- **Always-on**: solo contorni sottili, che si spostano di qualche pixel per proteggere lo schermo OLED.
- **Risveglio**: la luce ruota in posizione in circa mezzo secondo.

Eco è la scelta per far durare la batteria. Nella versione 0.1 in 4 secondi a schermo acceso ha disegnato 0 fotogrammi, contro i 61 di Fluido, che usava circa un terzo di un core del processore. Con la seta e le nuove luci Fluido consuma probabilmente di più: la versione attuale non è ancora stata misurata, e nemmeno la durata della batteria.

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

   Dalla versione 0.5 il nome interno è cambiato: l'orologio la vede come un'app nuova. Se avevi una versione precedente, togli la vecchia con `adb uninstall dev.trama.luce`; le tue scelte di stile andranno rifatte.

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
| `tools/make_assets.py` | Genera cifre, lancette, luce, seta e gocce |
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
