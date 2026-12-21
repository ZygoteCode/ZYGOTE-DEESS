# 0008 — Tre correzioni nate dalle voci reali: energia delle regioni, conferma in 15 ms, armoniche solo nella voce sonora

Data: 2026-12-21.

**Contesto.** Ritarando i preset sulle voci reali della [0007](0007-real-speech-training.md), alcuni
preset "Firm" mostravano 8–12 dB sul misuratore di riduzione ma toglievano molta meno energia dalle
sibilanti, e i modi High Quality e Ultra riducevano meno di Balanced. Tre cause, nascoste dal corpus
sintetico:

1. **Le /s/ reali sono larghe.** Nelle voci maschili misurate il 28 % dell'energia sta attorno a 4 kHz,
   il 19 % a 5, il 24 % tra 6 e 8. Lo split tra le regioni /sh/ e /s/ cade proprio lì in mezzo. La
   riduzione veniva ripartita in base alla posizione del picco: il picco salta da una parte all'altra
   da un istante al successivo e nessuna delle due regioni riceveva la richiesta piena. Le /s/
   sintetiche hanno un solo picco stretto, quindi il difetto non si vedeva.
2. **Le sibilanti reali sono brevi.** Mediana circa 90 ms le sorde e 70 le sonore, contro 164 ms nel sintetico. La
   conferma dell'evento durava 25 ms, scelti sulla durata di 150 ms della letteratura: un terzo della
   sibilante riceveva una riduzione parziale.
3. **Le /s/ reali fischiano.** Molte hanno risonanze strette e stabili. La STFT le scambiava per
   armoniche della voce e le proteggeva: era risparmiata proprio la parte più fastidiosa.

**Decisione.**
- Ogni regione pesa per la sua energia: richiesta piena finché è al massimo 3 dB più debole
  dell'altra, un quarto da 12 dB in giù.
- I tagli larghi si centrano sul baricentro d'energia della loro regione; quelli stretti (Q alto, modo
  Precision) continuano a seguire il picco.
- *Event Duration* predefinita da 25 a 15 ms. Resta un controllo dell'utente.
- La protezione armonica della STFT agisce solo mentre la voce è sonora (periodicità da 0,6 a 0,85).

**Misure** (8 voci di addestramento, soglia −16 dB, variazione sopra 2 kHz in dB):

| | /s z/ | /sh zh/ | /ch jh/ | /t/ | /f th/ | vocali |
|---|---|---|---|---|---|---|
| prima | −3,43 | −3,72 | −1,71 | −0,34 | −0,08 | −0,19 |
| ripartizione per energia | −3,80 | −4,30 | −2,07 | −0,41 | −0,09 | −0,22 |
| più conferma in 15 ms | −3,98 | −4,46 | −2,27 | −0,43 | −0,09 | −0,22 |

Nei modi STFT (High Quality, soglia −14 dB) la protezione legata alla sonorità porta /s z/ da −3,57 a
−3,94 dB e /sh zh/ da −3,43 a −3,98, con le vocali a −0,18 dB (erano a −0,16).

Nei modi IIR la riduzione cresce del 16–33 % e il costo sulle altre consonanti resta sotto 0,1 dB. A parità di
lavoro, su 6 voci mai viste, le /t/ perdono 0,27 dB contro gli 0,48 di v0.1.0
([report](../../Research/Reports/real_speech_ptdb.md)).

**Conseguenze.**
- Con le impostazioni predefinite la riduzione media sulle sibilanti di voci reali è ora circa 3 dB,
  il valore di progetto (in v0.1.0 era circa 1,6).
- Le sessioni salvate con v0.1.0 suonano diverse: il de-esser lavora di più. Va scritto nelle note di
  rilascio.
- I preset vanno tarati su voci reali: è quello che fa ora `factory_presets.py`.

**Alternative scartate.**
- *Alzare la riduzione massima:* avrebbe compensato la media, lasciando intatta l'oscillazione tra le
  regioni.
- *Un unico taglio largo:* sulle /sh/ e sulle /s/ strette toglierebbe anche dove non serve.
- *Più lookahead predefinito:* 10 ms danno un vantaggio simile alla conferma più rapida
  (−3,98 dB su /s z/), ma raddoppiano la latenza. Resta una scelta dell'utente, e si somma.
