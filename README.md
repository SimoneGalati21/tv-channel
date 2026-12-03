# TV Libera

App web per vedere i canali italiani in chiaro sulle TV Hisense VIDAA (e su qualsiasi browser).

- **Indirizzo:** https://simonegalati21.github.io/tv-channel/
- Fork di [mirkomario/tv-channel](https://github.com/mirkomario/tv-channel). Il repo originale non ha una licenza: questo fork resta su GitHub e non va ripubblicato altrove senza chiedere all'autore.

Solo flussi gratuiti e pubblici delle emittenti; alcuni funzionano solo da connessioni italiane.

## Cosa fa

**Lista canali**
- 45 canali principali con logo, numero, programma in onda e barra di avanzamento (guida TV in `epg.json`).
- Altri 18 nazionali in chiaro (Cielo, Sky TG24, Motor Trend, 7 Gold, Camera, Senato, Telepace, radio con video…) e circa 125 canali locali e tematici gratuiti, da `extra.json` (vedi sotto). La guida TV c'è per i 45 principali e per 8 dei nuovi (Cielo, Sky TG24, Motor Trend, Radiofreccia, Radio Norba TV, ACI Sport TV, Class CNBC, Horse TV), da `epg-extra.json`: per gli altri non esiste una guida pubblica.
- In alto, il riquadro del canale selezionato: programma in onda, orari, programma successivo.
- Filtri: Tutti, Preferiti, Rai, Mediaset, Discovery, Altri, Locali. "Tutti" non include i Locali, che sono oltre cento. Il filtro scelto resta salvato.
- **Riprendi**: riapre l'ultimo canale visto, anche dopo aver chiuso l'app.
- Preferiti in testa alla lista.
- **Stasera in TV**: la prima serata di tutti i canali; OK o clic su una riga apre il canale.
- **Canali non raggiungibili**: all'avvio e ogni 30 minuti l'app controlla i flussi e segna "Non raggiungibile" quelli che rispondono con un errore. I canali che il browser non può controllare (per esempio Rai, che blocca le richieste da altri siti ma parte col lettore della TV) non vengono segnati.

**Durante la visione**
- Barra in basso con logo, titolo, avanzamento, programma successivo, ora e risoluzione.
- Pulsanti: Canali, Precedente, Successivo, Ultimo canale, Preferito, Audio (lingua, se il canale ha più tracce), Formato (Adatta / Riempi / Estendi), Timer (ferma la riproduzione dopo 30–120 minuti), Schermo intero (PC e smartphone; anche doppio clic sul video), Finestra (picture-in-picture, PC e smartphone), **Guida** (programmazione di oggi e domani del canale in onda).
- **Riconnessione automatica**: se la rete cade mentre un canale va, l'app riprova da sola 8 volte (5, 10, 20, 30, 30, 30, 60, 60 secondi) e riparte subito se il browser segnala il ritorno della rete.
- Se il video si congela per ~12 secondi, la diretta riparte da sola.

## Telecomando

| Tasto | Nella lista | Durante la visione |
|---|---|---|
| Frecce | Spostano la selezione (su dalla prima riga: filtri) | Sinistra/destra/OK: aprono i pulsanti |
| OK | Guarda il canale (tenuto premuto: preferito) | Apre / attiva i pulsanti |
| Su/giù, CH+/CH− | — | Canale precedente / successivo |
| Numeri | Vanno al canale | Cambiano canale |
| Rosso | — | Formato immagine |
| Verde | — | Lingua audio |
| Giallo | Preferito | Preferito |
| Blu | Riprendi l'ultimo canale | Torna al canale precedente |
| Info | Stasera in TV | Guida del canale |
| Indietro | — | Chiude i pulsanti, poi torna alla lista |

Nella Guida e in Stasera in TV: su/giù per scorrere, OK per aprire il canale, Indietro per chiudere.

**Nel TV Browser i tasti potrebbero non arrivare alla pagina**: le frecce muovono il puntatore. Tutto funziona anche col puntatore (clic su canali, stelle, filtri e pulsanti). Per usare il telecomando installa l'app come icona (sotto). Per vedere quali tasti arrivano davvero apri l'indirizzo con `?keys`: compare un riquadro con i codici dei tasti premuti.

## Installazione sul TV

### Sullo smartphone
Apri l'indirizzo e scegli "Aggiungi a schermata Home" (Android: menu di Chrome; iPhone: Condividi in Safari). L'app si apre a pieno schermo con la sua icona.

### Dal TV Browser (sempre funzionante)
Apri l'indirizzo nel TV Browser e salvalo nei preferiti. Si naviga col puntatore.

### Come app nell'elenco del TV (consigliato)
Nell'elenco app tutti i tasti del telecomando arrivano alla pagina.

- **`hisense://debug`**: nel TV Browser scrivi `hisense://debug`, inserisci nome e indirizzo, premi Install. Non è una funzione ufficiale e su alcuni firmware recenti non esiste più.
- **Con Sidee dal PC** (PC e TV sulla stessa rete). [Sidee](https://github.com/Empi9245/Sidee) (MIT) abbina il PC al TV col PIN; lo script `tools/tile.py` di [cleanyourtv-vidaa](https://github.com/mrsultan26/cleanyourtv-vidaa) aggiunge l'icona con un indirizzo a scelta. Su Linux, da un terminale:

  ```bash
  mkdir -p ~/vidaa-tools && cd ~/vidaa-tools
  git clone https://github.com/Empi9245/Sidee.git sidee
  git clone https://github.com/mrsultan26/cleanyourtv-vidaa.git
  python3 -m venv venv && ./venv/bin/pip install -r sidee/requirements.txt

  cd sidee
  ../venv/bin/python sidee.py discover          # stampa l'IP del TV
  ../venv/bin/python sidee.py pair IP_DEL_TV    # inserisci il PIN mostrato dal TV

  cd ../cleanyourtv-vidaa
  ../venv/bin/python tools/tile.py add tvlibera "TV Libera" https://simonegalati21.github.io/tv-channel/
  ```

  `REGISTERED` = installata; l'icona è in fondo all'elenco app. Un'icona non si può modificare: per cambiarla cancellala dal TV o usa un id nuovo. Sidee è testato soprattutto sul firmware U09.60 e su Linux non è supportato ufficialmente. Il file di abbinamento (`session.json`) permette di controllare il TV: tienilo privato.

Gli aggiornamenti dell'app arrivano da soli: l'indirizzo non cambia.

## Note tecniche

- **Player**: i flussi HLS partono con hls.js e, se fallisce, col lettore della TV; i DASH (Mediaset) con dash.js. Su VIDAA hls.js parte molto prima del lettore della TV. Entrambi partono stimando 5 Mbit/s, quindi in alta qualità.
- **Rai**: il relinker Rai concede il CORS solo a `www.raiplay.it`, quindi hls.js fallisce e il canale parte col lettore della TV. Sul TV funziona; nel browser del PC no. Per il PC c'è un Cloudflare Worker in `proxy/` (non pubblicato): `cd proxy && npx wrangler deploy`, poi l'URL va in `RAI_PROXY` in `index.html`. Rai blocca le connessioni dall'estero: se il Worker risponde 403 il nodo Cloudflare non è in Italia. Test: `node proxy/worker.test.mjs` (serve un IP italiano).
- **TV8, La7, La7 Cinema**: i loro indirizzi cambiano (TV8 ha un token Sky che scade, La7 ha cambiato dominio a dicembre 2026), quindi all'avvio vengono letti da [tvita.m3u](https://maginetweb-arch.github.io/tileoplayer/tvita.m3u) e provati per primi; gli indirizzi scritti nel codice restano di riserva. TV8 È in 854×480: è il massimo di quel flusso. Se la lista non è raggiungibile, TV8 rimanda al sito ufficiale.
- **Loghi**: dal repo [maginetweb-arch/TVITALIA](https://github.com/maginetweb-arch/TVITALIA); se un logo manca si vede il nome.
- **Guida TV**: `epg.json` è generato da `epg/build.mjs` con una GitHub Action (i siti delle emittenti non si possono leggere dal browser per il CORS). Nei fork le Action programmate sono disattivate, quindi l'app legge anche l'`epg.json` dell'originale (`mirkomario.github.io`) e usa il più recente dei due: la guida resta aggiornata senza fare nulla. Se l'originale sparisse, si attiva l'Action nella scheda Actions del repo.
- **Grafica**: palette "Video Streaming/OTT" della skill [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), font Inter, icone SVG.
- **Smartphone e tablet**: sotto i 900 px di larghezza la griglia passa a 2 colonne (3 sui tablet), testi e pulsanti hanno misure fisse da toccare, filtri e pulsanti del player scorrono in orizzontale e il riquadro "in onda" è nascosto. Il tasto Indietro del telefono torna alla lista. Il TV (1920 px) non è toccato da queste regole.
- **Compatibilità**: VIDAA U9 usa Chrome 111, i modelli più vecchi Chrome 77; il codice è ES5 (`var`, niente `?.`).
- **Test dei canali**: apri l'indirizzo con `?test` per controllare quali flussi rispondono (solo i 45 principali).
- **Mediaset su iPhone**: ogni canale Mediaset ha due fonti, il DASH (come sul TV) e poi l'HLS ufficiale di `live02-seg.msf.cdn.mediaset.net`, che Safari riproduce da solo. L'HLS di `live03-col` invece risponde 451.

## Canali aggiuntivi (`extra.json`)

`tools/extra.py` legge [tvita.m3u](https://maginetweb-arch.github.io/tileoplayer/tvita.m3u) e la [lista Italia di iptv-org](https://github.com/iptv-org/iptv) e tiene solo i flussi che una pagina web può riprodurre: risposta 200, playlist valida, CORS aperto anche su un segmento video, `https`, nessun DRM. Va rilanciato ogni tanto, da un IP italiano:

    python3 tools/extra.py

I numeri già assegnati restano uguali (i preferiti sono salvati per numero). Lo script esclude:
- i canali a pagamento in Italia (Eurosport, Sky Cinema, Comedy Central, Nickelodeon…), anche se una lista pubblica ne ha l'indirizzo;
- le ritrasmissioni di terzi dei canali principali (CDN `cdn-redge.media` e simili);
- **Pluto TV**: concede il CORS solo al proprio sito e le liste lo raggiungono tramite un redirect di terzi (`jmp2.uk`). Per Pluto si usa la sua app ufficiale.

La guida dei canali aggiuntivi è in `epg-extra.json`, generato da `tools/epg_extra.py` partendo dalla guida XMLTV pubblica di [epgshare01](https://epgshare01.online) (canali abbinati per nome); l'app unisce `epg.json` ed `epg-extra.json` canale per canale. Copre circa due giorni: va rigenerato con `python3 tools/epg_extra.py` e pubblicato, oppure aggiornato da una GitHub Action.

Numerazione: i nazionali con numero del digitale terrestre noto lo mantengono (Cielo 26, Sky TG24 50, Motor Trend 59), gli altri nazionali partono da 101, i locali da 500. Non c'è un filtro per regione: iptv-org non indica la regione per quasi nessun canale.
