# ZNSE: formulazione matematica delle reti di ZYGOTE DEESS

Il codice è l'unica fonte di verità: front-end e inferenza in `Source/Engine/ZNSE/`, decisione in
`Source/Engine/ZDCE/DynamicControl.h` (`computeExpected`), addestramento in `Research/Python/zn/`.
Fonti e stato dell'arte in [`neural_research.md`](../research/neural_research.md).

## 1. L'idea in tre righe

1. La rete **non decide quanto ridurre**. Dice che cosa sa: con quale probabilità suona una sibilante e quanto è forte
   *tutta* quella sibilante, come distribuzione di probabilità.
2. La riduzione migliore, per qualunque soglia, si ricava da quella distribuzione **in forma chiusa**. Tutti i
   controlli (soglia, ratio, knee, range, guardia…) restano validi senza riaddestrare nulla.
3. L'addestramento misura l'**errore udibile della decisione**, non l'errore di classificazione.

## 2. Che cosa sente la rete

Il banco di filtri di ZYDA (22 terzi d'ottava, 125 Hz – 16 kHz, latenza zero) gira già. Ogni millisecondo $m$:

$$E_b[m]=\frac1H\sum_{n\in m}y_b[n]^2,\qquad \ell_b[m]=10\log_{10}E_b[m]$$

senza lisciatura: l'attacco di una S non viene spalmato. Gli ingressi sono 33:

- i 22 livelli $\ell_b-r$, dove $r$ è il livello di questa voce;
- la **memoria delle sibilanti di questa voce** $M_b$, 10 bande da 2 kHz in su;
- quanto quella memoria è osservazione e quanto è ipotesi iniziale.

Livello e memoria sono la stessa formula, la media a posteriori di un livello gaussiano con una ipotesi iniziale che
vale $T_0$ di ascolto e una memoria limitata a $T_1$:

$$c\leftarrow c+w\,\Delta t,\qquad \mu\leftarrow\mu+\frac{w\,\Delta t}{\min(c,T_1)+T_0}\,(x-\mu)$$

Le prime osservazioni correggono in fretta, le successive pesano come in una media esponenziale. $w\in[0,1]$ è una
sigmoide: per $r$ conta ciò che è dominato dai bassi e vicino al livello più alto sentito; per $M$ ciò che è dominato
dagli acuti e abbastanza forte. Tutto è differenza di dB: il guadagno d'ingresso si semplifica.

**Perché serve la memoria.** Il livello medio delle S cambia da una voce all'altra di circa 4 dB (scarto tipo su 10
voci: da −5,5 a −16,8 dB rispetto alla voce). Senza sapere di chi è la S, nel primo millisecondo il suo livello non si
può prevedere.

## 3. Che cosa risponde

Per l'istante $\tau$, dato tutto ciò che è stato sentito fino a $m\ge\tau$:

- $p=P(\text{a }\tau\text{ suona una sibilante})$;
- $\Lambda\sim\text{Logistica}(\mu,s)$: il livello sopra 2 kHz, rispetto alla voce, **dell'intera sibilante** a cui $\tau$
  appartiene (media di potenza dal suo inizio alla sua fine, anche se la fine non è ancora arrivata);
- il suo spettro atteso in 10 bande: dice dove tagliare fin dal primo campione;
- che cosa suona se non è una sibilante (5 classi) e quale quota di ogni banda è della sibilante.

## 4. La decisione: il ginocchio è un'incertezza

Un compressore ideale con soglia $T$ e ratio $R$, che conoscesse il livello $\Lambda$, ridurrebbe di
$\left(1-\tfrac1R\right)\max(0,\Lambda-T)$ dentro la sibilante e di 0 fuori. La riduzione che minimizza l'errore quadratico
medio quando $\Lambda$ e la presenza sono incerte è il valore atteso:

$$G^*(T)=p\left(1-\tfrac1R\right)\mathbb E\big[\max(0,\Lambda-T)\big]$$

(la proposizione 3 dice con che cosa conviene sostituire il fattore $p$).

**Proposizione 1 (forma chiusa).** Se $\Lambda\sim\text{Logistica}(\mu,s)$,

$$\boxed{\;\mathbb E\big[\max(0,\Lambda-T)\big]=s\,\ln\!\Big(1+e^{(\mu-T)/s}\Big)\;}$$

*Dimostrazione.* $\mathbb E[\max(0,\Lambda-T)]=\int_T^\infty P(\Lambda>u)\,du=\int_T^\infty\frac{du}{1+e^{(u-\mu)/s}}
=\big[-s\ln(1+e^{(\mu-u)/s})\big]_T^\infty=s\ln(1+e^{(\mu-T)/s})$. ∎

**Proposizione 2 (il ginocchio morbido è un'incertezza uniforme).** La curva quadratica di Giannoulis, Massberg e Reiss con
ginocchio $K$ è esattamente $\mathbb E[\max(0,o+U)]$ con $U$ uniforme su $[-K/2,K/2]$.

*Dimostrazione.* Per $|o|\le K/2$: $\frac1K\int_{-o}^{K/2}(o+u)\,du=\frac{(o+K/2)^2}{2K}$, la formula del ginocchio; per
$o>K/2$ l'integrale vale $o$; per $o<-K/2$ vale 0. ∎

Il ginocchio di un compressore, quindi, *è* il dubbio del compressore sul livello. La varianza di $U$ è $K^2/12$, quella
di una logistica di scala $s$ è $\pi^2s^2/3$: a pari varianza $s_K=K/2\pi$. Dubbi indipendenti sommano le varianze:

$$s_\text{tot}=\sqrt{s^2+(K/2\pi)^2}$$

Il ginocchio scelto dall'utente e l'incertezza della rete diventano una sola scala. Quando la rete è sicura resta la curva
dell'utente; quando non lo è, la curva si ammorbidisce da sola. La differenza massima tra le due forme a pari varianza è
sotto il 4 % di $K$ (test `expected excess of a logistic level…`).

**Proposizione 3 (quanto ridurre se la sibilante è solo probabile).** Una sibilante che andrebbe ridotta di $g$ dB suona con
probabilità $p$. Se un errore di $e$ dB costa $c_1|e|^q$ quando si lascia una sibilante e $c_0|e|^q$ quando si toglie brillantezza ad
altro, con $q>1$, la riduzione che costa meno è

$$G^*=g\cdot\sigma\!\left(\frac{\text{logit}\,p+\ln(c_1/c_0)}{q-1}\right)$$

*Dimostrazione.* Il costo atteso $p\,c_1(g-G)^q+(1-p)\,c_0G^q$ è convesso; la derivata si annulla dove
$\big(\tfrac{G}{g-G}\big)^{q-1}=\tfrac{p\,c_1}{(1-p)\,c_0}$, cioè $\ln\tfrac{G/g}{1-G/g}=\tfrac{1}{q-1}\big(\text{logit}\,p+\ln\tfrac{c_1}{c_0}\big)$. ∎

- **Sensitivity e Confidence Threshold** sommano al logit proprio $\ln(c_1/c_0)$: hanno un significato esatto.
- **$q=1{,}5$**, cioè un errore doppio pesa 2,8 volte e non 4. Con $q=2$ la quota è $p$ stesso: un dubbio del 10 % toglie già il 10 %
  della riduzione a una vocale o a una /t/. Provato su voci mai usate per addestrare, a pari lavoro: con $q=1{,}5$ le vocali perdono
  il 25–40 % in meno, scoppi e fricative il 10–30 % in meno, e i primi 10 ms delle sibilanti guadagnano. Nessuna misura peggiora.

Tutto il resto della catena è quella di sempre: adattività, guardia dell'intelligibilità in forma chiusa (ZIG), limiti.

## 5. La funzione di costo: giusti per ogni soglia

La rete non sa quale soglia sceglierà l'utente. Il costo è l'errore della riduzione in dB, sommato su tutte le soglie:

$$\mathcal L_\text{dec}=\sum_\tau\omega_\tau\int w(T)\,\Big|\underbrace{\sigma(2\,\text{logit}\,p_\tau)\,\varphi\big(s_\tau\ln(1+e^{(\mu_\tau-T)/s_\tau})\big)}_{\text{ciò che farebbe il plugin}}
-\underbrace{z_\tau\,\varphi\big(\max(0,\lambda_\tau-T)\big)}_{\text{ciò che avrebbe dovuto fare}}\Big|^{q}dT,\qquad q=1{,}5$$

con $z_\tau\in\{0,1\}$ e $\lambda_\tau$ la verità, $\varphi(x)=12(1-e^{-x/12})$ (oltre una certa riduzione intervengono Range e
guardia).

**Proposizione 4 (non si può vincere barando).** La funzione $T\mapsto\mathbb E[\max(0,\Lambda-T)]$ determina tutta la distribuzione: la sua derivata seconda in $T$ è la densità di
$\Lambda$. Una rete che sbaglia il meno possibile per tutte le soglie deve quindi conoscere l'intera distribuzione, non una risposta comoda.

È la stessa identità con cui dai prezzi delle opzioni si ricava la densità di un titolo (Breeden e Litzenberger 1978): qui la
"scadenza" è la fine della S e lo "strike" è la soglia.

**Il peso dell'udibile.** $\omega_\tau$ cresce con il livello della banda alta in quell'istante (10 dB = un fattore 2), è 2,5 volte
più grande nei primi 14 ms di ogni sibilante e 1,5 volte sugli scoppi e sulle fricative morbide: un errore dove non c'è nulla da
sentire non insegna nulla.

Termini ausiliari, piccoli: entropia incrociata su $p$, verosimiglianza logistica di $\lambda$ (tiene $s$ calibrato), spettro,
classe del suono, quota per banda.

## 6. Una rete per ogni latenza

La pila di convoluzioni dilatate è causale e ha una memoria di 510 ms. L'istante $\tau=m-k$ di cui parla dipende solo
dall'ultimo strato, che ha un insieme di pesi per ogni ritardo $k$ da −2 a 28 ms. Con lookahead $L$, rampa $A$ e passo di 1 ms,
il motore sceglie il più grande $k$ per cui

$$(k+1)\,\Delta+A\le L$$

cioè spende in certezza tutta la latenza meno la rampa. Con $L=0$ usa $k=-1$: la rete risponde sul millisecondo che sta per
arrivare. Un solo addestramento serve Zero Latency, 5 ms, 15 ms e i modi STFT.

Il passo della rete:

$$(a,b)=W_0h[t-2d]+W_1h[t-d]+W_2h[t]+c,\qquad h'[t]=h[t]+a\cdot\tfrac12\Big(1+\frac{b}{1+|b|}\Big)$$

La porta è razionale: nessun esponenziale, stessi bit su ogni processore. Per ogni millisecondo la rete dal vivo fa circa 85 000
moltiplicazioni (85 milioni al secondo per canale), con istruzioni SSE2.

**Rete Studio.** Stessa struttura, più larga, con finestre centrate: sente 158 ms prima e 158 ms dopo l'istante di cui parla. Serve a
Listen Ahead e fa da insegnante alla rete dal vivo.

## 7. Perché l'addestramento è veloce

| Scelta | Effetto |
|---|---|
| Il suono entra una volta sola nel front-end del plugin (il C++ stesso) e resta come 22 livelli da un byte per millisecondo | un'ora di voce = 109 MB; tutto il materiale (circa 15 ore) in 1,6 GB, dentro la scheda video; nessuna lettura, decodifica o trasformata durante l'addestramento |
| Un livello in dB è il logaritmo di una potenza: equalizzare = sommare una curva, comprimere = sommare un numero, mescolare = sommare potenze, riverberare = convolvere con esponenziali | ogni scena è nuova e costa pochi millisecondi di scheda video |
| Nessuna ricorrenza: solo convoluzioni | un'intera scena in parallelo; le ricorrenze del riverbero si calcolano in $\log_2T$ raddoppi |
| Muon (Jordan 2024) sulle matrici interne, AdamW sul resto, media dei pesi, coseno sul **tempo** e non sui passi | poche migliaia di passi; la durata è quella scelta, al secondo |
| Le finestre si scelgono attorno a sibilanti, scoppi e fricative | quasi ogni millisecondo visto insegna qualcosa |
| La rete Studio, che sente il futuro, etichetta le voci senza trascrizione e le canzoni | molte più voci, etichette più precise di quelle dell'allineatore |

I termini d'incrocio tra due suoni mescolati si annullano in media dentro una banda e un millisecondo; il rumore di fondo ha le
fluttuazioni di un rumore in bande così strette. Il giudizio finale è sempre sull'audio, con il plugin vero.

## 8. Materiale

| Insieme | Uso | Licenza |
|---|---|---|
| PTDB-TUG, 10 voci di addestramento, foni allineati | etichette | ODbL 1.0 |
| VCTK, 95 voci, frasi 1–24 allineate; le altre senza etichette | etichette e rete Studio | CC BY 4.0 |
| TSP, 24 voci | rete Studio | tipo BSD |
| VocalSet, 14 cantanti: vocali, e brani **con parole** in italiano, latino e inglese | negativi; rete Studio | CC BY 4.0 |
| DNS Challenge 5, parte Freesound | rumori | CC0 |

Mai usati per addestrare o scegliere: PTDB F03 M03 F06 M06 F09 M09, VCTK p226 p229 p237 p248 p251 p294 p311 p335, i cantanti
female7–9 e male9–11, vocadito, i cori, MUSDB18. Le reti si scelgono su F05 M05 F08 M08 e su 6 altre voci VCTK.

## 9. Limiti

- Prove d'ascolto non fatte: qui si parla di misure.
- Le etichette vengono da un allineamento automatico: 95 % dei limiti entro 10 ms. Un attacco non si può conoscere meglio di così.
- Con 5 ms di latenza il livello finale di una S che comincia è una previsione: l'errore residuo è fisico, non della rete.
- Non ho trovato in letteratura un de-esser che usi il valore atteso della curva di compressione sotto una distribuzione prevista
  dalla rete. È l'esito di una ricerca limitata, non una prova di novità.
