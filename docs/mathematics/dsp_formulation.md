# Formulazione matematica del DSP di ZYDA

Questo documento raccoglie le equazioni di ZYDA così come sono implementate in `Source/DSP/**` e
`Source/Engine/**` (motore DSP 0.3.0). Il codice è l'unica fonte di verità: ogni costante qui
riportata è quella del file indicato. La descrizione architetturale è in
[`zyda_architecture.md`](../architecture/zyda_architecture.md); lookahead e latenze in
[`lookahead_engine.md`](../architecture/lookahead_engine.md); la guardia ZIG, con la derivazione
completa, in [`consonant_preservation.md`](../architecture/consonant_preservation.md). Le formule dei due
stadi facoltativi sono nei loro documenti: [`sibilance_leveler.md`](../architecture/sibilance_leveler.md) e
[`whistle_suppressor.md`](../architecture/whistle_suppressor.md).

La numerazione delle sezioni 0, 2, 3, 3.4, 6 e 7 è quella citata nei commenti del codice (per
esempio `MathUtils.h` rimanda al §0). Nel flusso del segnale ZLPE (§9) viene prima di ZSSE (§7–§8).

| Sezione | Contenuto | File principali |
|---|---|---|
| 0–1 | convenzioni numeriche, notazione | `DSP/Core/MathUtils.h`, `OnePole.h` |
| 2 | banco di filtri di analisi | `DSP/Filtering/AnalysisFilterbank.h`, `Svf.h` |
| 3 | descrittori acustici, trasformazione d'ingresso | `DSP/Analysis/SpectralFeatures.h`, `PitchTracker.h`, `DSP/Core/MinStatistics.h`, `Engine/ZSCE/SibilanceClassifier.h` |
| 4 | classificazione | `Engine/ZSCE/`, `ZydaProcessor::controlStep()` |
| 5 | eventi | `Engine/ZTPE/EventTracker.h` |
| 6 | richieste per regione e guardia | `Engine/ZDCE/DynamicControl.h`, `Engine/ZIG/IntelligibilityGuard.h` |
| 7 | STFT | `Engine/ZSSE/SpectralEngine.h`, `DSP/Core/Fft.h` |
| 8 | filtri IIR dinamici | `Engine/ZSSE/DynamicFilters.h`, `ZydaProcessor::processLane()` |
| 9 | modellazione temporale | `Engine/ZLPE/GainShaper.h`, `DSP/Core/DelayLine.h` |
| 10–11 | stereo, uscita, Auto Gain, declick | `Engine/ZSCI/ZydaProcessor.cpp` |

## 0. Convenzioni numeriche

- Lo stato di rilevatori, filtri e levigatori è in doppia precisione; i buffer audio sono `float`.
  Ogni campione d'ingresso del rilevatore passa per `sanitise` (NaN e infiniti diventano 0), così un
  campione corrotto non può avvelenare uno stato ricorsivo.
- Livelli e conversioni:

$$
L_P(e)=10\log_{10}\max(e,10^{-12}),\qquad L_A(a)=20\log_{10}\max(\lvert a\rvert,10^{-6}),\qquad
g(\mathrm{dB})=e^{\,\mathrm{dB}\cdot\ln10/20}
$$

  con pavimento −120 dB in entrambi i casi. La riduzione di guadagno (GR) è in dB e positiva per
  l'attenuazione.
- **Smoothstep**, mappa di confidenza di tutti i rilevatori:

$$
S(x;a,b)=\begin{cases}0 & x\le a\\ t^2(3-2t),\quad t=\dfrac{x-a}{b-a} & a<x<b\\ 1 & x\ge b\end{cases}
$$

  monotona, limitata in [0, 1] e $C^1$, quindi le confidenze non saltano. Se $b\le a$ diventa un
  gradino: 1 per $x\ge b$, 0 altrimenti.
- **Filtro a un polo**: $a(\tau,f)=e^{-1/(\tau f)}$ (0 se $\tau\le0$ o $f\le0$) e
  $y[n]=u[n]+a\,(y[n-1]-u[n])$. La risposta al gradino raggiunge il 63,2 % dopo $\tau$; il tempo di
  salita 10–90 % vale $\tau\ln9\approx2{,}197\,\tau$. Ogni passo è una combinazione convessa di stato
  e ingresso, quindi l'uscita resta tra i due (stabilità BIBO).
- **AttackRelease**: come sopra, con il coefficiente d'attacco quando $u>y$ e quello di rilascio
  altrimenti.
- **Convenzione dei tempi**: ogni $\tau$ del codice e di questo documento è la costante al 63 % di un
  filtro a un polo. Il report di ricerca ricorda che la convenzione 10–90 % differisce di un fattore
  $\ln9\approx2{,}2$, quindi la stessa etichetta "1 ms" può indicare tempi diversi tra prodotti.
- `SmoothDecoupled` (rilevatore "smooth decoupled" di Giannoulis, Massberg & Reiss) e `LowShelf`
  sono presenti in `OnePole.h` e `Svf.h` ma il motore non li usa.

## 1. Notazione e frequenze

- $n$: indice di campione; $f_s$: frequenza di campionamento.
- $M_c=\max(1,\operatorname{round}(f_s/4000))$: passo di controllo in campioni; $f_c=f_s/M_c$;
  $\Delta t=M_c/f_s$ s e $\Delta t_{ms}=1000\,\Delta t$. Il contatore avanza sull'indice globale dei
  campioni, indipendente dai blocchi dell'host.
- $m$: indice del passo di controllo.
- $b$: indice di banda; $f_b$ centro; $B_b$ larghezza; $P_b$ potenza; $\Phi_b=P_b/B_b$ stima della PSD.
- $\mathcal B(f)$ (`firstBandAtOrAbove`): la prima banda con $f_b\ge f-10^{-6}$, oppure $n_b$ (numero
  di bande) se non esiste.
- $P_k$: probabilità della classe $k$ (sibilante, non sibilante, sonora, occlusiva, respiro,
  silenzio).

## 2. Banco di filtri di analisi

### 2.1 Bande

Centri nominali a terzi d'ottava IEC 61260: 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250,
1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000 Hz, tenendo quelli con
$f_b\le\min(16000,\,0{,}42f_s)+1$ Hz (al massimo 24). Si hanno $n_b=22$ bande per $f_s\ge38{,}1$ kHz,
quindi a tutte le frequenze standard da 44,1 kHz in su, e 21 bande a 32 kHz.

Qualità del terzo d'ottava e larghezza di banda:

$$
Q_3=\frac{1}{2^{1/6}-2^{-1/6}}\approx4{,}3185,\qquad B_b=\frac{f_b}{Q_3}
$$

### 2.2 SVF trapezoidale

Ogni sezione è uno state-variable filter trapezoidale (TPT, `Svf.h`):

$$
g=\tan\frac{\pi f}{f_s},\quad k=\frac1Q,\quad a_1=\frac{1}{1+g(g+k)},\quad a_2=g\,a_1,\quad a_3=g\,a_2
$$

$$
\begin{aligned}
v_3&=v_0-ic_2, & v_1&=a_1\,ic_1+a_2\,v_3, & v_2&=ic_2+a_2\,ic_1+a_3\,v_3,\\
ic_1&\leftarrow2v_1-ic_1, & ic_2&\leftarrow2v_2-ic_2, &&\\
\mathrm{lp}&=v_2, & \mathrm{bp}&=v_1, & \mathrm{hp}&=v_0-k\,v_1-v_2,\quad \mathrm{bp}_{norm}=k\,v_1
\end{aligned}
$$

con $f$ limitata a $[1,\,0{,}49f_s]$ e $Q\ge10^{-3}$. Vale l'identità complementare esatta
$\mathrm{lp}+k\,\mathrm{bp}+\mathrm{hp}=v_0$, base del taglio dinamico del §8.1; lo split del §8.2 usa
le stesse ricorrenze nella forma di shelving. Il prototipo analogico di
$\mathrm{bp}_{norm}$ è

$$
H_{BP}(s)=\frac{k\,s/\omega_c}{(s/\omega_c)^2+k\,s/\omega_c+1},
$$

con guadagno 1 e fase nulla a $f_c$; la trasformazione bilineare con pre-distorsione
($g=\tan(\pi f_c/f_s)$) mantiene esatta la frequenza centrale. La struttura TPT è stabile per ogni
$g>0$, $k>0$ e regge la modulazione dei coefficienti.

### 2.3 Passa-banda del 4° ordine

$$
y_b=\mathrm{BP}_{norm}\big(\mathrm{BP}_{norm}(x;f_b,Q_b);f_b,Q_b\big),\qquad Q_b=0{,}6436\,Q_3\approx2{,}779
$$

Perché 0,6436: per il prototipo $\lvert H_{BP}\rvert^2=1/(1+Q^2u^2)$ con $u=f/f_b-f_b/f$. Ai bordi del
terzo d'ottava, $f=f_b2^{\pm1/6}$, si ha $u=\pm1/Q_3$ e quindi $Q_bu=\pm0{,}6436$; la cascata dà

$$
\lvert H\rvert^2=\frac{1}{(1+0{,}6436^2)^2}\approx0{,}500\quad(-3{,}01\ \text{dB}),
$$

perché $0{,}6436^2\approx\sqrt2-1$. Le pendenze fuori banda sono di 12 dB/ottava. Il commento del
codice riporta che un banco del 2° ordine, provato prima, con pendenze di 6 dB/ottava spalmava una
sinusoide a 6,3 kHz sulle bande vicine (flatness 0,26, indice di sibilanza 22 dB) e confondeva i
descrittori che separano le sibilanti dalle fricative piatte.

### 2.4 Potenza di banda

$$
P_b[n]=y_b^2[n]+a_b\big(P_b[n-1]-y_b^2[n]\big),\qquad a_b=a(\tau_b,f_s),\qquad
\tau_b=\max\big(2\ \text{ms},\,1{,}5/f_b\big)
$$

$\tau_b$ vale 2 ms per $f_b\ge750$ Hz, cioè dalla banda di 800 Hz in su, e 12 ms a 125 Hz, 6 ms a
250 Hz, 3 ms a 500 Hz, 2,38 ms a 630 Hz. Motivazione nel codice: abbastanza breve da seguire l'inizio
di una sibilante nelle bande alte, abbastanza lunga da togliere l'ondulazione a $2f_b$ del quadrato
nelle bande basse. Poiché $P_b\approx\Phi(f_b)\,B_b$, le somme pesate con $P_b$ sui centri di banda
approssimano i momenti in frequenza lineare della PSD.

Costo per campione: due SVF, un quadrato e un filtro a un polo per banda; nessuna latenza, nessuna
allocazione. Test (`Tests/Unit/AnalysisTests.cpp`): 22 bande con centri crescenti a 44,1, 48, 96 e
192 kHz; sinusoidi a 250, 1000, 4000 e 8000 Hz finiscono nella propria banda con potenza entro
0,6 dB da $a^2/2$, cioè guadagno unitario al centro.

## 3. Descrittori acustici

I descrittori di `SibilanceFeatures` sono aggiornati da `FeatureExtractor::update()` ogni $M_c$
campioni; il conteggio degli zero crossing, l'ingresso di YIN e le energie della banda alta per
l'onset avanzano invece a ogni campione.

### 3.1 Livelli e regioni

Insiemi di bande:

| Insieme | Bande | Centri (22 bande) |
|---|---|---|
| tutte | $0\le b<n_b$ | 125 Hz – 16 kHz |
| lf | $b<\mathcal B(1600)$ | 125–1250 Hz |
| hf | $b\ge\mathcal B(2000)$ | 2–16 kHz |
| s | $b\ge\mathcal B(5000)$ | 5–16 kHz |
| sh | $\mathcal B(2000)\le b<\mathcal B(5000)$ | 2–4 kHz |

$$
L=L_P\Big(\sum_{tutte}P_b\Big),\quad L_{lf},\quad L_{hf},\quad R_{hf}=L_{hf}-L_{lf},\quad L_s,\quad L_{sh},\quad R_s=L_s-L_{sh}
$$

(`levelDb`, `lfDb`, `hfDb`, `hfRatioDb`, `sDb`, `shDb`, `sRatioDb`).

**Indice di sibilanza** (`contrastDb`):

$$
C=L_P\Big(\max_{\mathcal B(2500)\le b<b_{13}}\Phi_b\Big)-L_P\Big(\max\big(\min_{\mathcal B(800)\le b<\mathcal B(2500)}\Phi_b,\;10^{-30}\big)\Big),
\qquad b_{13}=\min(n_b,\mathcal B(13000))
$$

cioè PSD massima sui centri 2,5–12,5 kHz meno PSD minima sui centri 0,8–2 kHz (massimo inizializzato a
$10^{-30}$, minimo a $10^{30}$). È ispirato al "grado di sibilanza" AmpD$_{M-LMin}$ di Koenig et al.
(2013), picco in banda media meno minimo in banda bassa, per cui il report riporta 20–45 dB nelle
sibilanti adulte. Il codice lo calcola su stime di PSD a terzi d'ottava, non sugli spettri multitaper
dello studio; `fit_classifier.py` annota che le soglie della letteratura non si trasferiscono a
questa misura, e le regole usano la soglia calibrata sul train, $S(C;14,20)$ dB (§4.2).

### 3.2 Forma spettrale

**Momenti** sulle bande $b\ge\mathcal B(1000)$. Con $w=\sum P_b$, se $w>10^{-12}$:

$$
\mu=\frac{\sum P_bf_b}{w},\qquad p_b=\frac{P_b}{w},\qquad m_j=\sum p_b\,(f_b-\mu)^j\ \ (j=2,3,4)
$$

$$
\sigma=\sqrt{\max(m_2,\,1\ \text{Hz}^2)},\qquad \text{skew}=\frac{m_3}{\sigma^3},\qquad
\text{kurt}=\frac{m_4}{m_2^2+10^{-30}}-3
$$

(`centroidHz`, `spreadHz`, `skewness`, `kurtosis` in eccesso). Se $w\le10^{-12}$ i momenti
conservano i valori precedenti. Con pesi $P_b\propto\Phi(f_b)\,B_b$ approssimano i momenti spettrali
in frequenza lineare usati da Forrest et al. (1988) e Jongman et al. (2000). Per una PSD piatta il
centroide teorico è circa 9 kHz; il commento del test indica circa 7 kHz misurati, perché le bande
alte vicine a $f_s/3$ sono deformate dalla trasformazione bilineare (il test accetta 6–11 kHz).

**Flatness** sulle bande hf, con $\Phi'_b=\max(\Phi_b,10^{-20})$ e $K$ bande:

$$
F=\operatorname{clamp}_{[0,1]}\left(\frac{\exp\big(\frac1K\sum\ln\Phi'_b\big)}{\frac1K\sum\Phi'_b+10^{-30}}\right)
$$

cioè media geometrica su media aritmetica (definizione di Peeters et al. 2011, qui su stime di PSD a
terzi d'ottava). Test: una sinusoide a 6,3 kHz dà $F<0{,}2$, il rumore bianco $F>0{,}85$, con
variazione inferiore a 0,01 tra livelli distanti 40 dB.

**Picco** nell'intervallo di rilevamento $[b_{lo},b_{hi})$, con
$b_{lo}=\mathcal B(\max(1000,\,0{,}89f_{lo}))$ e
$b_{hi}=\min\big(n_b,\max(b_{lo}+1,\mathcal B(1{,}12f_{hi}))\big)$, dove $f_{lo}$ e $f_{hi}$ sono i
limiti di Frequency Low e Frequency High già limitati (§6.1). Sia $b^*$ il primo massimo di $\Phi_b$.
Se $0<b^*<n_b-1$, con $\alpha=L_P(\Phi_{b^*-1})$, $\beta=L_P(\Phi_{b^*})$, $\gamma=L_P(\Phi_{b^*+1})$ e
$\mathrm{den}=\alpha-2\beta+\gamma$:

$$
f_{peak}=\begin{cases}f_{b^*}\cdot2^{\delta/3},\quad \delta=\operatorname{clamp}\Big(\dfrac{\alpha-\gamma}{2\,\mathrm{den}},-\tfrac12,\tfrac12\Big) & \mathrm{den}<-10^{-9}\\[8pt] f_{b^*} & \text{altrimenti}\end{cases}
$$

Interpolazione parabolica in dB sull'indice di banda, cioè in $\log_2 f$ con passo di un terzo
d'ottava; le bande vicine possono stare fuori dall'intervallo di rilevamento. Test: una sinusoide a
6,3 kHz dà un picco entro 400 Hz.

### 3.3 Descrittori temporali

**Zero crossing** (`zcrHz`). Sul segnale di rilevamento (dopo l'EQ del sidechain) un
attraversamento avviene al campione $n$ se $(x[n]\ge0)\ne(x[n-1]\ge0)$ e
$\lvert x[n]-x[n-1]\rvert>10^{-7}$. A ogni passo di controllo il conteggio diventa un tasso e viene
levigato:

$$
\text{rate}=\frac{\text{conteggio}}{\Delta t},\qquad z\leftarrow\text{rate}+a_z\,(z-\text{rate}),\qquad a_z=a(0{,}004\ \text{s},\,f_c)
$$

($\tau$ = 4 ms). Test: una sinusoide a 1 kHz dà 2000 ± 100 attraversamenti al secondo.

**Periodicità e F0** (`PitchTracker`, algoritmo YIN come indicato nel codice):

- anti-aliasing: due passa-basso SVF a 900 Hz con $Q=1/\sqrt2$ in cascata, a $f_s$;
- decimazione $D=\max(1,\operatorname{round}(f_s/8000))$: si tiene un campione quando l'indice
  globale è multiplo di $D$; $f_{sd}=f_s/D$;
- finestra $W=\operatorname{clamp}(\operatorname{round}(0{,}015f_{sd}),16,256)$; ritardi
  $\tau_{min}=\max(2,\operatorname{round}(f_{sd}/1000))$, $\tau_{max}=\min(254,\operatorname{round}(f_{sd}/55))$;
  un'analisi ogni $\max(1,\operatorname{round}(0{,}005f_{sd}))$ campioni decimati, quando il buffer ne
  contiene almeno $W+\tau_{max}+1$.

| $f_s$ (kHz) | 44,1 | 48 | 88,2 | 96 | 176,4 | 192 |
|---|---|---|---|---|---|---|
| $D$ | 6 | 6 | 11 | 12 | 22 | 24 |
| $f_{sd}$ (Hz) | 7350 | 8000 | 8018,2 | 8000 | 8018,2 | 8000 |
| $W$ / passo (campioni) | 110 / 37 | 120 / 40 | 120 / 40 | 120 / 40 | 120 / 40 | 120 / 40 |
| $\tau_{min}$ – $\tau_{max}$ | 7–134 | 8–145 | 8–146 | 8–145 | 8–146 | 8–145 |

Con il frame $x_0\ldots x_{W+\tau_{max}}$ (dal più vecchio):

$$
d(\tau)=\sum_{j=0}^{W-1}(x_j-x_{j+\tau})^2,\qquad d'(0)=1,\qquad d'(\tau)=\frac{d(\tau)\,\tau}{\sum_{u=1}^{\tau}d(u)}
$$

($d'=1$ se la somma è nulla). $\tau^*$ è il primo $\tau\in[\tau_{min},\tau_{max})$ con $d'(\tau)<0{,}15$,
seguito verso il basso finché $d'(\tau+1)<d'(\tau)$ e $\tau+1<\tau_{max}$; se non esiste, il minimo
globale di $d'$ su $[\tau_{min},\tau_{max})$. Se $\tau_{min}<\tau^*<\tau_{max}-1$ e
$\mathrm{den}=d'(\tau^*-1)-2d'(\tau^*)+d'(\tau^*+1)>10^{-12}$, la correzione parabolica è
$\epsilon=\operatorname{clamp}\big((d'(\tau^*-1)-d'(\tau^*+1))/(2\,\mathrm{den}),-\tfrac12,\tfrac12\big)$.
Uscite, mantenute tra un'analisi e l'altra:

$$
\text{periodicity}=\operatorname{clamp}\big(1-d'(\tau^*),0,1\big),\qquad f_0=\frac{f_{sd}}{\tau^*+\epsilon}
$$

Se l'energia della finestra è sotto $10^{-12}\,W$ la periodicità vale 0 e $f_0$ non cambia. Test: un
tono armonico a 150 Hz dà periodicità > 0,85 e $f_0$ entro 3 Hz; il rumore bianco < 0,5.

**Onset** (`onsetDb`). A ogni campione $E_{hf}=\sum_{hf}P_b$ alimenta due filtri a un polo a $f_s$,
$E_{fast}$ ($\tau$ = 1 ms) ed $E_{slow}$ ($\tau$ = 20 ms); al passo di controllo

$$
\text{onset}=\max\big(0,\;L_P(E_{fast})-L_P(E_{slow})\big).
$$

Come idea è affine al rate of rise in banda alta che il report indica per riconoscere i burst
(Weigelt et al. 1990); l'accostamento è di questo documento, non del codice.

**Livello della voce** (`voiceDb`). Se $\text{periodicity}>0{,}6$ e $L>L_{floor}+10$ dB (con il
minimo della banda alta del passo precedente): al primo frame sonoro $V=L$, poi
$V\leftarrow L+a_v(V-L)$ con $a_v=a(1\ \text{s},f_c)$. È una media in dB dei soli frame sonori, con
$\tau$ = 1 s di tempo sonoro. Il riferimento è $V_{ref}=V$ se esiste, altrimenti $L$, e
$\texttt{relHfDb}=L_{hf}-V_{ref}$.

**Minimo della banda alta** (`hfFloorDb`, `MinStatistics`, principio delle statistiche minime citato
nel commento del codice). $L_{hf}$ entra alla frequenza di controllo in 32 sottofinestre di
$\max(1,\operatorname{round}(4/32\cdot f_c))$ passi (125 ms); il valore è il minimo tra i minimi delle
ultime 32 sottofinestre complete e quello della sottofinestra in corso, quindi copre da 4 a 4,125 s;
−120 dB finché non c'è un valore. $\texttt{snrHfDb}=L_{hf}-L_{floor}$.

**Corse a banda alta dominante** (`runMs`, `preRunDb`). Una storia di $L$ alla frequenza di controllo
lunga $H_l=\min(1024,\operatorname{round}(0{,}064/\Delta t)+1)$ (257 a 48 kHz). Un frame è dominante se
$R_{hf}>-6$ dB e $\texttt{snrHfDb}>8$ dB.

- All'inizio di una corsa: $\text{run}=0$ e
  $\text{preRun}=\max_{k_1\le k\le k_2}L[m-k]-V_{ref}$, con $k_1=\max(1,\operatorname{round}(0{,}005/\Delta t))$
  e $k_2=\min(H_l-1,\operatorname{round}(0{,}05/\Delta t))$, cioè il massimo da 50 a 5 ms prima.
- A ogni frame dominante: $\text{run}\mathrel{+}=\Delta t_{ms}$ e la pausa torna a 0.
- A ogni frame non dominante durante una corsa: la pausa cresce di $\Delta t_{ms}$; oltre 4 ms la corsa
  finisce e $\text{run}=0$. In una pausa fino a 4 ms `runMs` resta fermo.

### 3.4 Trasformazione d'ingresso del classificatore

`classifierInput()` (`SibilanceClassifier.h`) produce il vettore $x\in\mathbb R^{28}$: 16 descrittori
istantanei e 12 medie brevi. La replica Python è `Research/Python/zd/features.py`, con gli stessi nomi
(`FEATURE_NAMES`).

| $i$ | Nome | Trasformazione |
|---|---|---|
| 1 | `hf_ratio` | $\operatorname{clamp}(R_{hf},-60,40)$ |
| 2 | `centroid_khz` | $\mu/1000$ |
| 3 | `spread_khz` | $\sigma/1000$ |
| 4 | `skewness` | $\operatorname{clamp}(\text{skew},-6,6)$ |
| 5 | `asinh_kurtosis` | $\operatorname{asinh}(\operatorname{clamp}(\text{kurt},-10,200))$ |
| 6 | `flatness` | $F$ |
| 7 | `peak_khz` | $f_{peak}/1000$ |
| 8 | `contrast` | $\operatorname{clamp}(C,-10,80)$ |
| 9 | `s_ratio` | $\operatorname{clamp}(R_s,-40,40)$ |
| 10 | `log_zcr` | $\log_{10}(1+\max(z,0))$ |
| 11 | `periodicity` | periodicità |
| 12 | `onset` | $\operatorname{clamp}(\text{onset},0,30)$ |
| 13 | `rel_hf` | $\operatorname{clamp}(\texttt{relHfDb},-60,20)$ |
| 14 | `snr_hf` | $\operatorname{clamp}(\texttt{snrHfDb},0,60)$ |
| 15 | `run_100ms` | $\min(\text{run},200)/100$ |
| 16 | `pre_run` | $\operatorname{clamp}(\text{preRun},-60,20)$ |
| 17–22 | `<nome>_8` | media a un polo, $\tau$ = 8 ms, di $x_1$, $x_8$, $x_{11}$, $x_{13}$, $x_6$, $x_{10}$ |
| 23–28 | `<nome>_30` | la stessa media con $\tau$ = 30 ms |

Le medie (`average8ms`, `average30ms`) sono aggiornate al passo di controllo,
$m\leftarrow x+a\,(m-x)$ con $a=a(\tau,f_c)$, partono da 0 e non aggiungono latenza. Danno al
classificatore una memoria di ciò che è appena passato: un burst dopo una chiusura e una /s/ dopo una
vocale hanno lo stesso spettro istantaneo ma un passato diverso.

## 4. ZSCE: classificazione

### 4.1 Modello appreso

$$
z_i=\frac{x_i-\bar x_i}{s_i},\qquad
h_j=\tanh\Big(a_j+\sum_{i=1}^{28}U_{j,i}\,z_i\Big),\ j=1\ldots16,\qquad
\ell_k=b_k+\sum_{i=1}^{28}W_{k,i}\,z_i+\sum_{j=1}^{16}V_{k,j}\,h_j,\qquad
P_k=\frac{e^{\ell_k-\max_j\ell_j}}{\sum_{j}e^{\ell_j-\max_j\ell_j}}
$$

con $\bar x$, $s$, $U$, $a$, $V$, $W$, $b$ = `kMean`, `kScale`, `kHiddenWeights`, `kHiddenBias`,
`kOutputWeights`, `kWeights`, `kBias` di `ClassifierModel.h` (734 coefficienti oltre alla
standardizzazione); classi nell'ordine sibilant, nonsibilant, vowel (la classe sonora), plosive,
breath, silence. Con $V=0$ si ritrova la regressione logistica di v0.1.0.

Procedura (`Research/Python/fit_classifier.py`; motivazioni nella
[decisione 0007](../decisions/0007-real-speech-training.md)):

- tutto il materiale passa dal motore di produzione (`zygote_render`, Range 0, altri parametri
  predefiniti), con una riga di telemetria ogni 4 ms:
  - voci reali PTDB-TUG, 14 parlanti, etichette di fono automatiche (`align_ptdb.py`), 60 % dei flussi
    in catene di ripresa casuali e 60 % ricampionati di 0,88–1,14: peso 55 %;
  - corpus sintetico, semi 1000–1191: peso 30 %;
  - canto di sole vocali VocalSet, 14 cantanti, tutto della classe sonora: peso 15 %;
- escluse le righe a meno di 5 ms (3 ms nel sintetico) da un cambio di etichetta e quelle senza una
  classe chiara (/tr dr/, chiusure sonore, limiti dei rumori nelle pause);
- standardizzazione con media e deviazione standard del train ($+10^{-9}$);
- entropia incrociata con pesi di classe $\sqrt{n/(K\,n_k)}$ e penalità L2 $=10^{-4}$ su $U$, $V$, $W$,
  minimizzata con L-BFGS-B (220 iterazioni) da una partenza casuale con seme fisso.

Risultati della classe sibilante a soglia 0,5 (`Research/Reports/classifier_fit.md`):

| Prova, mai vista in addestramento | Precision | Recall | F1 | F1 di v0.1.0 |
|---|---|---|---|---|
| 6 parlanti reali, come registrati | 0,952 | 0,834 | 0,889 | 0,688 |
| gli stessi, in catene di ripresa casuali | 0,922 | 0,884 | 0,903 | 0,752 |
| sintetico, semi 50000–50071 | 0,995 | 0,960 | 0,977 | 0,976 |

Il modello è adattato a 48 kHz. A frequenze diverse le bande alte hanno una forma diversa (la
pre-distorsione è esatta solo al centro), quindi i descrittori non sono identici: sulle stesse voci
reali ricampionate F1 vale 0,904 a 44,1 kHz, 0,894 a 48, 0,877 a 96 e 0,872 a 192 kHz. Test: le
probabilità del C++ coincidono con quelle calcolate in Python su descrittori casuali
(`ClassifierTests`, tolleranza $10^{-4}$).

### 4.2 Regole

Con le confidenze

$$
\begin{aligned}
v&=S(\text{periodicity};0{,}5,0{,}8), & h_p&=S(\texttt{snrHfDb};6,15), & h_d&=S(R_{hf};-6,6),\\
\iota&=S(\texttt{relHfDb};-28,-20), & \kappa&=S(C;14,20), & u&=S(\text{run};10,25),\\
o&=S(\text{onset};6,14), & q&=S(-\texttt{relHfDb};16,26), & \ell_c&=1-S(\mu;2500,4000),
\end{aligned}
$$

i punteggi sono

$$
\begin{aligned}
s_{sib}&=h_p\,h_d\,\iota\,\kappa\,(0{,}35+0{,}65u), & s_{nonsib}&=h_p\,h_d\,(1-\iota\kappa)(0{,}35+0{,}65u),\\
s_{plos}&=h_p\,o\,(1-u)(0{,}5+0{,}5h_d), & s_{breath}&=h_p\,(1-v)\,q\,\ell_c\,(1-h_d\kappa),\\
s_{voiced}&=v\,(1-h_d)+0{,}25\,v, & s_{sil}&=1-h_p\,(1-0{,}5v)-0{,}5v,
\end{aligned}
$$

e $P_k=\max(s_k,10^{-4})/\sum_j\max(s_j,10^{-4})$. Gli indici sono quelli di
`docs/research/phonetic_acoustic_analysis.md`: sibilanti più forti delle fricative non sibilanti
rispetto alla vocale (circa −10 contro −17/−18 dB, Jongman et al.) e picco spettrale compatto
(indice di sibilanza 20–45 dB nelle sibilanti adulte, Koenig et al. 2013). Le due soglie $\iota$ e
$\kappa$ sono calibrate sul corpus sintetico (ricerca a griglia sull'F1 sibilante, script
`fit_classifier.py` del tag v0.1.0), perché i valori della letteratura sono misurati su spettri FFT e non si
trasferiscono alla misura a terzi d'ottava; con queste soglie le regole hanno F1 0,888 sul test
sintetico e 0,699 sulle voci reali di prova (`classifier_fit.md`). La durata dei burst (circa 20 ms, intervallo di $u$) e il livello dei
respiri (intervallo di $q$) sono valori di progetto: la letteratura raccolta per il progetto non li
fornisce. Con `kTrained = true` le regole non vengono usate (`classify()` in modo Auto).

### 4.3 Sensitivity e Spectral Selectivity

In `ZydaProcessor::controlStep()`, con $s$ = Sensitivity/100 e $\sigma$ = Spectral Selectivity/100:

$$
\beta=4(s-0{,}5),\qquad P_{sib}\leftarrow P_{sib}\,e^{\beta},\qquad P_k\leftarrow\frac{P_k}{\sum_jP_j}
$$

Per il modello appreso equivale a sommare $\beta\in[-2,2]$ al logit sibilante. Poi

$$
\hat P_{sib}=\operatorname{clamp}_{[0,1]}\Big(P_{sib}\big(1-\sigma\,(1-S(C;10,22))\big)+\max(0,\,0{,}5-\sigma)\,P_{nonsib}\Big)
$$

alimenta ZTPE al posto di $P_{sib}$; ZCFM e ZDCE ricevono le $P_k$ dopo Sensitivity. L'intervallo
$S(C;10,22)$ è diverso da quello delle regole, $S(C;14,20)$.

## 5. ZTPE: eventi

`EventTracker::update()`, a ogni passo di controllo, con $a_p=a(0{,}002,f_c)$, $a_\sigma=a(0{,}003,f_c)$,
$a_f=a(0{,}005,f_c)$:

$$
\tilde P[m]=\hat P_{sib}[m]+a_p\big(\tilde P[m-1]-\hat P_{sib}[m]\big)
$$

$$
\lambda[m]=\frac{L_{hf}[m]-L_{hf}[m-1]}{\Delta t_{ms}},\qquad
\sigma_L[m]=\lambda[m]+a_\sigma\big(\sigma_L[m-1]-\lambda[m]\big)\quad\text{(dB/ms)}
$$

Macchina a stati:

1. evento non attivo e $\tilde P>\theta_{on}$: diventa attivo; età, tempo sotto soglia e tempo di
   salita a 0; massimo $L_{pk}=L_{hf}$; accumulatori del picco a 0; si memorizza l'onset iniziale
   $o_0=\texttt{onsetDb}$;
2. evento attivo: età $\mathrel{+}=\Delta t_{ms}$; se $L_{hf}>L_{pk}$ allora $L_{pk}=L_{hf}$ e
   salita = età; tempo sotto soglia $=(\tilde P<\theta_{off})\,?\,(\text{sotto}+\Delta t_{ms}):0$;
   se supera la persistenza $T_p$ l'evento finisce;
3. se l'evento è (ancora) attivo e $\hat P_{sib}>0{,}4$: $w\mathrel{+}=\hat P_{sib}$,
   $w_f\mathrel{+}=\hat P_{sib}f_{peak}$ e $f_{ev}\leftarrow f_{peak}+a_f(f_{ev}-f_{peak})$; poi la
   fase.

Fasi (in ordine di priorità): `Onset` se età < 5 ms; `Transition` se periodicità > 0,5 e
$\sigma_L<-0{,}05$; `Buildup` se $\sigma_L>0{,}15$; `Decay` se $\sigma_L<-0{,}15$; `Peak` se
$L_{hf}>L_{pk}-1{,}5$ dB; altrimenti `Sustain`.

Confidenza, che ZLPE applica alle richieste di livello di ZDCE (§9):

$$
\mathrm{conf}=\operatorname{clamp}_{[0,1]}\Big(\tilde P\cdot\big[\text{attivo}\ ?\ \max\big(c_0+(1-c_0)\,S(\text{età};0,d_{min}),\ E\big)\ :\ c_0\big]\Big),
\qquad c_0=\operatorname{clamp}(0{,}6-0{,}5\,t_s,\;0{,}05,\;0{,}6)
$$

$$
E=S(\tilde P;0{,}55;0{,}75)\,\big(1-S(\hat P_{plos};0{,}05;0{,}15)\big)
$$

$E$ (dalla 0.4.0) è la prova netta: una sibilante si distingue da uno scoppio già nei primi millisecondi
(voci reali: $\hat P_{sib}$ 0,87 e $\hat P_{plos}$ 0,05 contro 0,69 e 0,24 delle /t/), quindi non aspetta
la rampa di durata, che resta per i suoni ambigui ([decisione 0012](../decisions/0012-clear-evidence.md)).

Riassunto a fine evento: durata $=\max(0,\text{età}-\text{sotto})$; picco $=w_f/w$ (oppure $f_{ev}$
se $w=0$); livello di picco $=L_{pk}-V$ se $V>-119$ dB, altrimenti 0; salita; `burstLike` se
durata $<d_{min}$ e $o_0>8$ dB. All'avvio $f_{ev}$ vale 6000 Hz.

Parametri da `applyConfig()`:

$$
\theta_{on}=\operatorname{clamp}\big(0{,}2+0{,}6\,c+\Delta_{mode},\,0{,}1,\,0{,}9\big),\quad \theta_{off}=0{,}6\,\theta_{on},\quad
d_{min}=\max(1,\ ED\cdot k_d^{mode}k_d^{prof}),\quad T_p=\max(0,\ PE\cdot k_p^{mode}k_p^{prof})
$$

con $c$ = Confidence Threshold/100, $ED$ = Event Duration (ms), $PE$ = Event Persistence (ms), $t_s$ =
Transient Sensitivity/100 e i fattori di modalità e profilo di
[`zyda_architecture.md` §5.6 e §7](../architecture/zyda_architecture.md#7-le-10-modalità).

## 6. ZDCE e ZIG: richieste per regione

### 6.1 Intervallo di frequenza, regioni, riferimento

Limiti di frequenza da `applyConfig()`, con $f_{low}$, $f_{high}$ i controlli Frequency Low e High:

$$
f_{lo}=\operatorname{clamp}(\min(f_{low},0{,}8f_{high}),1000,12000),\quad
f_{hi}=\operatorname{clamp}(\max(f_{high},1{,}25f_{lo}),2000,20000),\quad
\hat f_{sp}=\operatorname{clamp}\big(f_{split},\,1{,}1f_{lo},\,\max(1{,}1f_{lo},0{,}8f_{hi})\big)
$$

con $f_{split}$ la frequenza di split adattiva del profilo (§5.6 dell'architettura); `safeSplit()`
impedisce che i limiti si invertano quando l'intervallo di frequenza è stretto. $\hat f_{sp}$ separa
le regioni e decide anche i centri dei tagli (§8.1). Bande delle regioni (`configureBands()`):

$$
b_{sh}=\mathcal B(0{,}89f_{lo}),\quad b_s=\max\big(b_{sh}+1,\mathcal B(0{,}95\hat f_{sp})\big),\quad
b_e=\max\big(b_s+1,\min(n_b,\mathcal B(1{,}12f_{hi}))\big)
$$

$$
P_{SH}=\sum_{b_{sh}\le b<b_s}P_b,\qquad P_S=\sum_{b_s\le b<b_e}P_b
$$

Riferimento di voce $V=\texttt{voiceDb}$ se $>-119$ dB, altrimenti $L$ (`voiceReference()`, lo
stesso ripiego dei descrittori); per i canali collegati è il massimo tra i due canali (§10). Livelli:

$$
\rho_s=L_P(P_S)-V,\quad \rho_{sh}=L_P(P_{SH})-V,\qquad
\ell_s=L_P(P_S)-r,\quad \ell_{sh}=L_P(P_{SH})-r,\qquad r=\begin{cases}V&\text{soglia relativa}\\0&\text{assoluta}\end{cases}
$$

Con soglia assoluta il livello è in dB della potenza media quadratica: una sinusoide a 0 dBFS nella
regione legge $10\log_{10}(1/2)=-3{,}01$ dB.

### 6.2 Curva statica

Forma a ginocchio morbido di Giannoulis, Massberg & Reiss (2012), in riduzione, con $o$ = livello −
soglia:

$$
\mathrm{GR}(o;R,K)=\begin{cases}0 & 2o<-K\\[2pt] \Big(1-\dfrac1R\Big)\dfrac{(o+K/2)^2}{2K} & \lvert2o\rvert\le K\\[8pt] \Big(1-\dfrac1R\Big)\,o & 2o>K\end{cases}
$$

($R$ limitato a ≥ 1; con $K=0$ il ginocchio è duro). È la stessa curva della formula del gain
computer riportata nel report, $y=x+(1/R-1)(x-T+W/2)^2/(2W)$, scritta come $x-y$. È continua con la
derivata: a $o=\pm K/2$ valori e pendenze coincidono (0 e $1-1/R$). Test (`EngineTests.cpp`):
$\mathrm{GR}(10;4,6)=7{,}5$, monotona e continua nel ginocchio, nulla con $R=1$.

### 6.3 Dalle soglie alle richieste

$$
t_s=T-4\varphi,\qquad t_{sh}=T+4\varphi,\qquad \mathrm{GR}_s=\mathrm{GR}(\ell_s-t_s),\qquad \mathrm{GR}_{sh}=\mathrm{GR}(\ell_{sh}-t_{sh})
$$

con $T$ = Threshold + offset della modalità + offset del profilo e $\varphi$ = Detection Focus/100.

$$
\sigma_v=S\big((L_{hf}-V)-\rho_{typ};\,0,\,6\big),\qquad \alpha=1-AR\,(1-\sigma_v),\qquad \mathrm{GR}_{s,sh}\leftarrow\alpha\,\mathrm{GR}_{s,sh}
$$

con $L_{hf}-V$ il livello di tutta la banda alta rispetto alla voce, $\rho_{typ}$ il livello tipico
del profilo (mediana del massimo di $L_{hf}-V$ negli eventi: la stessa misura) e $AR$ l'Adaptive
Reduction effettiva. La severità vale 0 alla sibilante tipica e sotto, 1 a 6 dB sopra.

$$
\Delta=L_P(P_s)-L_P(P_{sh}),\qquad
E_s=\mathrm{GR}_s\cdot\big(0{,}25+0{,}75\,S(\Delta;-12,-3)\big),\qquad
E_{sh}=\mathrm{GR}_{sh}\cdot\big(0{,}25+0{,}75\,S(-\Delta;-12,-3)\big)
$$

con $P_s$ e $P_{sh}$ le potenze delle due regioni (§6.1): conta quanta energia della sibilante sta in
ciascuna, non dove cade il suo massimo. Test: con un rumore largo, la cui energia sta per metà in ogni
regione, le richieste sono piene e non cambiano se il picco passa da 3,9 a 6,5 kHz; con un rumore
stretto a 7 kHz la regione /sh/ scende a un quarto.

I baricentri d'energia delle regioni, usati per centrare i tagli (§8), sono

$$
f_{c,r}=2^{\,\sum_{b\in r}P_b\log_2 f_b\,/\,\sum_{b\in r}P_b},\qquad r\in\{s,sh\}
$$

levigati con $\tau$ = 5 ms solo quando $P_{sib}>0{,}4$. $E_s$ ed $E_{sh}$ sono richieste di livello: quanto ridurre se il frame è sibilante. La confidenza
dell'evento non entra qui: la applica ZLPE (§9).

### 6.4 Guardia, luminosità, Range

$$
G^*_s=\mathrm{ZIG}\big(E_s,\ \rho_s-N,\ C,\ \lambda\big),\qquad G^*_{sh}=\mathrm{ZIG}\big(E_{sh},\ \rho_{sh}-N,\ C,\ \lambda\big)
$$

con $N$ = Natural Sibilance + offset della modalità (−200 dB se la modalità disattiva il pavimento
naturale) e ZIG il minimo in forma chiusa:

$$
\Lambda=\lambda_fC_{fric}+\lambda_tC_{trans}+\lambda_hC_{harm},\qquad
G^*=\begin{cases}\dfrac{E}{1+\Lambda} & \dfrac{E}{1+\Lambda}\le E_{nat}\\[8pt]\dfrac{E+\lambda_sE_{nat}}{1+\lambda_s+\Lambda} & \text{altrimenti}\end{cases}
$$

con $E=\max(0,\cdot)$, $E_{nat}=\max(0,\cdot)$ e $G^*$ limitato a $[0,E]$; derivazione, proprietà e
pesi in [`consonant_preservation.md` §3–§4](../architecture/consonant_preservation.md#3-zig-funzione-di-costo-e-minimo-in-forma-chiusa).

$$
\gamma=1-B\,P_{voiced}(1-P_{sib}),\qquad D_s=\min(\gamma\,G^*_s,\ \text{Range}),\qquad D_{sh}=\min(\gamma\,G^*_{sh},\ \text{Range})
$$

con $B$ = Vocal Brightness effettiva e Range già limitato da `rangeLimitDb`.

### 6.5 Stadio 2 e banda larga

Se lo stadio 2 è attivo (controllo o `forceStage2`), con $\Delta_2$ = Stage 2 Threshold, $R_2$ = Stage
2 Range e Max = Maximum Reduction effettivo:

$$
(\ell_r,\rho_r,D_r,t_r)=\begin{cases}(\ell_s,\rho_s,D_s,t_s) & f_{ev}\ge\hat f_{sp}\\ (\ell_{sh},\rho_{sh},D_{sh},t_{sh}) & \text{altrimenti}\end{cases},\qquad
o_2=(\ell_r-D_r)-(t_r+\Delta_2),\qquad
E_2=\mathrm{GR}(o_2;8,3)\cdot\gamma
$$

$$
G^*_2=\mathrm{ZIG}\big(E_2,\ (\rho_r-D_r)-N,\ C,\ \lambda\big),\qquad
D_2=\operatorname{clamp}\big(\min(G^*_2,\ \text{Max}-\max(D_s,D_{sh})),\ 0,\ R_2\big)
$$

con $f_{ev}$ il picco dell'evento di ZTPE (fuori dagli eventi resta l'ultimo valore). Lo stadio 2 lavora
sulla regione che contiene il picco, dove si trova il suo taglio: curva fissa (ratio 8, knee 3 dB, scelta di progetto) sul
livello che resta dopo lo stadio 1, fattore di Vocal Brightness prima della guardia, poi ZIG con il
margine naturale di ciò che resta. La richiesta a banda larga è
$D_{bb}=\min(\max(D_s,D_{sh}),\text{Range})$.

### 6.6 Combinazione tra canali e limiti

Per ogni lane (§10) le richieste diventano $d_{lane}=\ell\max(d,d')+(1-\ell)\,d$; poi
$D_s$, $D_{sh}$, $D_2$ e le due richieste prima della guardia ($E_s$, $E_{sh}$) sono limitate a
$-20\log_{10}g_{floor}=\lvert\text{Gain Floor}\rvert$ dB, e $D_{bb}$ a Max. La confidenza della lane è
$c_{lane}=\max(\mathrm{conf}_{proprio},\,\ell\cdot\mathrm{conf}_{altro})$ e vale per tutti i suoi
shaper.

## 7. ZSSE metodi B + C: STFT

Usata solo in High Quality e Ultra, con Processing effettivo Spectral o Hybrid oppure Phase = Linear
([`zyda_architecture.md` §4.8](../architecture/zyda_architecture.md#48-zsse-applicazione-al-segnale)).
$N=512k$ (High Quality) o $1024k$ (Ultra), $k\in\{1,2,4\}$ secondo $f_s$ (§6 dell'architettura).

### 7.1 Analisi, sintesi, ricostruzione e latenza

Finestra radice di Hann periodica, uguale in analisi e sintesi, e passo $R=N/4$:

$$
w[i]=\sqrt{\tfrac12\big(1-\cos(2\pi i/N)\big)},\qquad 0\le i<N
$$

Al tempo $n$ con $(n+1)\bmod R=0$ il frame contiene gli ultimi $N$ campioni d'ingresso, dal più
vecchio: $u[i]=x_{in}[n-N+1+i]$. Poi

$$
X_k=\sum_{i=0}^{N-1}w[i]\,u[i]\,e^{-j2\pi ki/N},\qquad Y_k=G_k\,X_k\ \ (0\le k\le N/2),\qquad
Y_{N-k}=\overline{Y_k}\ \ (1\le k<N/2)
$$

e l'antitrasformata viene sommata, finestrata, nell'accumulatore:

$$
\mathrm{acc}[n-N+1+i]\mathrel{+}=\tfrac12\,w[i]\,\operatorname{Re}\big(\mathrm{IFFT}(Y)[i]\big)
$$

La FFT è radix-2 a decimazione nel tempo, con twiddle precalcolati; l'inversa divide per $N$. La
simmetria hermitiana imposta dopo i guadagni rende reale l'antitrasformata.

- **COLA.** Il prodotto delle due finestre è la Hann periodica, la cui somma con sovrapposizione del
  75 % vale esattamente 2: $\sum_m w^2[i-mR]=2$ per ogni $i$. Il fattore $\tfrac12$ normalizza, quindi
  con $G_k=1$ l'uscita è l'ingresso.
- **NOLA.** $\sum_m w^2[i-mR]=2\ne0$ ovunque: la STFT è invertibile.
- **Latenza.** Al tempo $n$ si legge e si azzera $\mathrm{acc}[n-N]$: il ritardo è esattamente $N$
  campioni, uno in più del minimo $N-1$ (il campione $n-N+1$ è già completo al tempo $n$). Test
  (`EngineTests.cpp`): con $N$ = 512, 1024, 2048 e maschera neutra l'errore di ricostruzione è sotto
  −200 dB.

Nel motore l'ingresso della STFT è $x$ ritardato del pre-ritardo
$e=\max(N/2,L)-N/2$, e la latenza totale è $e+N$
([`lookahead_engine.md` §6](../architecture/lookahead_engine.md#6-modalità-spettrali)).

### 7.2 Mappa armonica

Con $M_k=L_P(\lvert X_k\rvert^2+10^{-30})$ e $K=N/2+1$ bin, per $2\le k\le K-3$:

1. $k$ è un massimo locale stretto su $k\pm1$ e $k\pm2$;
2. prominenza rispetto alla media in dB su $[\max(0,k-6),\min(K-1,k+6)]$ (13 bin, $k$ compreso):
   $h=S(M_k-\bar M_k;8,14)$; se $h>0$ il picco viene segnato nel frame corrente;
3. se nel frame precedente c'era un picco segnato in $k-1$, $k$ o $k+1$: $H_j=\max(H_j,h)$ per
   $j=k-1,k,k+1$.

Motivazione nel commento del codice: le armoniche persistono da un frame all'altro, i picchi del
rumore raramente. Per un rumore con modulo di Rayleigh la potenza è esponenziale e
$\Pr[P>7{,}94\,x]=e^{-7{,}94\,x/\bar P}$ ($+9$ dB sopra il riferimento $x$): circa 0,4 % sopra la
mediana ($x=\bar P\ln2$) e circa 1,2 % sopra la media in dB usata dal codice ($x=\bar Pe^{-\gamma_E}$,
con $\gamma_E$ costante di Eulero; il commento indica "circa 1 %"). Con il 75 % di sovrapposizione due
frame consecutivi condividono tre quarti dei campioni, quindi la persistenza di un picco di rumore non
è un evento indipendente: il commento stesso la definisce un'euristica.

### 7.3 Maschere di regione e guadagno per bin

Ogni banda $r$ della maschera (`SpectralEngine::Band`) ha un guadagno $g_r$, una frequenza $f_r$
(centro, o bordo per lo scaffale), una larghezza $W_r$ in ottave e una forma. Con
$f_k=\max(1,\,kf_s/N)$ il peso della banda sul bin $k$ è:

- **Bell**, finestra a coseno rialzato in $\log_2 f$ di larghezza piena $W_r$:
  $d=\lvert\log_2(f_k/f_r)\rvert/\max(W_r/2,10^{-3})$ e $w_r=\tfrac12(1+\cos\pi d)$ per $d<1$, altrimenti 0;
- **Flat**: $w_r=1$ su tutti i bin, cioè un guadagno a banda larga esatto;
- **HighShelf**, salita a coseno rialzato centrata sul bordo $f_r$:
  $t=\log_2(f_k/f_r)/\max(W_r,10^{-3})+\tfrac12$ e $w_r=0$ per $t\le0$, $1$ per $t\ge1$,
  $\tfrac12(1-\cos\pi t)$ in mezzo.

In tutti i casi

$$
m_r(k)=1-(1-g_r)\,w_r(k)
$$

$$
G_k=\max\Big(\prod_r m_r(k),\ g_{floor}\Big),\qquad G_k\leftarrow G_k+(1-G_k)\,p_h\,H_k
$$

con $g_{floor}=10^{\text{Gain Floor}/20}$ (Gain Floor limitato a [−60, −3] dB) e
$p_h=\tfrac{\text{Harmonic Preservation}}{100}\,S(\text{periodicity};0{,}6,0{,}85)$, con la periodicità
allineata al centro del frame: sui picchi armonici persistenti il guadagno risale verso 1, anche
sopra il pavimento, ma solo finché la voce è sonora. Una /s/ sorda non ha armoniche: i suoi picchi
stabili sono fischi e risonanze, cioè proprio ciò che va ridotto (in v0.1.0 la protezione li
risparmiava, e sulle voci reali High Quality riduceva fino a 0,85 dB in meno). Test: una banda $\{0{,}25;\ 8\ \text{kHz};\ 1\ \text{ottava}\}$ attenua una sinusoide a
8 kHz di 12 ± 1 dB e lascia invariate entro 0,1 dB quelle a 1 e 20 kHz.

### 7.4 Maschere per topologia

`processLane()` compone la maschera a ogni campione e la STFT la legge quando un frame è dovuto. Con
$GR_{s}$, $GR_{sh}$, $GR_2$, $GR_{bb}$ le riduzioni modellate e moltiplicate per il gate dei transienti,
$f_{ev}$ il picco dell'evento allineato, $Q_s=\operatorname{clamp}(\texttt{cutQ}\cdot2^{1-2c},0{,}3,8)$
e $\mathrm{BW}(Q)=2\operatorname{asinh}\big(1/(2Q)\big)/\ln2$ ottave:

| Topologia | Bande $\{g_r;\ f_r;\ W_r;\ \text{forma}\}$ |
|---|---|
| Wide Band | $\{10^{-\min(GR_{bb}+GR_2,\ \text{Max})/20};\ \cdot;\ \cdot;\ \text{Flat}\}$, con $p_h=0$ |
| Split Band | $\{10^{-\min(\max(GR_s,GR_{sh})+GR_2,\ \text{Max})/20};\ f_x;\ 0{,}5;\ \text{HighShelf}\}$, $f_x=\max(f_{lo},\min(f_{ev},f_{typ,s})\,2^{-o})$ |
| Multiband, Spectral, Hybrid | $\{10^{-\max(0,GR_s-a)/20};\ c_s;\ 2\,\mathrm{BW}(Q_s);\ \text{Bell}\}$, $\{10^{-\max(0,GR_{sh}-a)/20};\ c_{sh};\ 2\,\mathrm{BW}(0{,}8Q_s);\ \text{Bell}\}$, $\{10^{-GR_2/20};\ \operatorname{clamp}(f_{ev},f_{lo},f_{hi});\ 0{,}6;\ \text{Bell}\}$ e, se $a>0$, $\{10^{-a/20};\ \cdot;\ \cdot;\ \text{Flat}\}$ |

con $o=0{,}6+0{,}8c$, $c_s$ e $c_{sh}$ i centri del §8.1 e l'assist
$a=\text{BA}\cdot S(\sigma_A;0{,}6,1)\cdot\max(GR_s,GR_{sh})$ solo per Hybrid ($\sigma_A$ severità
allineata). Con larghezza piena $2\,\mathrm{BW}(Q)$ la finestra Bell vale 1/2 a $\pm\mathrm{BW}/2$
ottave dal centro, cioè ai punti in cui un passa-banda del 2° ordine con la stessa $Q$ è a −3 dB. Wide
e Split sono limitati a Maximum Reduction come nel percorso IIR.

Lo scaffale della STFT vale 1 (nessuna riduzione) sotto $f_x\,2^{-1/4}$, il guadagno pieno sopra
$f_x\,2^{1/4}$ e, al bordo, il punto medio lineare $m=(1+g)/2$: per una richiesta di −6 dB −2,5 dB a
$f_x$. La transizione è più stretta di quella dello scaffale IIR del §8.2, che a $f_x$ dà metà dei dB
e ha una transizione di circa due ottave.

### 7.5 Guadagni reali e fase

I $G_k$ sono reali e non negativi, e lo spettro modificato resta hermitiano: in ogni frame il filtro
equivalente è a fase nulla, una convoluzione circolare con una risposta simmetrica. Il segnale
ricostruito non subisce quindi rotazioni di fase oltre al ritardo costante di $N$ campioni (ritardo di
gruppo costante, fase lineare). Due precisazioni: con guadagni che cambiano da un frame all'altro il
sistema non è tempo-invariante; e senza zero-padding una maschera che varia lungo i bin produce
aliasing temporale circolare dentro il frame, attenuato dalla finestra di sintesi. Il report di
ricerca raccomanda per questo di lisciare i guadagni in frequenza: le forme Bell, Flat e HighShelf
sono lisce, mentre la mappa armonica, larga tre bin e a gradino, non viene lisciata.

## 8. ZSSE metodo A: filtri IIR dinamici

### 8.1 Taglio dinamico

$$
y=x-(1-g)\,\mathrm{BP}_{norm}(x;f_c,Q),\qquad f_c\in[200,\,0{,}45f_s],\quad Q\in[0{,}2,\,12]
$$

Prototipo analogico, con $u=f/f_c-f_c/f$:

$$
H=1-(1-g)H_{BP}=\frac{g+jQu}{1+jQu},\qquad \lvert H\rvert^2=\frac{g^2+Q^2u^2}{1+Q^2u^2}
$$

- a $f_c$ $H_{BP}=1$ con fase nulla, quindi $H=g$: la profondità al centro è esattamente $g$, anche
  nel filtro digitale, pre-distorto proprio a $f_c$;
- $g\le\lvert H\rvert\le1$ ovunque: nessuna esaltazione;
- metà della profondità in dB ($\lvert H\rvert^2=g$) cade a $Qu=\pm\sqrt g$: a parità di $Q$, un
  taglio più profondo è più stretto.

Centri, aggiornati a ogni passo di controllo con $f_{ev}$ allineato e la frequenza di split limitata
$\hat f_{sp}$ (§6.1):

$$
c_r=\operatorname{clamp}\Big(f_{c,r}\Big(\frac{f'_r}{f_{c,r}}\Big)^{\nu},\ f_{lo},f_{hi}\Big),\qquad
\nu=S(Q_s;1{,}4,2{,}4),\qquad f'_r=\begin{cases}f_{ev} & f_{ev}\text{ nella regione }r\\ f_{c,r} & \text{altrimenti}\end{cases}
$$

con $Q_s=\operatorname{clamp}(\texttt{cutQ}\cdot2^{1-2c},0{,}3,8)$ per /s/, $0{,}8\,Q_s$ per /sh/ e
$Q=4$ a $\operatorname{clamp}(f_{ev},f_{lo},f_{hi})$ per lo stadio 2. Multiband e Hybrid applicano i
tagli in cascata:

$$
y=\mathrm{cut}_2\Big(\mathrm{cut}_{sh}\big(\mathrm{cut}_s(x_L;\,g_s);\,g_{sh}\big);\,g_2\Big)\cdot10^{-a/20},\qquad
g_s=10^{-\max(0,GR_s-a)/20},\ \ g_{sh}=10^{-\max(0,GR_{sh}-a)/20},\ \ g_2=10^{-GR_2/20}
$$

con $a=0$ fuori da Hybrid. I coefficienti cambiano al passo di controllo: la struttura TPT regge la
modulazione.

### 8.2 Split dinamico

Scaffale alto dinamico (`DynamicSplit`) su SVF trapezoidale, nella forma di shelving di Simper
indicata in `Svf.h` (`HighShelf`), con $Q=1/\sqrt2$. Con le ricorrenze del §2.2 calcolate con
$g'=\tan(\pi f_x/f_s)\,\sqrt A$:

$$
A=10^{\,\mathrm{dB}/40},\qquad k=\frac1Q=\sqrt2,\qquad
y=\underbrace{A^2}_{m_0}\,v_0+\underbrace{k\,(1-A)\,A}_{m_1}\,v_1+\underbrace{(1-A^2)}_{m_2}\,v_2
$$

($v_1$ = bp, $v_2$ = lp). Prototipo analogico, con $s$ normalizzata a $\omega_x$:

$$
H(s)=A\,\frac{A\,s^2+k\sqrt A\,s+1}{s^2+k\sqrt A\,s+A},\qquad H(0)=1,\quad H(\infty)=A^2=g,\quad \lvert H(j)\rvert=A
$$

cioè guadagno 1 sotto la frequenza di split, $g$ sopra e metà dei dB a $f_x$; con $Q=1/\sqrt2$ la
transizione è monotona e per dB < 0 non c'è esaltazione. Frequenza e guadagno:

$$
f_x=\max\big(f_{lo},\ \min(f_{ev},f_{typ,s})\cdot2^{-(0{,}6+0{,}8c)}\big)\in[500,\,0{,}45f_s],\qquad
\mathrm{dB}=20\log_{10}g,\quad g=10^{-\min(\max(GR_s,GR_{sh})+GR_2,\ \text{Max})/20}
$$

(dB = 0 se $g\ge1$; $g$ limitato in basso a $10^{-6}$). I coefficienti vengono ricalcolati quando i
dB cambiano di più di 0,01 dB o tornano esattamente a 0; la frequenza quando si sposta di più dello
0,2 %. Un calcolo con un porting Python del filtro (48 kHz, $f_x$ = 3250 Hz) dà, per −6 dB: −0,77 dB a
2 kHz, −3,00 dB a $f_x$, −5,11 dB a 5 kHz, −5,88 dB a 8 kHz, −6,00 dB a 16 kHz, mai sopra 0 dB. Test
`ZSSE: the dynamic split is a monotonic shelf: no boost anywhere`: con $g$ = 0,5 e 0,1 e sinusoidi da
500 a 16000 Hz la risposta non supera +0,05 dB e a 16 kHz resta entro 0,5 dB dalla profondità piena.

**Prima versione, scartata.** $y=x-(1-g)\,\mathrm{HP}_4(x;f_x)$, con $\mathrm{HP}_4$ la cascata di due
passa-alto SVF con $Q$ = 0,5411961 e 1,3065630 (coppie di poli del Butterworth del 4° ordine). Quel
passa-alto ha fase 180° alla frequenza di taglio, $H_{HP4}(f_x)=-1/\sqrt2$, quindi
$H(f_x)=1+(1-g)/\sqrt2>1$: +1,63, +2,62, +3,69, +4,28 dB per richieste di −3, −6, −12, −20 dB, con
massimi calcolati di +1,80, +2,90, +4,09, +4,74 dB a circa $1{,}11$–$1{,}14\,f_x$ (48 kHz,
$f_x$ = 3250 Hz) e, per −6 dB, solo −1,5 dB di attenuazione a 8 kHz. L'esaltazione è emersa durante
la documentazione del codice e la sottrazione è stata sostituita dallo scaffale.

### 8.3 Banda larga e ibrido

- Wide Band: $y=x_L\cdot10^{-\min(GR_{bb}+GR_2,\ \text{Max})/20}$.
- Hybrid (metodo E): come Multiband, con i tagli ridotti di $a$ e un guadagno a banda larga
  $10^{-a/20}$; al centro del taglio attivo la riduzione totale resta $GR$, altrove si aggiungono $a$
  dB su tutto lo spettro. $a=\text{BA}\cdot S(\sigma_A;0{,}6,1)\cdot\max(GR_s,GR_{sh})$ con BA = 0,5
  (Intelligent Hybrid), 0,6 (Aggressive Repair), 0 altrimenti: Natural Vocal e Singing, pur Hybrid,
  non hanno assist.

### 8.4 Trasparenza a guadagno unitario

Nel taglio, con $g=1$ il fattore $(1-g)$ è esattamente 0, il prodotto con la banda è $\pm0$ (la banda
è finita: ingressi sanificati, struttura TPT stabile) e $x-(\pm0)=x$ bit per bit. Nello split $g=1$ dà
0 dB, quindi $A=1$, $m_0=1$ e $m_1=m_2=0$: anche qui $y=x$ bit per bit, e i coefficienti tornano
esattamente a 0 dB quando la riduzione finisce. $10^{-0/20}$ è calcolato come $e^{0}=1$ esatto. Con
Range 0 tutte le richieste sono nulle, quindi i percorsi IIR sono ritardi bit-exact dell'ingresso.
Test: taglio (6 kHz, $Q$ = 1,5) e split (4 kHz) bit-exact su 5000 campioni casuali; profondità del
taglio al centro con $g$ = 0,5 pari a −6,02 dB entro 0,05 dB; ritardo bit-exact del processore
completo per Wide, Split, Multiband e Hybrid in Zero Latency, Low Latency e Balanced.

## 9. ZLPE: modellazione temporale

Equazioni per campione di ogni `GainShaper` (dettagli e conseguenze in
[`lookahead_engine.md`](../architecture/lookahead_engine.md)), con richiesta di livello $l\ge0$,
confidenza della lane $c\in[0,1]$, hold $H$, rampa $A$, lookahead $L$ e stato $s$:

$$
p[n]=\begin{cases}l[n-(L-A)]\cdot\displaystyle\max_{0\le i\le L-A}c[n-i] & L>0\\[8pt] l[n]\,c[n] & L=0\end{cases},\qquad
h[n]=\max_{0\le k\le H}p[n-k]
$$

$$
v[n]=\begin{cases}\dfrac{1}{A+1}\displaystyle\sum_{k=0}^{A}\ \max_{0\le q\le A}h[n-k-q] & L>0\\[10pt] h[n] & L=0\end{cases}
$$

$$
s\leftarrow\begin{cases}v & v>s,\ L>0\\ v+a_A(s-v) & v>s,\ L=0\\ v+a_R(s-v) & v<s\end{cases},\qquad
a_A=a(\tau_A,f_s),\quad a_R=e^{-1/(\tau_R\max(r_{rel},0{,}05)f_s)}
$$

e $s\leftarrow0$ quando $v=0$ e $s<10^{-6}$ dB. Nel fattore $r_{rel}$ entra, dalla 0.4.0,
$1-0{,}97\,S(\Delta_A;4,10)$ con $\Delta_A$ = dB della banda alta dell'audio in uscita sotto il massimo
dell'evento ([`zyda_architecture.md` §4.7](../architecture/zyda_architecture.md#47-zlpe-modellazione-temporale)).

Il livello del campione $n-(L-A)$ viene moltiplicato per la confidenza più alta dei $L-A$ campioni
successivi: per un evento con livello costante e confidenza crescente, al primo campione audio la
riduzione vale la frazione

$$
\phi(L,A)=c_0+\frac{1-c_0}{A+1}\sum_{k=0}^{A}S\!\Big(\frac{L-k}{f_s};0,d_{min}\Big)
$$

del valore a regime ($\tilde P$ costante), piena se $L-A\ge d_{min}$
([`lookahead_engine.md` §3](../architecture/lookahead_engine.md#3-anticipazione-dellevento-e-rampa-di-durata-di-ztpe)).
Fuori dagli eventi $c=\tilde P\,c_0>0$, quindi una piccola riduzione può esistere anche senza evento
attivo.

Dopo lo shaper: $GR\leftarrow\big(1-TG\cdot\operatorname{clamp}_{[0,1]}(\mathrm{trans}_A)\big)\cdot GR$,
con $\mathrm{trans}_A$ ritardato del lookahead dello shaper (`c.lookahead`: $L$ nel percorso IIR,
$\max(N/2,L)$ nel percorso STFT).

## 10. Stereo: link e coerenza

Segnale di banda alta di ciascun canale di analisi, a ogni campione:
$u[n]=\sum_{b\in hf}y_b[n]$ (somma delle uscite dei passa-banda da 2 kHz in su). Con medie a un polo
$\overline{(\cdot)}\leftarrow(\cdot)+a_\rho\big(\overline{(\cdot)}-(\cdot)\big)$, $a_\rho=a(0{,}03\ \text{s},f_s)$:

$$
\rho=\frac{\overline{u_Lu_R}}{\sqrt{\overline{u_L^2}\;\overline{u_R^2}+10^{-24}}}\in[-1,1]
$$

calcolata solo in Adaptive Link con due analisi (altrimenti mantiene l'ultimo valore; 1 dopo il
reset). Link della lane:

$$
\ell=\begin{cases}\text{SL} & \text{Linked}\\ \text{SL}\cdot S(\rho;0{,}2,0{,}7) & \text{Adaptive Link}\\ 0 & \text{altri modi}\end{cases},\qquad
d_{lane}=\ell\max(d,d')+(1-\ell)\,d
$$

con SL = Stereo Link/100. Il riferimento di voce è $\max(V_L,V_R)$ con due analisi, tranne in Dual
Mono dove ogni canale usa il proprio; nei modi Mid e Side l'unica analisi lavora su
$M=\tfrac12(L+R)$ o $S=\tfrac12(L-R)$ e l'uscita è $L=M+S$, $R=M-S$. Il meter di correlazione d'uscita
usa la stessa formula, con la stessa $a_\rho$, sui due canali d'uscita.

## 11. Uscita: Mix, Auto Gain, ascolti, declick

$$
o=\big(x_d+m\,(y-x_d)\big)\cdot g_{AG}\cdot g_{out},\qquad m=\text{Mix}/100,\quad g_{out}=10^{O/20},\ O\in[-24,24]
$$

**Auto Gain.** Con $E_{dry}=\sum_{ch}x_d^2$ ed $E_{out}=\sum_{ch}\big(x_d+m(y-x_d)\big)^2$, solo se
$E_{dry}>10^{-8}$:

$$
P_{dry}\leftarrow E_{dry}+a_2(P_{dry}-E_{dry}),\quad P_{out}\leftarrow E_{out}+a_2(P_{out}-E_{out}),\quad
G^\star=\operatorname{clamp}\Big(10\log_{10}\frac{P_{dry}+10^{-20}}{P_{out}+10^{-20}},0,6\Big)
$$

$$
G_{AG}\leftarrow G^\star+a_{0{,}5}(G_{AG}-G^\star),\qquad g_{AG}=10^{G_{AG}/20}
$$

con $a_2=a(2\ \text{s},f_s)$ e $a_{0{,}5}=a(0{,}5\ \text{s},f_s)$; solo nell'ascolto Output.

**Sonde degli ascolti.** $\mathrm{BP}$ = SVF passa-banda normalizzato a $\operatorname{clamp}(f_{ev},f_{lo},f_{hi})$
con $Q$ = 1,4; Preserved $=(10^{-\max(GR_s,GR_{sh})/20}-10^{-\max(r_s,r_{sh})\cdot\text{gate}/20})\,\mathrm{BP}(x_d)$,
Sibilance Only $=\mathrm{BP}(x_d)\cdot c_d$, Residual $=\mathrm{BP}(y)\cdot c_d$, Removed $=x_d-y$, con
$c_d$ la presenza (confidenza della lane) ritardata della latenza, quindi allineata all'uscita. Il
termine tra parentesi di Preserved, calcolato con le riduzioni allineate al lookahead, è ritardato
della differenza tra latenza e lookahead dello shaper (0 nei modi IIR, $N/2$ nei modi STFT, §7.1);
$f_{ev}$ delle sonde è letto con ritardo pari alla latenza. Tutti gli ascolti sono quindi allineati
all'uscita.

**Declick dei cambi di topologia.** Il guadagno di commutazione $g_{sw}$ scende di $1/(0{,}005f_s)$ a
campione fino a 0; allora si applica la nuova configurazione, si azzerano shaper e STFT e si riparte da
$g_{sw}=-w/(0{,}005f_s)$ con $w$ = latenza + ($N$ se STFT): l'uscita, moltiplicata per
$\operatorname{clamp}_{[0,1]}(g_{sw})$, resta muta per $w$ campioni e poi risale in 5 ms.

## 12. Riferimenti

Solo fonti presenti nel report di ricerca
[`Sibilanti concorrenti scienza e fonici.md`](../research/reports/Sibilanti%20concorrenti%20scienza%20e%20fonici.md):

- Forrest, Weismer, Milenkovic & Dougall (1988), "Statistical analysis of word-initial voiceless
  obstruents: preliminary data" (PubMed 3411039).
- Giannoulis, Massberg & Reiss (2012), "Digital Dynamic Range Compressor Design — A Tutorial and
  Analysis", J. Audio Eng. Soc. 60(6); formula del gain computer a ginocchio morbido nella versione
  riportata da MathWorks (pagina del System object `compressor`).
- Jongman, Wayland & Wong (2000), "Acoustic characteristics of English fricatives", J. Acoust. Soc.
  Am. 108(3):1252–1263; working paper del 1998 sullo stesso corpus (Zenodo 3733338).
- Koenig, Shadle, Preston & Mooshammer (2013), "Toward improved spectral measures of /s/: results
  from adolescents" (PMC4457315).
- Peeters, Giordano, Susini, Misdariis & McAdams (2011), "The Timbre Toolbox: Extracting audio
  descriptors from musical signals" (definizione della flatness).
- Smith, J. O., pagine CCRMA su Overlap-Add e Weighted Overlap-Add STFT Processing (condizioni COLA e
  WOLA, finestra root-Hann); documentazione SciPy di `check_COLA` e `check_NOLA` (condizione NOLA).
- Weigelt, Sadoff & Miller (1990), "Plosive/fricative distinction: the voiceless case" (rate of
  rise).
