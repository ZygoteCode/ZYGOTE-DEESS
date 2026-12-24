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

**La stessa S a ogni frequenza di campionamento.** Le reti imparano a 48 kHz. I filtri trapezoidali del banco stringono una banda
quando si avvicina a metà della frequenza di campionamento $f_s$: della sua larghezza analogica resta $\sin a/a$, con
$a=2\pi f_b/f_s$ (entro 0,1 dB dall'integrale). Lo stesso fruscio arrivava quindi alle reti 0,9 dB più debole a 44,1 kHz e 3,0 dB
più forte a 96 kHz nella banda di 16 kHz. Ogni energia di banda è ora moltiplicata per

$$w_b=\frac{\sin a_b/a_b\ \text{ a 48 kHz}}{\sin a_b/a_b\ \text{ a } f_s}$$

che a 48 kHz vale 1 (uscita identica al bit). Quanto perdono le S di quattro voci di controllo, alla soglia che a 48 kHz toglie 3 dB
(`neural_stress.py --only clean kHz`, reti di prova, prima → dopo):

| Frequenza | Classic | Neural | Studio |
|---|---|---|---|
| 32 kHz | −2,45 | −2,47 → −2,65 | −2,49 → −2,73 |
| 44,1 kHz | −3,16 | −2,84 → −2,87 | −2,98 → −3,00 |
| 48 kHz | −3,01 | −2,99 | −3,01 |
| 88,2 kHz | −3,18 | −3,20 → −3,08 | −3,31 → −3,19 |
| 96 kHz | −3,18 | −3,30 → −3,17 | −3,30 → −3,17 |
| 176,4 kHz | −3,23 | −3,28 → −3,12 | −3,39 → −3,23 |
| 192 kHz | −3,22 | −3,39 → −3,21 | −3,36 → −3,21 |

Lo scarto che resta alle frequenze alte è lo stesso di Classic. Il decimo di dB che manca a Neural a 44,1 kHz non viene dalla
frequenza: sono 2 sibilanti al limite su 44, che cambiano allo stesso modo a 48 kHz se l'audio si sposta di 2 ms rispetto ai passi da
4 ms degli strati lenti. Su 602 sibilanti di controllo quello spostamento muove la quota in media dell'1,1–2,3 %, e la media delle
quattro posizioni non migliora nessuna misura.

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
- **$q=4/3$ e $c_1/c_0=e^{-1{,}6}=0{,}2$.** Un errore doppio pesa 2,5 volte, e spegnere altro costa 5 volte più che lasciare un po' di
  sibilante. Con $q=2$ e costi uguali la quota è $p$ stesso: un dubbio del 10 % toglie già il 10 % della riduzione a una vocale o a una
  /t/. Prudenza ed esponente si scelgono su voci mai usate per addestrare con [`zn/judge.py`](../../Research/Python/zn/judge.py) `--tune`, che applica
  le regole del motore ai livelli di banda.
- **Il logit va tarato.** Le scene di addestramento sono piene di inizi e di casi difficili: la rete impara probabilità giuste nell'ordine, non nel
  valore. Per ogni ritardo una retta adattata su voci ordinarie, $\text{logit}'=\alpha\,\text{logit}+\beta$ (Platt 1999), le trasforma in vere
  probabilità, e all'esportazione entra nei pesi. Così una sola prudenza vale per ogni ritardo e per ogni rete.

### 4.1 Una stima prudente va allargata

Il livello atteso è la stima migliore in media quadratica, e una stima così è **timida**: meno sa, più resta vicina alla media. Se i
livelli delle S di una voce hanno varianza $\sigma_v^2$ e la stima ha errore $\sigma_e^2$, le stime hanno varianza solo
$\sigma_v^2-\sigma_e^2$. Le S forti risultano troppo piano, quelle deboli troppo forte, e il de-esser le uniforma meno di quanto
dovrebbe. Con $u$ = livello solito delle S di questa voce (media bayesiana, §2) si usa

$$\mu'=u+\min\!\Big(2,\ \frac{1}{1-\sigma_e^2/\sigma_v^2}\Big)\,(\mu-u),\qquad \sigma_e=\frac{\pi}{\sqrt3}\,s,\quad\sigma_v=3{,}9\ \text{dB}$$

Il fattore dipende dall'incertezza dichiarata dalla rete: una rete più sicura viene corretta meno, da sola. Nei primi 12–30 ms, se la
presenza è netta, il livello non scende sotto $u$: una S appena cominciata vale almeno quanto una S solita di quella voce.

### 4.2 Il riferimento di voce

"Quanto è forte una S" si misura contro le vocali attorno. Su 1136 sibilanti di 10 voci di validazione (`zn/judge.py --voice`) la media in dB se
ne discosta di 2,8 dB (PTDB) e 3,1 dB (VCTK) rms; la media di **potenza** dell'ultimo secondo di 1,8 e 2,4 dB. Una pausa non dice nulla sulla voce: il
livello sentito per ultimo resta, con il peso di 30 ms, finché la voce non torna.

### 4.3 Gli attacchi secchi

Una /t/ lunga e soffiata assomiglia a una S per spettro e livello. Ciò che la tradisce è come comincia: silenzio prima (25–6 ms prima, oltre
18 dB sotto la voce) e una salita di oltre 14 dB in 4 ms. Non è una prova, quindi vale un **dubbio**: il logit perde $D\,a\,e^{-t/30\,\text{ms}}$, con
$a\in[0,1]$ la forza dell'attacco, $t$ il tempo trascorso e $D$ regolato da Transient Protection (3 al valore di serie, 60 %; 0 a zero). La rete distingue da sola
quasi tutte le /t/; il danno che resta viene da poche /t/ lunghe e soffiate (6 su 58 fanno il 99 % del totale), che cominciano come una S più a lungo dei 5 ms che
si possono aspettare. Con la rete Studio, che le sente finire, il problema non esiste. Prudenza e dubbio si scelgono **sull'audio** dopo ogni nuova rete
([`neural_tune.py`](../../Research/Python/neural_tune.py)): i primi 10 ms più ridotti tra le coppie che non toccano nient'altro più di Classic.

### 4.4 I fischi

De-Whistle cerca picchi stretti, e ne trovano anche le /f/ e le /t/ soffiate. Con Neural i tagli si aprono solo quanto la rete sente una sibilante nell'istante che li
incontra.

**Verifica prima dell'addestramento vero**, con reti di prova da pochi minuti di processore ([`neural_modes.py`](../../Research/Python/neural_modes.py)): 4 voci mai usate per
addestrarle, una per traccia, 12 frasi ciascuna, audio elaborato dal motore vero, soglia cercata perché le sibilanti perdano 3 dB in ogni caso.

| | primi 10 ms | /t/ | /f th/ | vocali | S forti e deboli |
|---|---|---|---|---|---|
| Classic, 5 ms | −0,96 dB | −0,065 dB | −0,074 dB | −0,045 dB | 6,8 dB |
| Neural, 5 ms | −2,23 | −0,061 | −0,035 | −0,050 | 5,6 |
| Classic, Zero Latency | −0,55 | −0,058 | −0,074 | −0,042 | 6,8 |
| Neural, Zero Latency | −1,80 | −0,059 | −0,039 | −0,048 | 5,8 |
| Classic, 15 ms | −1,47 | −0,069 | −0,074 | −0,052 | 6,9 |
| Neural, 15 ms | −2,29 | −0,036 | −0,028 | −0,051 | 5,4 |
| Studio | −2,54 | −0,015 | −0,024 | −0,059 | 5,3 |
| Classic, High Quality | −0,96 | −0,065 | −0,065 | −0,045 | 6,6 |
| Neural, High Quality | −2,13 | −0,053 | −0,030 | −0,051 | 5,4 |
| Classic, S Leveler + De-Whistle | −1,41 | −0,098 | −0,050 | −0,075 | 5,1 |
| Neural, S Leveler + De-Whistle | −2,48 | 0,000 | −0,018 | −0,063 | 4,7 |
| Studio, S Leveler + De-Whistle | −2,52 | −0,003 | +0,053 | −0,064 | 5,3 |
| Classic, Listen Ahead | −1,60 | −0,112 | −0,056 | −0,074 | 5,0 |
| Neural, Listen Ahead | −2,04 | −0,027 | +0,004 | −0,080 | 4,6 |

Su 81 misure in 9 modi, contro Classic: 46 migliori, 31 uguali entro il rumore, 4 peggiori di poco oltre il margine, nessuna a 5 ms, 15 ms, High Quality e Zero Latency:
distanza tra le voci con Listen Ahead 1,6 contro 1,3 dB; fischi con Studio 44 contro 41 % e con Studio e S Leveler 14 contro 11 % (4 sibilanti su 132 ciascuno); S forti e deboli con
Studio e S Leveler 5,3 contro 5,2 dB.

Tutto il resto della catena è quella di sempre: adattività, guardia dell'intelligibilità in forma chiusa (ZIG), limiti.

## 5. La funzione di costo: ogni risposta paga solo i suoi errori

La rete non sa quale soglia sceglierà l'utente. Il costo misura l'errore della riduzione in dB su **tutte** le soglie, ed è diviso in parti,
una per ogni cosa che la rete dice. Con $z\in\{0,1\}$ e $\lambda$ la verità, $E_T(\mu,s)=s\ln(1+e^{(\mu-T)/s})$ e
$\varphi(x)=12(1-e^{-x/12})$ (oltre una certa riduzione intervengono Range e guardia):

$$\mathcal L_p=\sum_\tau\omega_\tau\int\Big[z\,\big|\kappa_p\,\varphi(\bar E_T)-\varphi(\max(0,\lambda-T))\big|^{q}+(1-z)\,e^{c}\big|\kappa_p\,\varphi(\bar E_T)\big|^{q}\Big]dT,
\qquad \kappa_p=\sigma\big(3(\text{logit}\,p-c)\big),\quad q=\tfrac43$$

($c=1{,}5$ sul logit grezzo: lì cade, dopo la taratura, la prudenza del motore)

$$\mathcal L_\Lambda=\sum_{\tau:\,z=1}\omega_\tau\int\Big(E_T(\mu,s)-\max(0,\lambda-T)\Big)^2dT$$

La barra su $\bar E_T$ dice che lì il livello è preso così com'è: nessun gradiente passa da $\mu$ e $s$.

**Perché separarli.** Se il costo della decisione passa anche dal livello, il livello paga i dubbi sulla presenza. Fuori dalle sibilanti una rete
incerta lo abbassa per cautela (nella prima prova i primi 3 ms di ogni S erano stimati 3,9 dB troppo piano); dentro, se la quota $\kappa_p$ è 0,7, la
risposta più economica è un livello da 1,1 a 1,6 dB troppo alto. Il livello è "quanto forte, **se** è una S", e basta.

**Proposizione 4 (non si può vincere barando).** $\mathcal L_\Lambda$ è propria: per ogni $T$ l'errore quadratico atteso è minimo quando
$E_T(\mu,s)=\mathbb E[\max(0,\Lambda-T)]$, e la funzione $T\mapsto\mathbb E[\max(0,\Lambda-T)]$ determina tutta la distribuzione, perché la sua derivata
seconda in $T$ è la densità di $\Lambda$. Una rete che sbaglia il meno possibile per tutte le soglie deve quindi conoscere l'intera distribuzione, non una
risposta comoda. Il quadrato è necessario: con $q=4/3$ la scala più economica sarebbe metà di quella vera (verificato con integrazione numerica).

È la stessa identità con cui dai prezzi delle opzioni si ricava la densità di un titolo (Breeden e Litzenberger 1978): qui la
"scadenza" è la fine della S e lo "strike" è la soglia.

**Il peso dell'udibile.** $\omega_\tau$ cresce con il livello della banda alta in quell'istante (10 dB = un fattore 2), è 2,5 volte
più grande nei primi 14 ms di ogni sibilante, 3 volte sugli scoppi e 2 sulle fricative morbide: un errore dove non c'è nulla da
sentire non insegna nulla.

**Una S comincia 4 ms prima della sua etichetta.** L'etichetta segna la metà della salita, e nessuno sa dire al millisecondo dove una S comincia. Una rete a cui lo
si chiede risponde con un dubbio, e quel dubbio costa i primi millisecondi di ogni sibilante: con 13 ms di suono già sentiti, all'inizio dava ancora
$p=0{,}7$. Contando come sibilante anche gli ultimi 4 ms prima, dove il rumore sta già salendo e un guadagno che si muove non si sente, il dubbio sull'*istante* cade
prima dell'inizio e resta solo quello che conta: *se* è una sibilante. Non vale dopo una /t/, una /k/ o una /f/ ("cats", "books"): lì suona il loro rumore, forte, e va
lasciato stare; in quel caso la S comincia dove comincia. Misurato su due reti di prova uguali in tutto il resto: primi 10 ms da −2,15 a −2,29 dB a
5 ms di latenza, da −1,97 a −2,12 a latenza zero; scoppi e vocali uguali entro 0,01 dB.

**Una S si sente o non si sente tutta intera.** Sotto un rumore di fondo i primi millisecondi, i più deboli, spariscono per primi: giudicati uno per uno
insegnerebbero che in una stanza rumorosa le S cominciano tardi. La domanda "si sente?" si fa sull'energia dell'intera sibilante.

Termini ausiliari: entropia incrociata su $p$, verosimiglianza logistica di $\lambda$ (tiene $s$ calibrato), spettro, classe del suono, quota per banda.

## 6. Una rete per ogni latenza

La pila di convoluzioni dilatate è causale e ha una memoria di circa mezzo secondo. L'istante $\tau=m-k$ di cui parla dipende solo
dall'ultimo strato, che ha un insieme di pesi per ogni ritardo $k$ da −2 a 28 ms. Con lookahead $L$, rampa $A$ e passo di 1 ms,
il motore sceglie il più grande $k$ per cui

$$(k+1)\,\Delta+A\le L$$

cioè spende in certezza tutta la latenza meno la rampa. Con $L=0$ usa $k=-1$: la rete risponde sul millisecondo che sta per
arrivare. Un solo addestramento serve Zero Latency, 5 ms, 15 ms e i modi STFT.

Il passo della rete:

$$(a,b)=W_0h[t-2d]+W_1h[t-d]+W_2h[t]+c,\qquad h'[t]=h[t]+a\cdot\tfrac12\Big(1+\frac{b}{1+|b|}\Big)$$

La porta è razionale: nessun esponenziale, stessi bit su ogni processore.

**Un rivelatore per tutte le bande.** Davanti alla rete, un piccolo filtro guarda cinque bande vicine per tre millisecondi, con gli stessi pesi per ognuna
delle 22 bande: ciò che impara sul rumore di una voce a 6 kHz vale per un'altra a 8 kHz.

**Due velocità.** Una memoria lunga non ha bisogno del dettaglio del millisecondo. Dopo tre strati veloci (memoria 14 ms) una pila lenta fa un passo ogni
4 ms, quindi costa un quarto per strato e può essere più larga; per ogni canale e per ognuno dei 4 millisecondi che seguono risponde con una scala e una
somma, e il contesto dice al dettaglio come va letto:

$$h[t]\leftarrow h[t]\Big(1+\frac{s[t]}{1+|s[t]|}\Big)+a[t]$$

Seguono altri tre strati veloci. La rete dal vivo fa circa 123 000 moltiplicazioni per millisecondo e per canale, con istruzioni SSE2.

**Rete Studio.** Stessa struttura, più larga, con finestre centrate: sente 158 ms prima e 158 ms dopo l'istante di cui parla. Serve a
Listen Ahead e fa da insegnante alla rete dal vivo.

## 7. Perché l'addestramento è veloce

| Scelta | Effetto |
|---|---|
| Il suono entra una volta sola nel front-end del plugin (il C++ stesso) e resta come 22 livelli da un byte per millisecondo | un'ora di voce = 109 MB; tutto il materiale (18 ore) in 2 GB, dentro la scheda video; nessuna lettura, decodifica o trasformata durante l'addestramento |
| Un livello in dB è il logaritmo di una potenza: equalizzare = sommare una curva, comprimere = sommare un numero, mescolare = sommare potenze, riverberare = convolvere con esponenziali | ogni scena è nuova e costa pochi millisecondi di scheda video |
| Nessuna ricorrenza: solo convoluzioni | un'intera scena in parallelo; le ricorrenze del riverbero si calcolano in $\log_2T$ raddoppi |
| Ogni convoluzione è un prodotto di matrici: i tre istanti della finestra affiancati, per i pesi | le unità tensoriali della scheda, che una convoluzione stretta a una dimensione non usa |
| Porta e finestra sono operazioni uniche, con la derivata scritta a mano | in una rete stretta il tempo va in letture e scritture di memoria, non in moltiplicazioni: metà dei passaggi |
| Le scene si preparano mentre la scheda calcola le precedenti | stesse scene, stesso ordine, pesi finali uguali bit per bit; la scheda lavora per l'84 % del tempo (rete Studio) e il 94 % (dal vivo) |
| Tutti i 13 ritardi imparano a ogni passo, ognuno letto ogni pochi millisecondi (istanti vicini insegnano quasi lo stesso) | il prezzo di tre ritardi |
| Muon (Jordan 2024) sulle matrici interne, a gruppi di uguale forma; AdamW sul resto; tasso dritto a zero sul **tempo** e non sui passi; il processore non aspetta mai la scheda | la durata è quella scelta, al secondo |
| Le finestre si scelgono attorno a sibilanti, scoppi e fricative | quasi ogni millisecondo visto insegna qualcosa |
| La rete Studio, che sente il futuro, dice che cosa ha sentito nelle voci senza trascrizione, dubbi compresi | un migliaio di voci in 17 lingue |

**Misurato sulla RTX 2060** (24 dicembre 2026, 60 passi per rete a grandezza vera): 76 ms a passo la rete Studio, 114 ms quella dal vivo (prima delle tre righe sul calcolo
erano 172 e 229). In 21 minuti fanno circa 7000 e 6400 passi, 120 e 260 ore di scene. Attorno, 56 secondi: caricamento 6, ascolto delle voci senza etichette 10, otto
giudizi 40. In tutto 21,9 minuti, più i 41 secondi della prova generale che li precede. Al massimo 4,0 GB di memoria della scheda.

**Contro le sorprese.** Un solo giudice ([`zn/judge.py`](../../Research/Python/zn/judge.py)) applica le regole del motore e sceglie i pesi durante l'addestramento; l'ultimo giudizio
cade sempre sull'ultimo passo. Prima di ogni giudizio le statistiche delle normalizzazioni si rimisurano per i pesi mediati. Un gradiente corrotto salta un
passo e non rovina nulla. L'addestramento non parte se la scheda è occupata. La rete Studio insegna solo se è abbastanza brava sulle voci di validazione.

**Che cosa insegna la rete Studio.** Provato prima dell'addestramento vero, con la rete Studio di prova sulle voci di validazione, dove le etichette ci sono:

- *Il logit va tarato prima.* Dove dice "metà e metà" una sibilante c'è nel 28–30 % dei casi: le scene di addestramento sono piene di inizi. Con la retta di §4 nel 48 %.
- *Conta solo ciò che è certo.* Tra le sibilanti che scrive più corte di 40 ms quasi una su due non lo è (/t/ soffiate, /f/); tra quelle oltre 70 ms, una su quaranta. Valgono
  quelle di almeno 30 ms con probabilità media di almeno 0,8: restano 94 vere su 100 e le false scendono dal 6,9 al 2,9 %. Le altre non si giudicano.
- *Dove un'etichetta c'è, comanda lei.* Farne la media con ciò che ha sentito la rete Studio insegna ogni sua /t/ sbagliata come mezza sibilante.
- *Una sibilante coperta dal rumore della scena non si insegna come presente.*

Senza queste regole una rete dal vivo di prova peggiorava (punteggio 0,859 contro 0,795 di quella senza insegnante; il minore è il migliore), proprio su /t/ e primi 10 ms. Con
le regole è alla pari sulle voci note (0,812, dentro il rumore tra una prova e l'altra) e sente meglio quelle di altre raccolte: nelle letture LibriVox, a latenza zero, 5 ms
dopo l'inizio agisce per 0,65 invece di 0,61 e perde il 2,2 % delle sibilanti invece del 2,7 %. Quest'ultimo confronto è giudicato dalla rete Studio stessa.

I termini d'incrocio tra due suoni mescolati si annullano in media dentro una banda e un millisecondo; il rumore di fondo e la coda della stanza
fluttuano come un rumore in bande così strette. Il giudizio finale è sempre sull'audio, con il plugin vero.

## 8. Materiale

| Insieme | Uso | Licenza |
|---|---|---|
| PTDB-TUG, 10 voci di addestramento, foni allineati | etichette | ODbL 1.0 |
| VCTK, 96 voci, frasi 1–24 allineate (1300 frasi); le altre senza etichette | etichette e rete Studio | CC BY 4.0 |
| LibriVox, 731 lettori in 17 lingue, italiano compreso, 12 s ciascuno | rete Studio | pubblico dominio |
| TSP, 24 voci | rete Studio | tipo BSD |
| VocalSet, 14 cantanti: vocali, e brani **con parole** in italiano, latino e inglese | negativi; rete Studio | CC BY 4.0 |
| DNS Challenge 5, parte Freesound; FSD50K, solo clip CC0: piatti, sonagli, chiavi, cerniere, carta, pioggia | rumori | CC0 |

Mai usati per addestrare o scegliere: PTDB F03 M03 F06 M06 F09 M09, VCTK p226 p229 p237 p248 p251 p294 p311 p335, i cantanti
female7–9 e male9–11, vocadito, i cori, MUSDB18. Le reti si scelgono su F05 M05 F08 M08 e su 6 altre voci VCTK (che leggono le stesse 24 frasi delle voci VCTK
di addestramento; le frasi PTDB sono diverse).

**Etichette.** L'allineatore lavora a passi di 5 ms e mette un inizio su quattro a più di 5 ms da dove il rumore comincia. Ogni limite viene rimesso dove
la banda da 3 kHz in su passa a metà strada, in dB, tra il corpo della sibilante e ciò che la circonda, seguendola dal corpo verso l'esterno
([`sharpen_labels.py`](../../Research/Python/sharpen_labels.py)); vicino a un altro rumore (uno scoppio, una /f/) si sposta al massimo di 8 ms.

## 9. Limiti

- **Affricate.** Una /ch/ o una /j/ comincia come una /t/ soffiata: le reti di prova ne riconoscono metà o poco più (Classic quattro quinti), ma a pari lavoro le riducono
  quanto o più di Classic (−1,1 e −1,4 dB con Neural e Studio contro −0,9).
- **Fischi dentro una S.** Con un guadagno solo per tutta la S lo spettro resta com'era: fischia il 44 % delle S lunghe (46 % nell'originale, 38 % con Classic, che segue il
  livello istante per istante e ne attenua qualcuno). De-Whistle le porta al 17,5 % con entrambi. Provato senza effetto: centro dei tagli sullo spettro misurato.

- Prove d'ascolto non fatte: qui si parla di misure.
- Le etichette vengono da un allineamento automatico, rimesso sul suono. Dopo una vocale nove inizi su dieci cadono entro 10 ms da quello acustico; dentro un
  gruppo come /ts/ o /ks/ l'inizio della S non è un istante preciso.
- Con 5 ms di latenza il livello finale di una S che comincia è una previsione: l'errore residuo è fisico, non della rete.
- Non ho trovato in letteratura un de-esser che usi il valore atteso della curva di compressione sotto una distribuzione prevista
  dalla rete. È l'esito di una ricerca limitata, non una prova di novità.
