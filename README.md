# Luce - Watchface for Pixel Watch 5

![Tre orologi in 3D con la watchface Luce](docs/hero.jpg)

Una watchface luminosa ed essenziale per Pixel Watch 5: la luce scorre dietro l'ora e accende i fili di seta che incontra. È ispirata a *Trama* (*Weave*) di Google e scritta in Watch Face Format, quindi senza codice in esecuzione.

| Cosa scegli | Opzioni |
|---|---|
| **Effetto** | Niente, Rugiada, Seta |
| **Layout** | Misto, Analogico, Digitale |
| **Font delle cifre** | Rubik, Nunito, Nunito pieno, Tilt Neon, Unbounded |
| **Colore** | Cañón, Azzurro, Lime, Viola, Rosa, Salvia, Crema |
| **Luce del giorno** | Attiva, spenta |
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

## Luce del giorno

![La stessa watchface all'alba, a mezzogiorno, al tramonto e di notte](docs/luce_del_giorno.jpg)

Con **Luce del giorno**, attiva all'inizio, la luce cambia posizione e colore con le ore: ambra all'alba, chiara a mezzogiorno, arancio al tramonto e blu di notte, sempre insieme al colore che hai scelto. Gli orari sono fissi e non seguono alba e tramonto del luogo in cui ti trovi. Se la spegni, restano solo i colori della palette.

## Tutte le combinazioni

![Gli undici stili senza effetto](docs/combinazioni_niente.jpg)

![Gli undici stili con effetto Rugiada](docs/combinazioni_rugiada.jpg)

![Gli undici stili con effetto Seta](docs/combinazioni_seta.jpg)

## Movimento e always-on

![Eco, Fluido e always-on a confronto](docs/movimento.jpg)

- **Eco** (predefinito): a riposo l'immagine resta ferma.
- **Fluido**: i colori scorrono verso il lato più basso del polso, come un liquido, mentre seta e gocce restano ferme. Nei layout Misto e Analogico compare anche la lancetta dei secondi.
- **Always-on**: solo contorni sottili, che si spostano di qualche pixel per proteggere lo schermo OLED.
- **Risveglio**: il quadrante si accende a strati. Prima l'ora, poi lancette, archi e complicazioni, infine la luce, in poco più di due secondi.
- **Riposo**: la luce si spegne per prima e l'ora per ultima, in circa mezzo secondo.

Eco è la scelta per far durare la batteria: finita l'accensione, nella versione 0.6 non ha disegnato alcun fotogramma nei 3-4 secondi misurati, in Analogico e Digitale. Fluido invece ridisegna di continuo e consuma di più. Il consumo di questa versione e la durata della batteria non sono ancora stati misurati.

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
| `tools/make_assets.py` | Genera cifre, lancette, luce, sole, seta e gocce |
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
