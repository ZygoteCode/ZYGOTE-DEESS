# 0010 — De-Whistle: tagli stretti che seguono il fischio dentro la S, spento di fabbrica

Data: 2026-12-21.

**Contesto.** Sulle voci reali quasi metà delle sibilanti lunghe ha una risonanza stretta che sporge di
circa 11 dB, in tutte le 14 voci misurate. Il de-esser abbassa la banda intera e il fischio resta com'era:
10,7 dB di sporgenza prima, 10,3 dopo.

**Decisione.** Uno stadio nuovo, [ZWSE](../architecture/whistle_suppressor.md): trova fino a due picchi stretti
dentro una sibilante, li segue mentre si spostano e mette su ognuno un taglio stretto, solo finché dura la
S. Indipendente dal livellatore, spento di fabbrica, identico a v0.2.0 da spento.

- Il criterio è la **sporgenza** sopra lo spettro vicino, non il livello: non serve una soglia e non
  dipende da quanto è forte la voce.
- La soglia di sporgenza scende con l'età della S (una media breve sporge anche per caso) e ha isteresi.
- **Una S che fischia forte sembra sonora** al rilevatore di periodicità. Per non scambiarla per voce si
  guarda anche la banda bassa: una voce ha un corpo, un fischio no. Trovato da un test con un fischio che
  scivola di 700 Hz: il taglio si apriva e si richiudeva.
- Nella STFT i tagli si applicano **dopo** la protezione armonica, che altrimenti salva proprio i picchi
  stretti e stabili.

**Misure.** Sulle voci di progetto: S che fischiano dal 43 al 17 % con lookahead 5 ms, al 12 % con 10 ms, al
24–26 % senza lookahead. Sulle voci di prova: [`leveler_whistle.md`](../../Research/Reports/leveler_whistle.md).

**Alternative scartate.**
- *Notch fisso:* il fischio cambia frequenza tra una S e l'altra e dentro la stessa S.
- *Soppressore di risonanze sempre attivo:* toccherebbe vocali e altre consonanti.
- *Taglio più largo:* toglierebbe anche la S attorno al fischio.
- *Più di due tagli:* più difficili da seguire senza salti; non misurato.
