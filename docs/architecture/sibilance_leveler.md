# ZSLE: S Leveler

`Source/Engine/ZSLE/SibilanceLeveler.h`, collegato in `ZydaProcessor.cpp` (`levelerControl()`,
`laneLevelerControl()`, `levelerSample()`). Stadio **facoltativo, spento di fabbrica**: a interruttore
spento non esegue codice e l'uscita è identica bit per bit a v0.2.0
([§8](#8-spento-vuol-dire-spento)). Decisione: [0009](../decisions/0009-sibilance-leveler.md).

## 1. Il problema

Un de-esser a soglia chiede "da che livello in su devo ridurre?". Misurato su voci reali con le stesse
impostazioni:

- **tra voci diverse** la riduzione media va da 1,2 a 4 dB; per avere sempre 3 dB la soglia andrebbe
  spostata tra −6 e −36 dB;
- **dentro una voce** le S ballano di circa 10 dB (dal 10° al 90° percentile) e dopo il de-esser ne
  restano circa 8: una soglia comprime le differenze, non le toglie.

Un fonico che lavora a mano non usa una soglia: guarda ogni S e le dà **un** guadagno. ZSLE fa questo.

## 2. Guadagno

L'utente dice quanto forti vuole le S rispetto alla voce (*S Level*, $T$). Per ogni sibilante, in dB:

$$
G=\operatorname{clamp}\bigl(\ell-W,\,-U,\,M\bigr),\qquad W=T+(1-e)\,(\ell-\tilde\ell)
$$

| Simbolo | Significato | Controllo |
|---|---|---|
| $\ell$ | livello della sibilante sopra 2 kHz rispetto alla voce (§3, §4) | — |
| $T$ | livello voluto | S Level, −20…0 dB, predefinito −12 |
| $e$ | uniformità: 1 = tutte uguali, 0 = si sposta solo la S tipica e le differenze restano | S Evenness, 0–100 %, predefinita 100 |
| $\tilde\ell$ | mediana delle ultime 20 sibilanti di questa voce; −8,5 dB finché non ne sono finite tre | — |
| $U$ | massimo che una S debole può salire | Lift Soft S, 0–6 dB, predefinito 3 |
| $M$ | massima riduzione | Max Reduction |

$G>0$ riduce, $G<0$ alza. Nel parlato letto metà delle sibilanti sta tra −12 e −5 dB (413 sibilanti, 14
voci): è la fascia verde nel grafico della pagina EASY. Sotto circa −17 dB una /s/ comincia a somigliare
a una /θ/.

## 3. Il riferimento di voce

Il livello "rispetto alla voce" vale quanto il suo riferimento. Il `voiceDb` dello stadio a soglia è una
media **in dB** su un secondo: attorno alle vocali vicine alla sibilante oscilla di 5,0 dB (deviazione
standard), perché frame deboli e code contano quanto le vocali piene. La media della **potenza** degli
stessi frame sonori oscilla di 2,6–2,9 dB. ZSLE usa la seconda:

$$
P\leftarrow p+a\,(P-p),\qquad a=e^{-1/(f_c\cdot 1\,\text{s})},\qquad p=10^{L/10}
$$

aggiornata solo con periodicità > 0,6 e livello 10 dB sopra il fondo. `voiceDb` non è stato toccato: è
il riferimento della soglia, cambiarlo avrebbe cambiato il suono di v0.2.0. Il riferimento si congela
all'inizio di ogni sibilante.

## 4. Il livello di un suono che non è finito

Il livello medio di una sibilante si conosce quando è finita; il guadagno serve all'inizio. ZSLE lo
prevede mentre il suono cresce, da quello che ha già sentito e da quello che questa voce fa di solito:

$$
\ell(t)=w\,m+(1-w)\,\tilde\ell+b,\qquad w=1-0{,}55\,e^{-t/21},\qquad b=-3{,}2+6{,}4\,e^{-t/27}
$$

con $t$ l'età in ms e $m$ il massimo, fin qui, della potenza sopra 2 kHz lisciata su 4 ms, rispetto al
riferimento. Il massimo e non la media: sale una volta sola, quindi il guadagno non insegue le
irregolarità del rumore. $w$ e $b$ sono adattati su 1096 sibilanti di 14 voci:

| Età | 10 ms | 30 ms | 60 ms |
|---|---|---|---|
| Errore di previsione (rms) | 3,0 dB | 1,9 dB | circa 1,35 dB |

Con il lookahead la previsione usata per l'attacco è già quella di qualche millisecondo dopo. Dentro
una sibilante il guadagno si sposta in media di 1,1 dB.

Il livello è misurato prima dei tagli di De-Whistle. Un fischio porta buona parte dell'energia della sua S:
quando i tagli sono aperti il guadagno sconta quanto tolgono sopra 2 kHz, $G=\operatorname{clamp}(\ell-W-\Delta,\,-U,\,M)$ con

$$
\Delta=10\log_{10}\frac{\sum_k P_k}{\sum_k P_k\,\lvert H(f_k)\rvert^2},\qquad
\lvert H(f)\rvert^2=\prod_j\frac{g_j^2+x_j^2}{1+x_j^2},\quad x_j=Q\Bigl(\frac{f}{f_j}-\frac{f_j}{f}\Bigr)
$$

($P_k$ spettro mediato di ZWSE, $g_j$ guadagno del taglio). Senza lo sconto, sulle voci di progetto, il livello
mediano con i due stadi accesi era −13,2 dB per −12 chiesti; con lo sconto è −12,4.

## 5. Quando agisce

Il guadagno viene moltiplicato per tre fattori tra 0 e 1:

- **evento**: $\min(1,\text{confidenza}/0{,}75)$ trattenuta al massimo per tutta la sibilante, per
  $S(\tilde P;\,0{,}15;\,0{,}4)$ sulla probabilità lisciata, che lo chiude appena il suono finisce, e (dalla
  0.4.0) per $1-S(\hat P_{plos};\,0{,}15;\,0{,}35)$, che lo chiude mentre suona uno scoppio (/st/, /ts/);
- **presenza**: $S(h-h_{max};\,-18;\,-8)$, con $h$ il livello sopra 2 kHz dell'audio **che sta uscendo**
  e $h_{max}$ quello raggiunto dalla sibilante. La rampa del lookahead non tocca così la vocale prima e
  il rilascio non tocca quella dopo;
- **transitori**: lo stesso di tutti gli altri stadi (Transient Protection).

`LevelShaper` applica la finestra di lookahead (la stessa di ZLPE,
[`lookahead_engine.md`](lookahead_engine.md)) e due costanti di tempo: attacco dal lookahead o da Attack,
rilascio 0,3 × Release, più corto perché questo guadagno non sfuma da solo con il livello.

## 6. Il filtro

Un ripiano alto sotto l'energia della sibilante: tutta la S si muove insieme, quindi il suo colore resta;
il corpo sonoro di una /z/ non si muove. Frequenza $0{,}45\,f_c$, dove $f_c$ è il baricentro della
regione /s/ o, quando porta energia, della /sh/; limitata a 1,2–6 kHz e lisciata.

| Percorso | Filtro |
|---|---|
| IIR (Split Band, Multiband, Hybrid) | `LevelShelf`: ripiano SVF del 2° ordine, identità esatta a 0 dB |
| IIR e STFT, Wide Band | guadagno piatto |
| STFT | banda `HighShelf` in più nella maschera, centro $1{,}2\,f$, larga mezza ottava |

## 7. Che cosa sostituisce

Quando è acceso, le richieste degli stadi a soglia (/s/, /sh/, stadio 2, banda larga) valgono zero. Non si
sommano: due sistemi che decidono il livello della stessa S si contraddirebbero. Diciannove controlli non
hanno quindi effetto, e l'editor li attenua: Threshold, Threshold Mode, Focus, Range, Ratio, Knee, Hold,
Adaptive Attack, Adaptive Release, Intelligibility Guard, Natural Sibilance, Consonant e Fricative
Protection, Brightness, Character Preservation, Adaptive Reduction, Stage 2 con i suoi due controlli.
L'elenco (`replacedByLeveler()`) viene da una misura, ogni controllo ai due estremi in sei configurazioni,
e un test lo tiene vero.

Tutto il resto continua a valere: Sensitivity, Selectivity, banda, profilo e modo decidono **che cosa** è
una sibilante; Attack, Release, Lookahead, Max Reduction e Transient Protection **come** ci si arriva.

Le fricative /f θ/ non sono protette da una guardia ma dal rilevatore: senza evento non c'è guadagno.

## 8. Spento vuol dire spento

- Nessuna istruzione dello stadio gira da spento, tranne il controllo dell'interruttore (e la coda, se
  viene spento a metà di una S).
- La latenza non cambia mai: `latencyFor()` non legge i nuovi parametri.
- Accendere e spegnere durante la riproduzione non fa clic: il guadagno parte da zero e sfuma.
- `Research/Python/regression_check.py` confronta 903 casi con il renderer di v0.2.0, campione per
  campione.

## 9. Stereo

Con i canali collegati il riferimento è la voce del canale più forte e il guadagno viene dal canale dove
la sibilante è più forte: l'immagine non si sposta. In Dual Mono ogni canale ha il suo.

## 10. Listen Ahead (0.5.0)

Con *Listen Ahead* a 300 ms ([0014](../decisions/0014-listen-ahead.md)) il guadagno non si applica più nelle
lane ma in un post-stadio che ritarda l'uscita di $D$ campioni in più (latenza totale 300 ms). Il Leveler tiene
una linea del tempo di segmenti, uno per S, in campioni d'ingresso:

- un segmento comincia 3 ms prima dell'evento e finisce 3 ms dopo l'ultimo passo con $P(\text{sibilante}) > 0{,}4$;
- mentre la S suona il suo guadagno è quello predetto (§4); quando finisce diventa quello **esatto**, dal livello
  medio di potenza dell'intera S;
- fino a quando il segmento comincia a uscire, il riferimento si affina con i frame sonori sentiti dopo la S:
  $P_\text{rif} = (w P_\text{prima} + \sum P_\text{dopo}\Delta t)/(w + T_\text{dopo})$ con $w = 500$ ms;
- una S più lunga del ritardo segue la sua stima finché suona;
- alzare richiede certezza: il guadagno negativo si moltiplica per $S(\bar P; 0{,}45, 0{,}65)$, con $\bar P$ la
  probabilità media dell'evento;
- all'uscita, rampe lineari di 1,5 ms prima e 4 ms dopo il segmento, lisciatura di 1 ms, collegamento stereo
  come al §9, gate dei transienti ritardato di $D$; con De-Whistle acceso il guadagno sottrae la perdita media
  dei tagli su quella S, e le lane prendono 15 ms di lookahead.

## 11. Misure e limiti

Risultati su voci mai usate nel progetto: [`leveler_whistle.md`](../../Research/Reports/leveler_whistle.md).

- Le S non diventano *uguali*: l'errore residuo è di circa 2 dB (rms), quasi tutto dal riferimento di
  voce; Listen Ahead lo riduce (§10).
- Listen Ahead costa 300 ms di latenza: è per il mixaggio e la post-produzione. Il risultato non può essere più regolare della definizione di "rispetto alla voce".
- Finché non ha sentito una vocale non fa nulla: non ha niente con cui confrontare.
- Una S alzata porta con sé il rumore di fondo che ha sotto, al massimo di Lift.
- Le prime tre sibilanti usano come tipica quella del parlato medio.
- Misurato, non ascoltato.
