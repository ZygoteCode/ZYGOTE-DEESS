# Preservazione delle consonanti: ZCFM e ZIG

Questo documento descrive come ZYDA riduce le sibilanti cercando di non togliere alla voce ciò che
non va toccato: le fricative non sibilanti, i transienti delle occlusive, il contenuto armonico della
banda alta e la sibilanza "naturale" della voce stessa. I sottosistemi sono ZCFM
(`Source/Engine/ZCFM/ConsonantFidelityMatrix.h`) e ZIG (`Source/Engine/ZIG/IntelligibilityGuard.h`),
chiamati da ZDCE (`Source/Engine/ZDCE/DynamicControl.h`) e configurati in
`ZydaProcessor::applyConfig()`. Il codice è l'unica fonte di verità. Convenzioni come in
[`zyda_architecture.md` §1](zyda_architecture.md#1-convenzioni).

## 1. Che cosa significa "preservare" qui

- ZDCE calcola per ciascuna regione (/s/ e /sh/), e per lo stadio 2, una richiesta di livello $E$
  in dB: quanto ridurre *se* il frame è sibilante. ZIG la sostituisce con una riduzione $G^*\le E$
  che bilancia due obiettivi: togliere la sibilanza in eccesso e non alterare ciò che la banda alta
  contiene oltre alle sibilanti. La confidenza dell'evento $c$ si applica dopo, in ZLPE: la riduzione
  effettiva è $c\cdot G^*$.
- La motivazione viene dal report di ricerca: la lisca è il lamento più citato dai fonici;
  l'intensità del rumore è un indice primario che separa /s ʃ/ da /f θ/ (/s z/ circa −10 dB rispetto
  alla vocale contro −17/−18 dB di /f θ/, Jongman et al.); le soglie differenziali minime nelle ottave
  di 8 e 16 kHz sono di 1–5 dB (Monson et al., nella review di Monson et al. 2014). Il report ne
  deduce, come inferenza, che un'attenuazione forte e larga sposta il percetto verso /θ/ o /f/.
- Nessuna grandezza di questo documento è una misura di intelligibilità (§7).

## 2. ZCFM: il vettore consonantico

A ogni passo di controllo `ConsonantFidelityMatrix::update()` riceve le probabilità delle classi
(dopo Sensitivity, prima di Spectral Selectivity) e i descrittori dello stesso frame, e calcola:

$$
u_{sus}=S(\texttt{runMs};10,30),\qquad u_{sharp}=S(\texttt{onsetDb};8,16)\,(1-u_{sus})
$$

$$
\mathrm{trans}^{raw}=\max(P_{plos},\,u_{sharp}),\qquad
\mathrm{harm}^{raw}=P_{voiced}\;S(\texttt{hfRatioDb};-22,-6)\;S(\texttt{periodicity};0{,}4,0{,}8)
$$

Levigatura alla frequenza di controllo $f_c$, con $a=e^{-1/(0{,}003\,f_c)}$ ($\tau$ = 3 ms):

$$
C_{sib}\leftarrow P_{sib}+a\,(C_{sib}-P_{sib}),\quad
C_{fric}\leftarrow P_{nonsib}+a\,(C_{fric}-P_{nonsib}),\quad
C_{harm}\leftarrow \mathrm{harm}^{raw}+a\,(C_{harm}-\mathrm{harm}^{raw})
$$

e $C_{trans}$ = `AttackRelease` di $\mathrm{trans}^{raw}$ con attacco 1 ms e rilascio 15 ms (usa il
coefficiente d'attacco quando l'ingresso supera lo stato, quello di rilascio altrimenti).

| Componente | Che cosa stima | Uso |
|---|---|---|
| `sib` | quota di frizione sibilante, ciò che il de-esser deve trattare | meter e telemetria; non entra nel costo |
| `fric` | frizione non sibilante (/f v θ ð h/), da conservare | $\lambda_f C_{fric}$ in ZIG |
| `trans` | energia transitoria (burst, attacchi netti), da conservare; un attacco netto conta solo se la corsa di frame a banda alta dominante è breve, cioè se non è l'inizio di una fricativa sostenuta | $\lambda_t C_{trans}$ in ZIG; gate dei transienti di ZLPE |
| `harm` | energia armonica nella banda alta (vocali brillanti, note cantate), da conservare | $\lambda_h C_{harm}$ in ZIG |
| `intell` | stima di preservazione della consonante, compilata da ZIG dopo la decisione: 1 se la regione resta al livello naturale o sopra, 0 a 12 dB sotto | meter e telemetria |

Le costanti (levigature, intervalli delle smoothstep) sono scelte di progetto. Il commento del codice
motiva il rilascio di 15 ms di `trans`: un burst conserva la protezione per tutto il suo
decadimento. L'intervallo di `runMs` di ZCFM (10–30 ms) è diverso da quello delle regole del
classificatore (10–25 ms): sono due scelte indipendenti.

## 3. ZIG: funzione di costo e minimo in forma chiusa

### 3.1 Il costo

Per una regione (o per lo stadio 2), con $E=\max(0,\text{richiesta di livello})$ ed
$E_{nat}=\max(0,\text{margine naturale})$ (§4.2), ZIG cerca la riduzione $G\in[0,E]$ che minimizza

$$
J(G)=\underbrace{(E-G)^2}_{\text{sibilanza residua}}
+\lambda_s\underbrace{\max(0,G-E_{nat})^2}_{D_s}
+\lambda_f\underbrace{C_{fric}\,G^2}_{D_f}
+\lambda_t\underbrace{C_{trans}\,G^2}_{D_t}
+\lambda_h\underbrace{C_{harm}\,G^2}_{D_h}
$$

- $D_s$: quanto la sibilante viene spinta sotto il suo livello naturale;
- $D_f$, $D_t$, $D_h$: quanto si alterano frizione non sibilante, transienti e contenuto armonico,
  ciascuno pesato da quanto il frame ne contiene.

### 3.2 Derivazione del minimo

Sia $\Lambda=\lambda_f C_{fric}+\lambda_t C_{trans}+\lambda_h C_{harm}\ge0$. La derivata è

$$
J'(G)=2\big[(1+\Lambda)\,G-E+\lambda_s\max(0,G-E_{nat})\big].
$$

1. **Convessità.** $(E-G)^2$ e $\Lambda G^2$ sono quadratiche convesse; $t\mapsto\max(0,t)^2$ è
   convessa e di classe $C^1$, con derivata $2\max(0,t)$ continua e non decrescente. $J$ è quindi
   convessa e $C^1$.
2. **Unicità.** $J'$ è continua e strettamente crescente (pendenza almeno $2(1+\Lambda)>0$): $J$ ha un
   solo punto stazionario, che è il suo minimo globale su $\mathbb R$.
3. **Caso 1.** Sia $G_1=E/(1+\Lambda)$. Se $G_1\le E_{nat}$, a $G_1$ il termine con il massimo è
   nullo e $J'(G_1)=0$: $G^*=G_1$.
4. **Caso 2.** Se $G_1>E_{nat}$, allora $J'(E_{nat})=2[(1+\Lambda)E_{nat}-E]<0$ e lo zero di $J'$
   sta oltre $E_{nat}$, dove $J'(G)=2[(1+\lambda_s+\Lambda)G-E-\lambda_sE_{nat}]$:
   $G_2=(E+\lambda_sE_{nat})/(1+\lambda_s+\Lambda)$. Infatti
   $G_2-E_{nat}=\big(E-(1+\Lambda)E_{nat}\big)/(1+\lambda_s+\Lambda)>0$.

$$
G^*=\begin{cases}\dfrac{E}{1+\Lambda} & \text{se } \dfrac{E}{1+\Lambda}\le E_{nat}\\[10pt]
\dfrac{E+\lambda_s E_{nat}}{1+\lambda_s+\Lambda} & \text{altrimenti}\end{cases}
$$

Nel codice (`IntelligibilityGuard::solve`): `g = e / (1 + lambda)`; se `g > eNat`,
`g = (e + l_s * eNat) / (1 + l_s + lambda)`; infine `g = clamp(g, 0, e)`. Poiché il minimo su
$\mathbb R$ cade già in $[0,E]$ (proprietà 1), il vincolo non cambia la soluzione e il `clamp`
protegge solo dagli arrotondamenti.

### 3.3 Proprietà

1. **$0\le G^*\le E$.** $G_1\le E$ perché $1+\Lambda\ge1$. Nel caso 2 vale $E_{nat}<G_1\le E$,
   quindi $\lambda_sE_{nat}\le\lambda_sE\le(\lambda_s+\Lambda)E$, cioè
   $E+\lambda_sE_{nat}\le(1+\lambda_s+\Lambda)E$ e $G_2\le E$. I numeratori sono non negativi.
2. **Continuità.** Al punto di cambio $E=(1+\Lambda)E_{nat}$ si ha $G_1=E_{nat}$ e
   $G_2=\big((1+\Lambda)E_{nat}+\lambda_sE_{nat}\big)/(1+\lambda_s+\Lambda)=E_{nat}$: $G^*$ è
   continuo in $E$. Allo stesso modo è continuo in $E_{nat}$ e in ogni peso: è il minimo di una
   funzione strettamente convessa che dipende con continuità dai parametri. Una richiesta che varia
   con continuità produce una riduzione che varia con continuità.
3. **Senza pesi, nessuna guardia.** Con $\Lambda=0$ e $\lambda_s=0$, $G^*=E$.
4. **Saturazione vicino al livello naturale.** $\mathrm dG^*/\mathrm dE=1/(1+\Lambda)$ sotto il
   livello naturale e $1/(1+\lambda_s+\Lambda)$ sopra. Con i pesi predefiniti di Natural Vocal
   ($\lambda_s$ = 6,24) ogni dB richiesto oltre il margine naturale aggiunge $1/7{,}24\approx0{,}14$ dB.
5. **Monotonia.** $G^*$ non decresce con $E$ e non cresce con nessun peso né con nessuna componente
   $C$: la riduzione cede quando la banda alta contiene ciò che un de-esser non dovrebbe toccare.
6. **Diagnostica** (`Result`): $D_s=\max(0,G^*-E_{nat})^2$, $D_f=C_{fric}G^{*2}$,
   $D_t=C_{trans}G^{*2}$, $D_h=C_{harm}G^{*2}$, il costo $J(G^*)$ e
   $\text{intell}=1-S(\max(0,G^*-E_{nat});0,12)$.
7. **Confidenza dopo la guardia.** Poiché ZLPE moltiplica per $c$ il risultato, la riduzione
   effettiva $c\cdot G^*(E)$ cresce linearmente con $c$; nel tratto saturato resta sotto
   $G^*(c\,E)$, il valore che si avrebbe applicando la confidenza prima della guardia. Esempio con la
   formula: $E$ = 12 dB, $E_{nat}$ = 4 dB, $\lambda_s$ = 6,24, $\Lambda=0$, $c$ = 0,5 danno
   $c\,G^*$ = 2,55 dB contro $G^*(6)$ = 4,28 dB.

### 3.4 Esempio numerico

Valori della formula con i pesi di Natural Vocal e i controlli predefiniti ($\lambda_s$ = 6,240,
$\lambda_f$ = 3,744, $\lambda_t$ = 5,616, $\lambda_h$ = 2,808, §4) e $E_{nat}$ = 4 dB. Non sono
misure: mostrano solo il comportamento della formula.

| $E$ (dB) | $G^*$ con $C=0$ | $G^*$ con $C_{fric}=1$ | $G^*$ con $C_{trans}=1$ |
|---|---|---|---|
| 4 | 4,000 | 0,843 | 0,605 |
| 8 | 4,552 | 1,686 | 1,209 |
| 12 | 5,105 | 2,530 | 1,814 |
| 20 | 6,210 | 4,093 | 3,023 |

## 4. Dai controlli ai pesi

### 4.1 Mappa dei pesi

`IntelligibilityGuard::weightsFromControls()` e `applyConfig()` calcolano:

$$
\lambda_s=8\,g\,m_s,\qquad \lambda_f=8\,g\,(2c)\,f\,m,\qquad \lambda_t=12\,g\,(2c)\,t\,m,\qquad \lambda_h=6\,g\,h\,m
$$

- $g$ = Intelligibility Guard/100, comando principale;
- $c$ = Consonant Protection/100: $2c=1$ a 50 %, valore neutro; agisce su fricative e transienti;
- $f$, $t$, $h$ = Fricative Protection, Transient Protection, Harmonic Preservation /100;
- $m$ = `guardScale` della modalità se `guardEnabled`, altrimenti 0; $m_s=m$ se
  `naturalFloorEnabled`, altrimenti 0.

Tutti i controlli sono limitati a [0, 1]. I coefficienti 8, 8, 12, 6 e il fattore 2 sono scelte di
progetto; il commento del codice lo dice esplicitamente: i pesi sono impostazioni, non costanti
psicoacustiche, e il costo è uno strumento di progetto da validare con misure, non un punteggio di
intelligibilità. I valori iniziali della struttura `IntelligibilityGuard::Weights` (4; 1; 1,5; 1,5)
coincidono con `weightsFromControls(0.5, 0.5, 0.25, 0.25, 0.5)` e vengono sempre sovrascritti da
`applyConfig()`.

Pesi effettivi con i controlli predefiniti (Intelligibility Guard 60 %, Consonant Protection 50 %,
Fricative, Transient e Harmonic 60 %), cioè $4{,}8\,m$, $2{,}88\,m$, $4{,}32\,m$, $2{,}16\,m$:

| Modalità | $m$ | $\lambda_s$ | $\lambda_f$ | $\lambda_t$ | $\lambda_h$ |
|---|---|---|---|---|---|
| Natural Vocal | 1,3 | 6,240 | 3,744 | 5,616 | 2,808 |
| Precision Sibilance, Split-Band, Full-Band, Intelligent Hybrid | 1,0 | 4,800 | 2,880 | 4,320 | 2,160 |
| Wide Control | 0,8 | 3,840 | 2,304 | 3,456 | 1,728 |
| Broadcast | 1,1 | 5,280 | 3,168 | 4,752 | 2,376 |
| Singing | 1,2 | 5,760 | 3,456 | 5,184 | 2,592 |
| Aggressive Repair | 0,6 | 2,880 | 1,728 | 2,592 | 1,296 |
| Creative | 0 (guardia disattivata) | 0 | 0 | 0 | 0 |

### 4.2 Livello naturale e margine naturale

Per la regione $r$ (/s/ o /sh/):

$$
E_{nat,r}=\max\big(0,\ \rho_r-N\big),\qquad \rho_r=10\log_{10}P_r-V
$$

- $P_r$ è la somma delle potenze delle bande della regione; $V$ il riferimento di voce: il livello
  medio dei frame sonori ($\tau$ = 1 s), condiviso tra i canali collegati (proprio in Dual Mono e nei
  modi Mid e Side); se non esiste ancora un livello di voce valido, $V=L$, il livello totale, lo
  stesso ripiego dei descrittori;
- $N$ = Natural Sibilance + `naturalOffsetDb`: con il valore predefinito −14 dB vale −12 dB in
  Natural Vocal (+2) e −20 dB in Aggressive Repair (−6); in Creative (`naturalFloorEnabled` falso)
  vale −200 dB, quindi $E_{nat}$ è enorme e non c'è saturazione (e comunque $\lambda_s=0$);
- il margine è misurato sulla regione stessa, a ogni passo di controllo (commento del codice: "the
  natural headroom is measured on the region itself");
- per lo stadio 2 il margine è quello di ciò che resta dopo lo stadio 1:
  $E_{nat,2}=\max\big(0,(\rho_r-D_r)-N\big)$, con $r$ la regione dominante ($\chi\ge0{,}5$: /s/) e $D_r$
  la sua riduzione di stadio 1.

Significato: con $G^*\le E_{nat}$ la regione resta a $N$ dB o più rispetto alla voce; ogni dB oltre
costa $\lambda_s$ per dB al quadrato. Il valore predefinito di −14 dB è una scelta di progetto. Come
orientamento il report colloca /s z/ circa −10 dB e /f θ/ circa −17/−18 dB sotto la vocale (RMS di
Jongman et al.); i livelli di regione del codice (somma di potenze a terzi d'ottava contro il livello
di tutta la banda nei frame sonori) sono un'altra misura, e i due numeri non sono direttamente
confrontabili.

## 5. Vocal Brightness

$$
\gamma=1-B\,P_{voiced}\,(1-P_{sib}),\qquad B=\operatorname{clamp}_{[0,1]}\big(b+0{,}2\max(0,v)\big)
$$

con $b$ = Vocal Brightness/100 e $v$ = Vocal Character/100. ZDCE moltiplica per $\gamma$ le riduzioni
guardate di entrambe le regioni, prima del limite Range ($D_r=\min(\gamma\,G^*_r,\text{Range})$), e la
richiesta dello stadio 2, in questo caso prima di ZIG. Lo scopo è che i frame sonori non sibilanti
(vocali brillanti, note cantate che superano la soglia) conservino la banda alta: con $B$ = 0,5, $P_{voiced}=1$ e
$P_{sib}=0$ la riduzione si dimezza. Le probabilità sono quelle dopo Sensitivity. Vocal Brightness
affianca il termine $\lambda_h C_{harm}$ di ZIG e la protezione armonica della STFT
($p_h$ = Harmonic Preservation/100 sui picchi armonici persistenti, solo mentre la voce è sonora,
[`dsp_formulation.md` §7.2](../mathematics/dsp_formulation.md#72-mappa-armonica)).

## 6. Gate dei transienti

Dopo la modellazione temporale ZLPE moltiplica ogni riduzione per
$\text{gate}=1-TG\cdot\operatorname{clamp}_{[0,1]}(\mathrm{trans}_A)$, con `trans` allineato
all'uscita e $TG$ = Transient Protection/100, 0 in Creative
([`lookahead_engine.md` §4](lookahead_engine.md#4-gate-dei-transienti-sulla-linea-temporale-duscita)).
Il codice protegge i transienti a tre livelli:

1. **ZTPE**: all'inizio di un evento la confidenza parte da $c_0=\operatorname{clamp}(0{,}6-0{,}5\,t_s,0{,}05,0{,}6)$
   (Transient Sensitivity) e arriva a 1 solo dopo Event Duration; con il lookahead ZLPE conta già dal
   primo campione la confidenza raggiunta fino a $L-A$ campioni dopo, ma per un burst, più breve di
   Event Duration, il massimo nella finestra resta la confidenza ridotta raggiunta dal burst stesso;
2. **ZIG**: il termine $\lambda_t C_{trans}$ riduce la richiesta al passo di controllo;
3. **ZLPE**: il gate toglie la riduzione quando il transiente arriva in uscita, anche sotto una rampa
   di lookahead.

## 7. Che cosa queste stime non sono

- **Non sono una misura di intelligibilità.** Non c'è un modello della percezione: le componenti di
  $C$ sono uscite del classificatore e dei descrittori, e `intell` è una funzione monotona di quanto
  la regione è stata spinta sotto il livello naturale, con un'escursione di 12 dB scelta per
  progetto.
- Le metriche standard non aiutano a validarle: secondo il report STOI usa bande a terzi d'ottava
  fino a circa 4,5 kHz ed è quasi cieco nella banda delle sibilanti, motivo per cui il progetto non
  lo usa come metrica primaria ([`benchmark_strategy.md` §3](../validation/benchmark_strategy.md)).
- Il classificatore da cui derivano $C_{fric}$, $C_{trans}$ e $C_{harm}$ è verificato su voci reali
  per la classe sibilante (F1 0,889, `Research/Reports/classifier_fit.md`). L'effetto sul suono, fono
  per fono, è in `Research/Reports/real_speech_ptdb.md`: con la soglia predefinita le fricative non
  sibilanti cambiano di meno di 0,1 dB e /t/ di circa 0,3 dB, contro i 3,1 dB di /s/. I singoli valori
  di $C$ non sono validati.
- **Nessuna garanzia contro la lisca.** ZIG limita la riduzione sotto un livello configurabile; il
  report osserva che nessuno studio peer-reviewed misura l'effetto di un de-esser su chiarezza,
  naturalezza o lisca percepite.
- I pesi sono scelte di progetto da tarare con test d'ascolto (roadmap tecnica, milestone M11).

## 8. Validazione nel repository

Test in `Tests/Unit/EngineTests.cpp`:

1. **`ZIG: closed form equals a brute-force minimisation of the cost`.** 300 prove casuali
   (`std::mt19937`, seme 11): $E\in[0,20)$ dB, $E_{nat}\in[-3,12)$ dB (i valori negativi esercitano
   il limite $\max(0,\cdot)$), componenti di $C$ in [0, 1), $\lambda_s\in[0,8)$ e
   $\lambda_f,\lambda_t,\lambda_h\in[0,4)$. Il minimo per forza bruta usa 20001 punti in $[0,E]$;
   il test richiede $\lvert G^*-G_{bf}\rvert<2\cdot10^{-3}\max(1,E)$ e $G^*\le E+10^{-12}$.
2. **`ZIG: no weights means no guard; the natural level saturates the reduction`.** Senza pesi
   $G^*(12)=12$. Con $\lambda_s=8$ ed $E_{nat}=4$: $G^*(4)=4$, $G^*(12)<5$, $G^*(24)<6{,}3$ e
   $G^*(24)>G^*(12)$ (la formula dà 4,889 e 6,222). Con $C_{fric}=1$, $\lambda_f=1$ ($\Lambda=1$) e un
   margine ampio ($E_{nat}=20$): $G^*(6)=3$, cioè la richiesta si dimezza.

Che cosa i test non coprono:

- i valori di ZCFM su voci reali e l'effetto percettivo dei pesi;
- l'interazione con ZTPE e ZLPE, verificata solo indirettamente dal test del processore
  `De-essing: sibilant bursts are reduced, vowels and weak /f/ much less` (`ProcessorTests.cpp`), che
  su materiale sintetico controlla una riduzione delle sibilanti di oltre 2 dB e una variazione
  inferiore a 0,5 dB sulle vocali e sui segmenti delle /f/ (che, nel segnale di prova, contengono
  anche le pause tra un /f/ e l'altro).

Lo stadio 2 usa lo stesso `IntelligibilityGuard::solve()` delle due regioni, con la richiesta e il
margine del §4.2; nessun test dedicato lo esercita nel processore.

Il protocollo di benchmark che isola l'effetto di ZIG (ZYDA con la guardia spenta, alla stessa
riduzione delle sibilanti) è in [`benchmark_strategy.md` §2](../validation/benchmark_strategy.md).

## Riferimenti

Solo fonti presenti nel report di ricerca
[`Sibilanti concorrenti scienza e fonici.md`](../research/reports/Sibilanti%20concorrenti%20scienza%20e%20fonici.md):

- Jongman, Wayland & Wong (2000), "Acoustic characteristics of English fricatives", J. Acoust. Soc.
  Am. 108(3):1252–1263; numeri dal working paper del 1998 sullo stesso corpus (Zenodo 3733338).
- Monson, Hunter, Lotto & Story (2014), "The perceptual significance of high-frequency energy in the
  human voice" (PMC4059169), che riassume anche Monson et al. 2011.
- Taal, Hendriks, Heusdens & Jensen (2011), "An Algorithm for Intelligibility Prediction of
  Time-Frequency Weighted Noisy Speech" (STOI).
