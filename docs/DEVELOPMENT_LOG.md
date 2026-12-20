# Diario di sviluppo

## 2026-12-20 · M0–M3 · Ambiente, ricerca

**Richiesta del proprietario:** progetto separato da ZYGOTE COMP, con queste regole:
- stile grafico uguale a ZYGOTE COMP;
- ricerca con agenti in parallelo;
- README in inglese;
- commit e push di ogni blocco;
- a ogni aggiornamento importante una release completa (non pre-release) con changelog in inglese
  e VST3.

**Ambiente:**
- Toolchain: MSVC di VS 2026, CMake e Ninja di VS, JUCE 9.0.7, Catch2 3.16.1, tutti copiati da
  ZYGOTE COMP in `External/`.
- Python 3.11 con NumPy 2.4.6, SciPy 1.17.1, Matplotlib 3.11.2, in un `.venv` creato con uv.
- Codici del plugin Zygt/ZgDe: ZgDs era già usato da ZYGOTE DISTORT.

**Ricerca:**
- **Agenti:** 5 in parallelo, su concorrenti principali, concorrenti secondari e catene modulari,
  fonetica, metodi DSP, lamentele dei fonici.
- **Sintesi:** un report di circa 15.000 parole con 215 fonti.
- **Documenti richiesti dalla specifica:** competitive analysis, letteratura, lamentele, analisi
  fonetica.

**Esiti che hanno guidato il progetto:**
- **Soglia:** relativa o adattiva, è la norma tra i concorrenti.
- **Lamentele principali:** lisca, dilemma della soglia, voce spenta.
- **Intensità contro picco:** le sibilanti si distinguono dalle fricative non sibilanti per
  intensità (circa −10 contro −17/−18 dB rispetto alla vocale) e per un picco definito, non per la
  posizione del picco.
- **Indice di sibilanza** (Koenig et al. 2013).
- **Metriche:** STOI ed ESTOI sono ciechi sopra 4,5 kHz; PESQ è stato ritirato.
- **Latenza:** HPSS non è causale, quindi la latenza zero richiede un percorso IIR.

## 2026-12-20 · M4–M14 · Motore ZYDA e plugin

**Implementazione** (dettagli in `docs/architecture/*`, `docs/mathematics/dsp_formulation.md`):
- banco di filtri e descrittori;
- ZSCE: regole più modello logistico;
- ZTPE, ZCFM, ZIG (in forma chiusa), ZDCE (regioni /s/ e /sh/, soglia relativa, stage 2);
- ZLPE (rampa più ritardo, Auto);
- ZSSE/ZRPE: tagli dinamici IIR e motore STFT con mappa armonica;
- ZSCI: stereo, side-chain, ascolti, profilo, telemetria;
- un solo registro dei parametri (52 più bypass);
- plugin JUCE con l'interfaccia di COMP: timeline, frequenza, analisi, 6 pagine;
- strumenti offline: render, perf, snapshot dell'interfaccia.

**Errori trovati e corretti** (in ordine, ognuno misurato):
1. **Banco di filtri del 2° ordine:** un seno puro a 6,3 kHz dava flatness 0,26 e indice di
   sibilanza 22 dB; i fianchi a 6 dB/ott spalmavano l'energia. Passato al 4° ordine (due SVF in
   cascata, −3 dB ai bordi di terzo d'ottava).
2. **Zero-crossing rate:** con la media esponenziale degli attraversamenti oscillava del ±12 % su un
   seno a 1 kHz. Ora si contano gli attraversamenti per intervallo di controllo, mediati su 4 ms.
3. **Soglie delle regole dalla letteratura:** non si trasferiscono alla misura a terzi d'ottava. Le
   sibilanti sintetiche avevano indice ~16 dB contro i 20–45 dB di Koenig, misurati su FFT, e le
   regole le chiamavano non sibilanti. Le due soglie sono ora calibrate sui dati.
4. **Test di comportamento:** usava una /s/ a risonanza larga (2° ordine, troppa energia sotto
   3 kHz) che il classificatore chiama giustamente "piatta". Sostituita con una /s/ compatta.
5. **Etichettatore semi-automatico PTDB-TUG:**
   - il laringografo ha solo ~10 dB tra rumore e sonorità, quindi "massimo − 30 dB" marcava tutto
     come sonoro;
   - sfarfalla dentro le fricative, spezzando le sibilanti in frammenti.

   Ora la soglia è relativa al pavimento del laringografo, la sonorità passa per un filtro mediano
   e i frammenti si uniscono.
6. **Test di latenza dell'host:** `runDispatchLoopUntil` non esiste senza modal loops; la
   sincronizzazione della latenza è ora un metodo pubblico chiamato dal timer.

**Risultati:** sono nei report di `Research/Reports/` (classificatore, parlato reale, elaborazione,
preset, CPU) e in `README.md`.
