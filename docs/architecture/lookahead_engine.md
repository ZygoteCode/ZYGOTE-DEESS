# ZLPE: motore di lookahead

Questo documento descrive come ZYDA allinea le riduzioni all'audio: il `GainShaper`
(`Source/Engine/ZLPE/GainShaper.h`), le linee di ritardo (`Source/DSP/Core/DelayLine.h`) e la loro
configurazione in `Source/Engine/ZSCI/ZydaProcessor.cpp` (`applyConfig()`, `controlStep()`,
`processLane()`, `latencyFor()`). Il codice è l'unica fonte di verità. Convenzioni e simboli come in
[`zyda_architecture.md` §1](zyda_architecture.md#1-convenzioni).

## 1. Principio

Con il lookahead l'audio arriva in uscita in ritardo di $L$ campioni rispetto al segnale che il
rilevatore ha già analizzato. Nel caso a banda larga:

$$y[n]=G[n]\,x[n-L],\qquad G[n]=10^{-\mathrm{GR}[n]/20}$$

dove $\mathrm{GR}[n]$ dipende solo da campioni già ricevuti, fino a $x[n]$. Con i filtri dinamici
lo schema è lo stesso: il filtro tempo-variante lavora su $x[n-L]$ con parametri calcolati al tempo
$n$. Il lookahead è un ritardo dell'audio, non una previsione (§8).

ZLPE riceve, a ogni passo di controllo (circa ogni 0,25 ms), due grandezze che restano costanti fino
al passo successivo:

- la **richiesta di livello** $l[n]$ (dB, ≥ 0): quanto la regione va ridotta *se* il frame è
  sibilante, già corretta da ZIG (ZDCE, [`zyda_architecture.md` §4.6](zyda_architecture.md#46-zdce-richieste-di-livello-per-regione));
- la **confidenza dell'evento** $c[n]\in[0,1]$ (ZTPE); nella lane vale
  $\max(c_{proprio},\,\ell\cdot c_{altro})$ con $\ell$ il link stereo.

ZLPE le combina e le trasforma, campione per campione, nella riduzione da applicare all'uscita.

## 2. GainShaper

Ogni lane ha sei shaper identici: /s/, /sh/, stadio 2, banda larga, più le due richieste prima della
guardia usate dall'ascolto Preserved. Tutti ricevono la stessa configurazione (`configureShapers()`)
e la stessa confidenza:

| Simbolo | Significato | Valore nel motore |
|---|---|---|
| $L$ | lookahead dello shaper (`c.lookahead`) | percorso IIR: $\operatorname{lround}(\min(\ell,\ell_{max})\cdot10^{-3}f_s)$; percorso STFT: $\max(N/2,L)$ (§6) |
| $A$ | lunghezza della rampa (`c.rampSamples`) | manuale: $\min(L,\max(1,\operatorname{lround}(t_a f_s)))$; Auto: §5; con $L=0$: 0 |
| $L-A$ | finestra della confidenza | quanto oltre il campione di livello viene cercata la confidenza |
| $H$ | hold | $\operatorname{lround}(\operatorname{clamp}(t_h,0,50\ \text{ms})\cdot f_s)$ |
| $\tau_A$ | attacco, solo con $L=0$ | $t_a\cdot\kappa_a$, con $\kappa_a$ limitato a [0,05; 4] |
| $\tau_R$ | rilascio | $\max(0{,}5\ \text{ms},t_r)$ × `releaseScale` della modalità × fattore del profilo |

A ogni campione, con stato $s$ (la riduzione restituita, in dB):

1. **Con lookahead** ($L>0$):
   - ritardo del livello di $L-A$ campioni (`levelDelay`) e massimo mobile della confidenza su
     $L-A+1$ campioni (`confidenceMax`, coda monotona):

$$
p[n]=\Big(l[s']+g[s']\,\max\big(0,\ l[s'+L-A]-l[s']\big)\Big)\cdot\max_{0\le i\le L-A}c[s'+i],\qquad s'=n-(L-A)
$$

     cioè il livello del campione $s'$ moltiplicato per la confidenza più alta tra $s'$ e $s'+L-A$: la
     confidenza raggiunta fino a $L-A$ campioni più tardi conta già dal primo campione dell'evento
     ("anticipazione dell'evento"). Dalla 0.5.0 anche il **livello** si anticipa, ma solo dentro
     l'evento e solo in salita: $g[s']=1$ se ZTPE tiene un evento attivo in qualche campione di
     $[s', s'+2\ \text{ms}]$, altrimenti 0. La parte iniziale di una sibilante, che cresce di circa 10 dB
     nei primi 40 ms, prende così il livello che raggiungerà $L-A$ campioni dopo; la coda della vocale prima
     dell'evento non cambia ([0013](../decisions/0013-level-anticipation.md));
   - **hold**: $h[n]=\max_{0\le k\le H}p[n-k]$;
   - **rampa** (`HoldAverage`, senza altro ritardo): $m[n]=\max_{0\le q\le A}h[n-q]$ e
     $v[n]=\frac{1}{A+1}\sum_{k=0}^{A}m[n-k]$; la somma mobile viene ricalcolata esattamente una volta
     per giro del buffer, quindi non deriva;
   - attacco istantaneo: se $v>s$ allora $s\leftarrow v$ (la rampa è l'attacco).
2. **Senza lookahead** ($L=0$): $v[n]=\max_{0\le k\le H}l[n-k]\,c[n-k]$ e, se $v>s$,
   $s\leftarrow v+a_A(s-v)$ con $a_A=e^{-1/(\tau_A f_s)}$. L'inizio di un evento viene in parte perso:
   è il prezzo, voluto, della latenza zero.
3. **Rilascio**: se $v<s$, $s\leftarrow v+a_R(s-v)$ con
   $a_R=\exp\!\big(-1/(\tau_R\cdot\max(r_{rel},0{,}05)\cdot f_s)\big)$, dove $r_{rel}$ è il fattore
   di rilascio adattivo della lane ([`zyda_architecture.md` §4.7](zyda_architecture.md#47-zlpe-modellazione-temporale)),
   ricalcolato a ogni passo di controllo e applicato a ogni campione.

Rampa e rilascio lavorano in dB: una rampa lineare in dB è esponenziale in ampiezza. Il fattore
d'attacco adattivo $\kappa_a=1-0{,}7\,a_a\,S(\text{onset};4,12)$ resta tra 0,3 e 1, conta solo senza
lookahead e viene conservato quando lo shaper viene riconfigurato (`configure()` ricalcola $a_A$ con
il fattore corrente).

**Risposta a un gradino** (confidenza costante 1). Una richiesta $D$ che compare nel sidechain al
campione $n_0$ produce, con $L>0$:

$$
s[n]=0\ \ \text{per}\ n<n_0+L-A,\qquad s[n_0+L-A+k]=\frac{k+1}{A+1}\,D\ \ (0\le k\le A)
$$

cioè una rampa lineare che parte $A$ campioni prima e raggiunge il valore pieno esattamente a
$n_0+L$, quando il campione $x[n_0]$ arriva in uscita. Per un impulso di un campione la salita è la
stessa, il massimo $D$ cade a $n_0+L$ e dura $H+1$ campioni; poi la richiesta scende a zero in $A+1$
campioni e lo stato la segue con il rilascio a un polo.

Test in `Tests/Unit/EngineTests.cpp`:

- `ZLPE: a lookahead demand is reached exactly when the event reaches the output`: con
  $L\in\{0,48,240,960\}$ campioni a 48 kHz, $A=L/2$ e confidenza 1, valore pieno a $n_0+L$ (errore
  < $10^{-9}$), zero a $n_0+L-A-1$ e più del 30 % del valore a metà rampa (la formula dà circa il 50 %);
- `ZLPE: confidence reached later in the event counts from its first sample (event anticipation)`:
  con $L$ = 480, $A$ = 48, $H$ = 0 a 48 kHz, livello 10 dB dall'inizio dell'evento e confidenza 0,35
  per i primi 300 campioni e poi 1, l'uscita a $n_0+L$ vale 10 dB (errore < $10^{-9}$); lo stesso
  evento senza lookahead parte da 3,5 dB.

La prima versione dello shaper modellava il prodotto $l\cdot c$ già formato e vedeva solo $A$
campioni avanti; il commento del codice ricorda che con attacco di 1 ms e lookahead di 5 ms l'inizio
di un evento veniva ridotto di circa un terzo del valore a regime.

## 3. Anticipazione dell'evento e rampa di durata di ZTPE

### 3.1 Che cosa vede il guadagno

Riferendo tutto al tempo del campione audio $t$, che esce al tempo $n=t+L$, dalle equazioni del §2
si ricava (prima dell'attacco istantaneo e del rilascio):

$$
v(t)=\frac{1}{A+1}\sum_{k=0}^{A}\ \max_{0\le q\le A,\ 0\le j\le H}\Big(l[u]\cdot\max_{u\le r\le u+L-A}c[r]\Big),\qquad u=t+A-k-q-j
$$

con $l$ e $c$ indicizzate nel tempo del sidechain. Il guadagno applicato a $x[t]$ usa quindi la
parte di livello fino al tempo $t+A$ e la confidenza fino al tempo $t+L$: **la rampa anticipa il
livello di $A$ campioni, la finestra anticipa la confidenza di $L-A$ campioni in più**.

### 3.2 La rampa di durata

ZTPE dà la confidenza $c=\tilde P\,(c_0+(1-c_0)\,S(\text{età};0,d_{min}))$
([`zyda_architecture.md` §4.3](zyda_architecture.md#43-ztpe-eventi-e-fasi)), che cresce per $d_{min}$
ms dall'inizio dell'evento. Per un evento che inizia al campione $s_0$, con livello costante $D$ e
confidenza non decrescente, al primo campione audio dell'evento il massimo della formula del §3.1 si
ottiene con $q=j=0$ e

$$
v(s_0)=\frac{D}{A+1}\sum_{k=0}^{A}c(L-k)
$$

cioè la confidenza media sulle età da $L-A$ a $L$. Con $\tilde P$ costante la frazione del valore a
regime è

$$
\phi(L,A)=c_0+(1-c_0)\,\frac{1}{A+1}\sum_{k=0}^{A}S\!\Big(\frac{L-k}{f_s};\,0,\,d_{min}\Big)
$$

e il valore pieno arriva all'età audio $\max(0,\,d_{min}-(L-A))$: la riduzione è piena già sul primo
campione se $L-A\ge d_{min}$. Valori della formula per $c_0$ = 0,35 (Transient Sensitivity 50 %) e
$d_{min}$ = 15 ms (valori predefiniti), a 48 kHz; per confronto, i valori con i 25 ms di v0.1.0:

| Impostazione | $L$ (ms) | $A$ (ms) | $L-A$ (ms) | $\phi$ | valore pieno all'età audio | $\phi$ in v0.1.0 |
|---|---|---|---|---|---|---|
| Zero Latency | 0 | 0 | — | 0,350, più il ritardo dell'attacco a un polo | 15 ms | 0,350 |
| Low Latency, 1 ms, attacco 1 ms | 1 | 1 | 0 | 0,353 | 15 ms | 0,351 |
| Balanced, 5 ms, attacco 1 ms (predefinito) | 5 | 1 | 4 | 0,491 | 11 ms | 0,406 |
| High Quality STFT, 5 ms ($L_{shaper}$ = 5,33 ms) | 5,33 | 1 | 4,33 | 0,509 | 10,7 ms | 0,414 |
| Balanced, 10 ms, attacco 1 ms | 10 | 1 | 9 | 0,802 | 6 ms | 0,560 |
| Auto (10 ms) con il prior di salita, $A = L/2$ | 10 | 5 | 5 | 0,675 | 10 ms | 0,493 |
| Balanced, 15 ms, attacco 1 ms | 15 | 1 | 14 | 0,997 | 1 ms | 0,752 |
| High Quality o Ultra IIR, 20 ms | 20 | 1 | 19 | 1,000 | 0 | 0,919 |
| High Quality o Ultra IIR, 30 ms | 30 | 1 | 29 | 1,000 | 0 | 1,000 |

**Perché 15 ms.** Le sibilanti sorde del parlato reale durano in genere 50–160 ms, mediana circa 90
([controllo delle etichette](../../Research/Reports/alignment_check.md)), non 150: con 25 ms di conferma
un terzo della sibilante riceveva una riduzione parziale. Su 8 voci di addestramento, a parità di
soglia, passare da 25 a 15 ms porta la riduzione su /s z/ da −3,80 a −3,98 dB e su /tʃ dʒ/ da −2,07 a
−2,27, e quella su /t/ solo da −0,41 a −0,43 dB: a riconoscere i burst pensa ormai il classificatore.

A questa frazione si somma la salita di $\tilde P$ stessa ($\tau$ = 2 ms), che all'inizio
dell'evento ha appena superato $\theta_{on}$.

### 3.3 Conseguenze

- Con $L$ fisso, rampa e finestra si dividono il lookahead: più rampa significa meno anticipo della
  confidenza.
- Con il lookahead Auto la rampa è limitata a metà del lookahead ($A \le L/2$, §5), così l'altra
  metà serve all'anticipazione della confidenza. Nella prima versione la rampa Auto poteva occupare
  tutto il lookahead ($A = L$ con il prior di salita di 15 ms): la finestra della confidenza era
  nulla e la frazione all'inizio dell'evento restava 0,433, come senza anticipazione.
- Il ritardo della confidenza (classificatore, levigatura di $\tilde P$, attraversamento di
  $\theta_{on}$, rampa di durata) viene compensato fino a $L-A$ campioni; quello della parte di
  livello (potenze di banda levigate con $\tau_b$ = 2 ms, curva statica) solo fino ad $A$.
- La finestra guarda in avanti a partire da ogni campione di livello: anche i campioni fino a $L-A$
  prima dell'inizio dell'evento (per esempio la coda di una vocale prima di una /s/) vengono
  moltiplicati per la confidenza dell'evento. Di solito la loro richiesta di livello è piccola
  (livello di regione sotto soglia, Vocal Brightness, termine armonico di ZIG), ma è una proprietà
  della formula. Dopo la fine dell'evento la finestra non prolunga la confidenza.

- La riduzione è piena dal primo campione solo se $L-A\ge d_{min}$: con i valori predefiniti di Event
  Duration servono 16 ms di lookahead con 1 ms di attacco (High Quality o Ultra); i 15 ms di Balanced
  ci arrivano quasi. Con i 5 ms predefiniti la frazione all'inizio dell'evento è circa 0,49.

## 4. Gate dei transienti sulla linea temporale d'uscita

- `trans` viene da ZCFM: $\max(P_{plos},\,S(\text{onset};8,16)(1-S(\text{run};10,30)))$ con attacco
  1 ms e rilascio 15 ms, così che un burst conservi la protezione per tutto il suo decadimento. La
  lane usa $\max(\text{proprio},\,\ell\cdot\text{altro})$.
- Il valore viene scritto a ogni campione in `transDelay` e letto con ritardo `c.lookahead`: è
  allineato con l'audio in uscita nel percorso IIR e con il centro del frame nel percorso STFT.
- Il gate vale $\text{gate}=1-TG\cdot\operatorname{clamp}_{[0,1]}(\mathrm{trans}_A)$, con
  $TG$ = Transient Protection/100, oppure 0 se la modalità disattiva la guardia (Creative).
- Moltiplica, dopo lo shaper, le riduzioni dei quattro shaper che agiscono sull'audio
  ($GR\leftarrow\text{gate}\cdot GR$) e le richieste prima della guardia dell'ascolto Preserved.
- Motivazione nel commento del codice: un burst allineato con l'uscita deve passare anche sotto una
  rampa di lookahead. La rampa può iniziare a ridurre fino a $A$ campioni prima di un evento; se in
  quel momento in uscita c'è un transiente, il gate toglie la riduzione.
- Il gate agisce sui dB: con $\mathrm{trans}$ = 1 e TG = 0,6 (predefinito) ogni riduzione è
  moltiplicata per 0,4.
- È distinto dal termine $\lambda_t C_{trans}$ di ZIG, che usa `trans` al passo di controllo (tempo
  del sidechain) per ridurre la richiesta; il gate usa `trans` allineato con l'uscita.

## 5. Lookahead Auto

- **Latenza fissa.** La scelta Auto vale `kAutoLookaheadMs` = 10 ms, limitati dal Performance mode:
  0 in Zero Latency (Auto resta inattivo), 5 ms in Low Latency, 10 ms in Balanced, High Quality e
  Ultra. La latenza non dipende dal profilo e non cambia mentre il profilo si aggiorna.
- **Rampa adattiva.**

$$A=\operatorname{clamp}\big(\operatorname{lround}(1{,}5\,\tau_{rise}\cdot10^{-3}f_s),\;1,\;\max(1,\lfloor L/2\rfloor)\big)$$

  con $\tau_{rise}$ il tempo di salita tipico in ms: il prior (15 ms, o il valore appreso con il
  profilo Custom) fuso con la mediana del profilo con peso $\min(1,n/20)$
  ([`zyda_architecture.md` §5.6](zyda_architecture.md#56-profilo-di-sibilanza-e-apprendimento)). Il
  fattore 1,5 è una scelta di progetto.
- Il tempo di salita di un evento (`EventSummary::riseMs`) è l'età dell'evento ZTPE nel momento in
  cui `hfDb` tocca il suo massimo.
- Con il prior, $1{,}5\cdot15$ = 22,5 ms supera $L/2$ e quindi $A = L/2$ (5 ms con 10 ms di
  lookahead): metà del lookahead è rampa, l'altra metà finestra della confidenza (§3.3). $A$ scende
  sotto $L/2$ se $\tau_{rise} < L/3$ (3,3 ms con 10 ms di lookahead). Il limite a $L/2$ è stato
  introdotto dopo aver visto che la rampa Auto, limitata solo da $L$, annullava l'anticipazione.
- **Cambio solo a riposo.** Cambiare $A$ sposta il punto di lettura $L-A$ del ritardo del livello e
  la finestra della confidenza, e durante un evento la richiesta ritardata potrebbe saltare. Per
  questo:
  - `applyConfig()` conserva la rampa corrente se Auto era già attivo con lo stesso lookahead, e ne
    calcola una nuova solo quando Auto viene scelto o il lookahead cambia (per esempio con il
    Performance mode);
  - `updateProfileDerived()`, eseguito alla fine di ogni evento, cambia $A$ solo se in tutte le lane
    $GR_s<0{,}05$ dB e $GR_{sh}<0{,}05$ dB.

## 6. Modalità spettrali

Nei modi High Quality e Ultra con il percorso STFT:

$$
L_{shaper}=\max(N/2,\,L),\qquad e=L_{shaper}-N/2,\qquad \text{latenza}=e+N=\max(N/2,L)+N/2
$$

- **Perché $N/2$.** Il frame calcolato al tempo $n$ contiene gli ultimi $N$ campioni dell'ingresso
  della STFT, cioè $x$ ritardato di $e$ (pre-ritardo `preDelay`); il suo centro corrisponde a
  $x[n-N/2-e]=x[n-L_{shaper}]$. Con lookahead $L_{shaper}$, lo shaper restituisce al tempo $n$ la
  riduzione allineata proprio a quel campione: la maschera del frame contiene la riduzione
  dell'evento che sta al suo centro. Il centro del frame arriva in uscita $N/2$ campioni dopo, con
  la sintesi e l'overlap-add: in tutto $e+N$.
- Se $L\le N/2$ il lookahead non costa latenza oltre $N$. Esempio: in High Quality a 48 kHz
  $N/2$ = 256 campioni (5,33 ms) ≥ 240 (5 ms), quindi la latenza è 512 campioni (10,67 ms). Se
  $L>N/2$ servono $e=L-N/2$ campioni di pre-ritardo e la latenza vale $L+N/2$.
- Rampa e finestra sono quelle del percorso IIR con $L_{shaper}$ al posto di $L$: in manuale
  $A=\min(L_{shaper},\max(1,\operatorname{lround}(t_a f_s)))$ e la finestra della confidenza vale
  $L_{shaper}-A$ (208 campioni, 4,33 ms, in High Quality a 48 kHz con 5 ms e attacco 1 ms).
- **Granularità.** La maschera viene ricalcolata a ogni passo $N/4$ (High Quality a 48 kHz: 128
  campioni, 2,67 ms; Ultra: 256 campioni, 5,33 ms) con le riduzioni modellate in quel campione; tra
  un frame e l'altro il guadagno è interpolato solo dalla sovrapposizione delle finestre.
- Picco dell'evento, transienti e severità sono letti con ritardo $L_{shaper}$, cioè allineati al
  centro del frame; la presenza usata dagli ascolti Sibilance Only e Residual è letta con ritardo pari
  alla latenza, cioè allineata all'uscita.

- L'ascolto Preserved usa le riduzioni modellate, allineate al centro del frame, e le ritarda di
  $N/2$ campioni (linea `guardDelay`, ritardo `c.latency - c.lookahead`), così resta allineato al
  segnale ascoltato. Il centro delle sonde degli ascolti segue il picco letto con ritardo pari alla
  latenza. Nella prima versione entrambi erano in anticipo di $N/2$ campioni nei modi STFT.

## 7. Tabella delle latenze

$$
L=\operatorname{lround}\!\big(\min(\ell,\ell_{max})\cdot10^{-3}f_s\big),\qquad
\text{latenza}=\begin{cases}L & \text{IIR}\\ \max(N/2,L)-N/2+N & \text{STFT}\end{cases}
$$

con $\ell_{max}$ = 0, 5, 15, 30, 30 ms per Zero Latency, Low Latency, Balanced, High Quality, Ultra e
$N$ = 512, 1024, 2048 (High Quality) o 1024, 2048, 4096 (Ultra) a 44,1/48, 88,2/96, 176,4/192 kHz.
Valori calcolati con le formule del codice, in campioni (millisecondi tra parentesi).

**Lookahead 5 ms (predefinito):**

| $f_s$ (kHz) | Zero Latency | Low Latency | Balanced | HQ / Ultra, IIR | HQ, STFT | Ultra, STFT |
|---|---|---|---|---|---|---|
| 44,1 | 0 | 221 (5,01) | 221 (5,01) | 221 (5,01) | 512 (11,61) | 1024 (23,22) |
| 48 | 0 | 240 (5,00) | 240 (5,00) | 240 (5,00) | 512 (10,67) | 1024 (21,33) |
| 88,2 | 0 | 441 (5,00) | 441 (5,00) | 441 (5,00) | 1024 (11,61) | 2048 (23,22) |
| 96 | 0 | 480 (5,00) | 480 (5,00) | 480 (5,00) | 1024 (10,67) | 2048 (21,33) |
| 176,4 | 0 | 882 (5,00) | 882 (5,00) | 882 (5,00) | 2048 (11,61) | 4096 (23,22) |
| 192 | 0 | 960 (5,00) | 960 (5,00) | 960 (5,00) | 2048 (10,67) | 4096 (21,33) |

**Lookahead 10 ms (anche Auto, tranne che in Zero Latency e Low Latency):**

| $f_s$ (kHz) | Zero Latency | Low Latency (limitato a 5 ms) | Balanced | HQ / Ultra, IIR | HQ, STFT | Ultra, STFT |
|---|---|---|---|---|---|---|
| 44,1 | 0 | 221 (5,01) | 441 (10,00) | 441 (10,00) | 697 (15,80) | 1024 (23,22) |
| 48 | 0 | 240 (5,00) | 480 (10,00) | 480 (10,00) | 736 (15,33) | 1024 (21,33) |
| 88,2 | 0 | 441 (5,00) | 882 (10,00) | 882 (10,00) | 1394 (15,80) | 2048 (23,22) |
| 96 | 0 | 480 (5,00) | 960 (10,00) | 960 (10,00) | 1472 (15,33) | 2048 (21,33) |
| 176,4 | 0 | 882 (5,00) | 1764 (10,00) | 1764 (10,00) | 2788 (15,80) | 4096 (23,22) |
| 192 | 0 | 960 (5,00) | 1920 (10,00) | 1920 (10,00) | 2944 (15,33) | 4096 (21,33) |

Note sulla tabella:

- a 44,1 kHz $5\cdot10^{-3}\cdot44100$ = 220,5 e `lround` arrotonda a 221 (5,01 ms);
- le colonne STFT valgono quando il Processing effettivo è Spectral o Hybrid oppure Phase = Linear.
  Con Processing Auto usano la STFT in High Quality e Ultra le modalità Natural Vocal, Intelligent
  Hybrid, Singing e Aggressive Repair (Hybrid); Precision Sibilance, Broadcast e Creative
  (Multiband), Wide Control e Split-Band (Split Band) e Full-Band (Wide Band) restano IIR, a meno
  di Phase = Linear;
- con le impostazioni predefinite (Natural Vocal, Balanced, 5 ms) la latenza è 240 campioni a
  48 kHz; il test d'integrazione VST3 controlla $\operatorname{lround}(0{,}005\,f_s)$ a 44,1, 48, 96
  e 192 kHz (`Tests/Integration/Vst3HostTests.cpp`);
- il test `Latency: reported value equals the measured alignment in every performance mode` misura
  con un impulso la colonna "lookahead 10 ms" con Processing Hybrid (colonne IIR per Zero Latency,
  Low Latency e Balanced, STFT per High Quality e Ultra) a tutte e sei le frequenze.

## 8. Solo informazione già nel buffer

- Ogni operazione usa campioni già ricevuti: la parte di livello viene ritardata di $L-A$ campioni e
  la confidenza viene cercata tra quel campione e il presente; hold e rampa lavorano su valori
  passati; le linee di ritardo restituiscono valori scritti $L$ o $e$ campioni prima; il frame STFT è
  formato dagli ultimi $N$ campioni d'ingresso. Nessun descrittore viene estrapolato e nessun
  campione non ancora acquisito viene stimato.
- L'uscita al tempo $n$ dipende solo da $x[0..n]$ (e dal sidechain fino a $n$): il sistema è causale,
  e il "futuro" che il guadagno vede rispetto a $x[n-L]$ è solo il contenuto delle linee di ritardo.
- La latenza dichiarata all'host è esattamente il ritardo applicato all'audio, al dry e agli ascolti
  (test di latenza del §7).

## 9. Allineamento dei segnali di controllo

| Segnale | Origine | Ritardo | Allineato con |
|---|---|---|---|
| audio, percorso IIR | ingresso | $L$ (`audioDelay`) | uscita |
| audio, percorso STFT | ingresso | $e$ (`preDelay`) + $N$ (STFT) | uscita |
| richieste di livello | ZDCE + ZIG → ZLPE | $L_{shaper}-A$ (`levelDelay`), poi rampa $A$ | campione in cui la richiesta è comparsa: uscita (IIR) o centro del frame (STFT) |
| confidenza dell'evento | ZTPE → ZLPE | massimo sui $L_{shaper}-A$ campioni successivi al campione di livello | come sopra, con la confidenza raggiunta fino a $L_{shaper}-A$ campioni dopo |
| picco dell'evento | ZTPE | $L_{shaper}$ (`peakDelay`, letto al passo di controllo) | uscita (IIR) o centro del frame (STFT) |
| transienti | ZCFM | $L_{shaper}$ (`transDelay`) | come sopra |
| severità | ZDCE | $L_{shaper}$ (`severityDelay`) | come sopra |
| presenza (ascolti) | confidenza ZTPE | latenza (`presenceDelay`) | uscita |
| dry | ingresso | latenza (`dryDelay`) | uscita |
| segnale di rilevamento (ascolto Detection) | rilevamento dopo l'EQ del sidechain | latenza (`detectorDelay`) | uscita |

Il picco dell'evento allineato decide i centri dei tagli e la frequenza dello split al passo di
controllo; transienti, severità e presenza allineati sono letti a ogni campione in `processLane()`.

## 10. Scelte di progetto senza misura

| Valore | Dove |
|---|---|
| lookahead massimo per modo: 0, 5, 15, 30, 30 ms | `maxLookaheadMilliseconds()` |
| Auto = 10 ms | `kAutoLookaheadMs` |
| rampa Auto = 1,5 × tempo di salita tipico | `applyConfig()`, `updateProfileDerived()` |
| divisione del lookahead tra rampa $A$ e finestra della confidenza $L-A$ | `GainShaper::configure()` |
| soglia di riposo 0,05 dB per cambiare la rampa Auto | `updateProfileDerived()` |
| hold massimo 50 ms | `applyConfig()` |
| rilascio minimo 0,5 ms; fattore di rilascio minimo 0,05 | `GainShaper` |
| fattore d'attacco limitato a [0,05; 4] | `GainShaper::setAttackScale()` |
| dissolvenze del declick di 5 ms | `ZydaProcessor::process()` |
| lookahead STFT $\max(N/2,L)$ | `applyConfig()`, `latencyFor()` |

Nessuno di questi valori è stato ottimizzato con misure documentate nel repository; il protocollo
per misurare la cattura dell'onset in funzione del lookahead (0, 2, 5, 10, 20, 30 ms) è in
[`benchmark_strategy.md` §4](../validation/benchmark_strategy.md).
