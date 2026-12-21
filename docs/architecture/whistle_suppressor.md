# ZWSE: De-Whistle

`Source/Engine/ZWSE/WhistleSuppressor.h`, collegato in `ZydaProcessor.cpp` (`laneWhistleControl()`,
`whistleSample()`). Stadio **facoltativo, spento di fabbrica**, indipendente dallo S Leveler: a
interruttore spento non esegue codice e l'uscita è identica bit per bit a v0.2.0. Decisione:
[0010](../decisions/0010-de-whistle.md).

## 1. Il problema

Quasi metà delle sibilanti lunghe di voci reali ha una risonanza stretta che sporge di circa 11 dB dallo
spettro vicino: il fischio. Succede in tutte le 14 voci misurate. Un de-esser abbassa la banda intera,
fischio compreso, e la sporgenza resta quella di prima (10,7 dB prima, 10,3 dopo). Un notch fisso non basta: la
frequenza cambia da una S all'altra e scivola dentro la stessa S.

## 2. Trovarlo

Sul segnale in ingresso alla lane, solo mentre c'è una possibile sibilante ($\tilde P>0{,}25$):

1. finestra di Hann di $N=512$ campioni (10,7 ms; ×2 a 88,2/96 kHz, ×4 a 176,4/192), passo $N/4$;
2. potenza per bin mediata su circa 10 ms, ripartendo da zero a ogni sibilante;
3. **sporgenza** di un bin: il suo livello meno la media, in dB, dei bin entro un terzo d'ottava per lato,
   esclusi i ±160 Hz attorno a lui;
4. un massimo locale tra 2,5 e 12 kHz è un fischio se la sporgenza supera

$$
8{,}5+4\,e^{-t/20}\ \text{dB}\qquad(t=\text{età dell'evento in ms})
$$

oppure 2,5 dB in meno dove un taglio sta già lavorando (isteresi).

La soglia scende nel tempo perché una media breve sporge anche per caso: un singolo frame di rumore
arriva a 8 dB. La frequenza è affinata con una parabola sui tre bin attorno al massimo. I picchi seguiti
sono al massimo due, distanti almeno 0,15 ottave; ognuno resta assegnato al taglio che gli è già più
vicino, così i tagli non saltano.

## 3. Toglierlo

Due tagli dinamici stretti ($Q=12$). Profondità voluta:

$$
D=\operatorname{clamp}(\text{sporgenza}-1,\,0,\,15)\cdot A\cdot(1-v\,c)
$$

- $A$: *Whistle Amount*.
- $v$: quanto il suono è periodico; $c$: quanto è forte la sua banda bassa
  ($S(L_{LF}-V;\,-26;\,-16)$). In una /z/ i picchi stretti possono essere armoniche della voce e restano.
  Il prodotto serve perché **anche un fischio forte è periodico**: solo la periodicità lo avrebbe scambiato
  per voce. Una voce ha però anche un corpo: il 95 % dei frame di sibilante sonora misurati ha la banda
  bassa entro 21 dB dal livello della voce, una S che fischia no.

Profondità e frequenza sono lisciate su 3 ms per campione; un taglio chiuso si apre già sul fischio.

| Percorso | Dove |
|---|---|
| IIR | `DynamicBandCut` in serie, prima degli altri tagli |
| STFT | bande `Bell` nella maschera, applicate **dopo** la protezione armonica |

Il secondo punto conta: la STFT protegge i picchi stretti e stabili, cioè proprio un fischio. La stessa
correzione $c$ vale per la protezione armonica quando uno dei due stadi facoltativi è acceso.

## 4. Tempi

Per vedere un fischio servono circa 10 ms di S. Con lookahead $L$ i tagli sono ritardati di
$\max(0,\,L-10\ \text{ms})$: con 10 ms o più si aprono già all'inizio della S; con meno, o senza, la prima
parte passa. La latenza del plugin non cambia.

Consiglio pratico: Lookahead 10 ms. Da 5 a 10 ms le S che fischiano ancora scendono dal 17 al 12 %.

## 5. Costo

Un campione memorizzato per campione; una FFT da 512 punti ogni 2,7 ms, solo durante le sibilanti.
Nessuna allocazione dopo `prepare()`. Con i canali collegati entrambi usano i tagli del canale che fischia
di più.

## 6. Misure e limiti

Risultati su voci mai usate nel progetto: [`leveler_whistle.md`](../../Research/Reports/leveler_whistle.md).

- Fuori da 2,5–12 kHz non cerca.
- Un fischio più breve di circa 15 ms non viene confermato.
- Il traguardo non è una sporgenza di 0 dB: un rumore senza alcun fischio, della stessa durata, ne mostra
  4–9 per caso.
- Le armoniche di una voce cantata sopra una /z/ restano intatte, e con loro un eventuale fischio.
- Misurato, non ascoltato.
