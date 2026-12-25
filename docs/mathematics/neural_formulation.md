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

**La voce non è ciò che suona sempre.** $r$ è una media dei suoni vicini al livello più alto sentito, e quel livello calava di 4 dB al
secondo anche mentre nessuno cantava: in una pausa lunga il ronzio della stanza diventava "la voce", e la prima S della strofa seguente
sembrava enorme. Ora ogni suono conta quanto è credibile che sia la voce. Con $n$ il livello totale lisciato su 20 ms e $q$ quello della
stanza, che scende subito al livello più basso sentito e risale di 2 dB al secondo (−60 dBFS finché non si sa nulla):

$$c=\max\big(\sigma(n-q-10),\ \sigma(n-r+18)\big)\cdot\max\big(0{,}05,\ \sigma(\tfrac12(n-r+15+6u))\big),\qquad u=\frac{T_0}{c_\text{sentito}+T_0}$$

Il primo fattore chiede che il suono spicchi di 10 dB dalla stanza, oppure che non sia molto più debole della voce (un mix non ha pause); il secondo dà un
ventesimo del peso a ciò che sta oltre 15 dB sotto la voce nota, 21 finché se ne è sentita poca: rumori di bocca, rientro delle cuffie. Se nessuna voce è mai stata
sentita e un suono debole insiste per un quarto di secondo, quello è la voce, anche a −70 dBFS. Il livello più alto cala solo mentre qualcosa conta, e una media
rimasta 25 dB sotto il suono più forte si dimentica, perché non era una voce. Quanto perde la prima S dopo una pausa (8 voci VCTK, "Six spoons of fresh snow peas",
motore e reti di prova di prima → di adesso):

| Pausa, ronzio | Neural | Studio | Neural, S Leveler | Studio, S Leveler |
|---|---|---|---|---|
| 0,5 s, −60 dBFS | −2,3 → −2,5 dB | −1,9 → −1,9 dB | −2,0 → −3,5 dB | −2,1 → −3,1 dB |
| 15 s, −50 dBFS | −6,3 → −2,3 | −5,8 → −1,4 | −13,9 → −3,0 | −10,4 → −2,2 |
| 15 s, −60 dBFS | −5,2 → −2,4 | −5,7 → −1,8 | −11,0 → −3,3 | −11,4 → −3,0 |
| 40 s, −60 dBFS | −4,9 → −2,5 | −5,7 → −1,8 | −10,2 → −3,5 | −12,5 → −3,0 |

Dopo 15 s di canto in cuffia a −60 dBFS il livello della voce sbaglia di 5,6 dB invece di 38; dopo 15 s di rumori veri, di 1,3 invece di 27. All'inizio
di una registrazione è giusto entro 3 dB dopo 0,6 s invece di 3,6. Il prezzo: una voce che cala di colpo di 20 dB viene seguita in 7 s invece di 6, una
che cala di 30 dB in oltre 15 invece di 9; dal rientro delle cuffie non si distingue.

Il materiale di addestramento è stato estratto di nuovo con questa regola: bande ed etichette identiche al byte, ma il 2–5 % delle sibilanti
etichettate aveva il livello della voce sbagliato di oltre 10 dB.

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

Con le reti definitive: Neural da −2,71 (32 kHz) a −3,18 (192 kHz), Studio da −2,69 a −3,23. Lo scarto che resta alle frequenze alte è lo stesso di Classic. Il decimo di dB che manca a Neural a 44,1 kHz non viene dalla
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
- **$q=4/3$ e $c_1/c_0=e^{-2{,}4}=0{,}09$.** Un errore doppio pesa 2,5 volte, e spegnere altro costa 11 volte più che lasciare un po' di
  sibilante. Con $q=2$ e costi uguali la quota è $p$ stesso: un dubbio del 10 % toglie già il 10 % della riduzione a una vocale o a una
  /t/. Prudenza ed esponente si scelgono su voci mai usate per addestrare con [`zn/judge.py`](../../Research/Python/zn/judge.py) `--tune`, che applica
  le regole del motore ai livelli di banda.
- **Il logit va tarato.** Le scene di addestramento sono piene di inizi e di casi difficili: la rete impara probabilità giuste nell'ordine, non nel
  valore. Per ogni ritardo una retta adattata su voci ordinarie, $\text{logit}'=\alpha\,\text{logit}+\beta$ (Platt 1999), le trasforma in vere
  probabilità, e all'esportazione entra nei pesi. Così una sola prudenza vale per ogni ritardo e per ogni rete.

### 4.1 L'inizio di una S

Il livello atteso è la stima migliore in media quadratica. Con $u$ = livello solito delle S di questa voce (media bayesiana, §2), nei primi 12–30 ms, se la presenza
è netta, non scende sotto $u+2$ dB: una S appena cominciata vale almeno quanto una S solita di quella voce, e un po' di più, perché finché la presenza è ancora in dubbio
della riduzione ne arriva solo una quota.

Il margine si sceglie **S per S**, non sulla media dei primi 10 ms: la media premia anche un margine che schiaccia l'inizio delle S deboli. La misura è lo scarto rms tra primi 10 ms e
resto della stessa S: 3,23 dB con Classic, 1,91 con Neural, 1,36 con Studio. [`neural_tune.py`](../../Research/Python/neural_tune.py) sceglie insieme prudenza, dubbio e margine per ogni rete.
Vale solo per la soglia: S Leveler vuole la stima com'è.

**Una regola tolta.** Una stima prudente è timida: meno sa, più resta vicina alla media, quindi le S forti risultano troppo piano e quelle deboli troppo forte. Con le reti di prova conveniva
allargarla attorno a $u$ di $1/(1-\sigma_e^2/\sigma_v^2)$. Le reti vere sbagliano il livello di 2,7 dB dopo 10 ms, 1,9 dopo 30 e 1,3 dopo 50; allargate sbagliavano di 4,2, 3,1 e 2,1.
Senza la regola aumentano l'energia delle S trattata (92,2 % contro 90,7) e l'uniformità di S Leveler (4,5 dB contro 5,1 di Classic).

### 4.2 Il riferimento di voce

"Quanto è forte una S" si misura contro le vocali attorno. Su 1136 sibilanti di 10 voci di validazione (`zn/judge.py --voice`) la media in dB se
ne discosta di 2,8 dB (PTDB) e 3,1 dB (VCTK) rms; la media di **potenza** dell'ultimo secondo di 1,8 e 2,4 dB. Una pausa non dice nulla sulla voce: il
livello sentito per ultimo resta, con il peso di 30 ms, finché la voce non torna. Prima che si senta una voce vale la media in dB più 1,5 dB, di quanto le due medie
differiscono sulle stesse voci. La soglia si misura da 9,2 dB sotto quella media con Neural e da 10,5 con Studio: così, con le impostazioni di serie, le sibilanti di dieci voci
perdono quanto con Classic (4,1 dB), e una soglia vuol dire lo stesso con ogni motore. S Leveler ha una misura sua; con Neural e Studio, dopo 300 ms in cui nulla arriva a 22 dB sotto la voce, smette di ascoltare (numeri in §2).

### 4.3 Gli attacchi secchi

Una /t/ lunga e soffiata assomiglia a una S per spettro e livello. Ciò che la tradisce è come comincia: silenzio prima (25–6 ms prima, oltre
18 dB sotto la voce) e una salita di oltre 14 dB in 4 ms. Non è una prova, quindi vale un **dubbio**: il logit perde $D\,a\,e^{-t/30\,\text{ms}}$, con
$a\in[0,1]$ la forza dell'attacco, $t$ il tempo trascorso e $D$ regolato da Transient Protection (1,5 al valore di serie, 60 %; 0 a zero). La rete distingue da sola
quasi tutte le /t/; il danno che resta viene da poche /t/ lunghe e soffiate (6 su 58 fanno il 99 % del totale), che cominciano come una S più a lungo dei 5 ms che
si possono aspettare. Con la rete Studio, che le sente finire, il problema non esiste. Se prima dell'attacco c'è il nulla digitale (oltre 70–85 dB sotto la voce) il suono è
stato tagliato lì, e l'attacco non dice niente: nessun dubbio. Prudenza e dubbio si scelgono **sull'audio** dopo ogni nuova rete
([`neural_tune.py`](../../Research/Python/neural_tune.py)): l'inizio più simile al resto, S per S, tra le scelte che non toccano nient'altro più di Classic.

### 4.4 I fischi

De-Whistle cerca picchi stretti, e ne trovano anche le /f/ e le /t/ soffiate. Con Neural i tagli si aprono solo quanto la rete sente una sibilante nell'istante che li
incontra.

Chi deve sapere *dove* suona una S (eventi, De-Whistle, S Leveler) usa una prudenza minore, $e^{-0{,}8}$: con quella della soglia un attimo di dubbio spezza la S in due, e un errore lì
costa poco, perché un suono che non è una S è più debole del livello chiesto a S Leveler. Su 14 voci, con S Leveler e De-Whistle: S di una voce più vicine tra loro (5,0 dB contro 5,3) e, con
Listen Ahead, il 10,5 % di S lunghe che fischiano invece del 14,9.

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
| Un livello in dB è il logaritmo di una potenza: equalizzare = sommare una curva, comprimere = sommare un numero, chiudere un gate = sottrarne uno grande, mescolare = sommare potenze, riverberare = convolvere con esponenziali | ogni scena è nuova e costa pochi millisecondi di scheda video |
| Nessuna ricorrenza: solo convoluzioni | un'intera scena in parallelo; le ricorrenze del riverbero si calcolano in $\log_2T$ raddoppi |
| Ogni convoluzione è un prodotto di matrici: i tre istanti della finestra affiancati, per i pesi | le unità tensoriali della scheda, che una convoluzione stretta a una dimensione non usa |
| Porta e finestra sono operazioni uniche, con la derivata scritta a mano | in una rete stretta il tempo va in letture e scritture di memoria, non in moltiplicazioni: metà dei passaggi |
| Le scene si preparano mentre la scheda calcola le precedenti | stesse scene, stesso ordine, pesi finali uguali bit per bit; la scheda lavora per l'84 % del tempo (rete Studio) e il 94 % (dal vivo) |
| Tutti i 13 ritardi imparano a ogni passo, ognuno letto ogni pochi millisecondi (istanti vicini insegnano quasi lo stesso) | il prezzo di tre ritardi |
| Muon (Jordan 2024) sulle matrici interne, a gruppi di uguale forma; AdamW sul resto; tasso dritto a zero sul **tempo** e non sui passi; il processore non aspetta mai la scheda | la durata è quella scelta, al secondo |
| Le finestre si scelgono attorno a sibilanti, scoppi e fricative | quasi ogni millisecondo visto insegna qualcosa |
| La rete Studio, che sente il futuro, dice che cosa ha sentito nelle voci senza trascrizione, dubbi compresi | un migliaio di voci in 17 lingue |

**L'addestramento ufficiale** (25 dicembre 2026, RTX 2060): 22 minuti e 36 secondi, prova generale di 42 secondi compresa. Rete Studio 7443 passi da 71 ms, rete dal vivo 6631 da 110 ms:
127 e 272 ore di scene (prima delle tre righe sul calcolo un passo durava 172 e 229 ms). Al massimo 4,1 GB di memoria della scheda.

| Voci di validazione | F1 | errore sul livello dopo 10 e 30 ms |
|---|---|---|
| Studio | 0,965 (PTDB), 0,954 (VCTK) | 1,6 e 1,4 dB; 1,8 e 1,9 |
| Dal vivo, latenza zero | 0,943, 0,926 | 3,0 e 2,1; 2,9 e 2,3 |
| Dal vivo, 5 ms | 0,948, 0,930 | 2,7 e 2,0; 2,7 e 2,1 |
| Dal vivo, 15 ms | 0,957, 0,938 | 2,3 e 1,6; 2,4 e 1,7 |

**La scelta della rete.** Il punteggio dei controlli premiava la media dei primi 10 ms senza limite, e preferiva la rete dal vivo del passo 4976 a quella finale, che riconosce meglio (F1 +0,011), stima
meglio il livello e tocca meno la vocale prima della S. Ora conta lo scarto S per S tra inizio e resto (§4.1): la finale vince a tutte le latenze, ed è quella nel plugin.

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

**Dietro un gate.** Una voce passata da un noise gate, o montata a mano, ha pause a zero e suoni che partono di colpo. Nel parlato naturale ciò che parte di colpo dal
silenzio è una /t/, e le reti di prova l'avevano imparato troppo bene. Ora il 6 % delle scene passa da un gate con soglia, tenuta, chiusura e profondità a caso, e un altro 6 %
ha una pausa azzerata fino a −20…+8 ms dall'inizio di un suono: S, /t/, /f/ o vocale, altrimenti la rete imparerebbe che dopo il nulla c'è sempre una S. Quota della
riduzione sulle S e sulle /t k p/ di validazione, con i 400 ms prima azzerati fino al loro inizio, reti di prova di uguale grandezza:

| | S com'è | S dopo il taglio | scoppi com'è | scoppi dopo il taglio |
|---|---|---|---|---|
| dal vivo, senza queste scene | 0,80 | 0,09 | 0,0135 | 0,0003 |
| dal vivo, con | 0,81 | 0,64 | 0,0120 | 0,0095 |
| Studio, senza | 0,85 | 0,56 | 0,0161 | 0,0056 |
| Studio, con | 0,84 | 0,81 | 0,0157 | 0,0162 |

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

## 9. Risultati sulle voci di prova

Sei parlanti e sei cantanti mai usati per addestrare, scegliere o tarare; 12 frasi per voce, impostazioni di serie, contro la 0.5.0
([Neural](../../Research/Reports/engine_neural.md), [Studio](../../Research/Reports/engine_studio.md)).

| dB, salvo dove indicato | 0.5.0 (Classic) | Neural | Studio |
|---|---|---|---|
| Primi 10 ms di una S | −0,97 | **−3,01** | **−3,48** |
| Energia delle S che perde almeno 1 dB | 73 % | 82 % | **87 %** |
| /t/ | −0,058 | −0,067 | −0,050 |
| /f th/ | −0,055 | −0,021 | **−0,001** |
| Vocali sopra 3 kHz | −0,062 | −0,055 | −0,088 |
| S forti e deboli della stessa voce, distanza | 7,3 | 7,1 | **6,1** |
| Voci diverse, distanza tra le mediane | 6,2 | 5,1 | 5,1 |
| S lunghe che fischiano | 36 % | 37 % | 38 % |
| *S Leveler + De-Whistle*: S forti e deboli | 6,5 | 5,7 | **5,3** |
| *S Leveler + De-Whistle*: /t/ | −0,153 | −0,039 | −0,047 |
| *S Leveler + De-Whistle*: S che fischiano | 19 % | 15 % | **13 %** |

Su 109 misure che possono migliorare o peggiorare, in sei impostazioni: Neural 55 migliori, 49 uguali, 5 peggiori; Studio 59, 44 e 6. Neural non ne ha di peggiori con le impostazioni di serie. Le
peggiori: /t/ a latenza zero (−0,059 contro −0,034 dB), S Leveler a 5 ms e a latenza zero tra voci diverse (1 dB in più), fischi in High Quality (+2 punti); con Studio, vocali (−0,088
contro −0,062) e fischi (+2 punti). Per questo il motore di serie resta Classic.

**Contro altri otto de-esser, a pari lavoro** (3 dB tolti alle S di quattro voci di taratura, misurato su sei voci di prova, [`rivals.md`](../../Research/Reports/rivals.md)):

| | Primi 10 ms | Inizio contro resto, S per S | /t/ | /f th/ | S forti e deboli | Latenza |
|---|---|---|---|---|---|---|
| Classic | −0,56 | 2,60 | −0,07 | −0,04 | 7,9 | 5 ms |
| Neural | −1,83 | 1,70 | −0,09 | −0,01 | 7,4 | 5 ms |
| Neural, latenza zero | −1,41 | 1,96 | −0,09 | −0,01 | 7,8 | 0 |
| Neural, 15 ms | −1,88 | 1,54 | −0,09 | −0,01 | 7,0 | 15 ms |
| Studio | **−2,12** | **1,24** | −0,08 | **0,00** | **6,8** | 166 ms |
| Il migliore degli altri | −1,87 (ERA 6, 43 ms) | 1,70 (soothe2, 43 ms) | −0,23 (Airwindows) | −0,07 (Airwindows) | 7,3 (RX 12 Spectral) | |

**A pari lavoro esatto in ogni modalità** (−3 dB sulle stesse S, quattro voci di validazione, nove modalità, [`neural_modes.py`](../../Research/Python/neural_modes.py)): su 81 misure contro
Classic 43 migliori, 35 uguali, 3 peggiori (/f th/ con S Leveler e De-Whistle dal vivo, fischi con Studio e S Leveler). Primi 10 ms: 5 ms −2,57 dB (Classic −0,96), latenza zero −2,19 (−0,55), 15 ms
−2,53 (−1,47), Studio −2,84.

Nessuno degli altri è vicino in più di una colonna: chi toglie di più all'inizio toglie 0,8–1,6 dB anche alle /t/.

**Resistenza** (quattro voci di validazione, 25 condizioni, soglia che toglie 3 dB alle voci pulite, [`neural_stress.py`](../../Research/Python/neural_stress.py)): con rumore rosa 20 dB sotto la voce
Classic toglie 1,3 dB, Neural e Studio 2,6; con una registrazione 50 dB più bassa 0,9 contro 2,8 e 2,7; con una componente continua 0,7 contro 3,0. /t/ mai oltre −0,09 dB con Neural (Classic fino
a −0,41). Batteria da sola: tempo cambiato di oltre 1 dB 0,00 % con Neural, 0,01 con Studio, 2,3 con Classic.

**Canzoni e cori** ([`music.md`](../../Research/Reports/music.md), [`ensembles.md`](../../Research/Reports/ensembles.md)): su 50 canzoni vere la batteria da sola è presa per sibilanza lo 0,8 % del tempo
(Classic 11,4) e nel mix le S del cantante perdono il doppio (0,83–0,90 dB contro 0,42), con falsi rari come prima (0,10–0,17 % del tempo contro 0,13). Nelle voci doppie *Choir Balanced* con Neural tratta il 60 % del tempo con una S (Classic 23).

## 10. Limiti

- **Affricate.** Una /ch/ o una /j/ comincia come una /t/ soffiata. Con le impostazioni di serie perde 1,8 dB con Neural e 2,2 con Studio (Classic 1,3), contro i 4 di una S.
- **Fischi dentro una S.** Con un guadagno solo per tutta la S lo spettro resta com'era: su 296 S lunghe di 14 voci ne fischia il 39 %, come nell'originale; Classic, che segue il livello
  istante per istante, scende al 34. De-Whistle le porta al 13 % con Neural e al 10 con Studio (Classic 17). Provati senza effetto: centro dei tagli sullo spettro misurato, riduzione che segue
  i picchi interni della S.
- **Dopo il silenzio digitale** (pause tagliate, gate) i primi 10 ms di una S passano con Neural: niente la distingue ancora da una /t/. Poi viene trattata.

- Prove d'ascolto non fatte: qui si parla di misure.
- Le etichette vengono da un allineamento automatico, rimesso sul suono. Dopo una vocale nove inizi su dieci cadono entro 10 ms da quello acustico; dentro un
  gruppo come /ts/ o /ks/ l'inizio della S non è un istante preciso.
- Con 5 ms di latenza il livello finale di una S che comincia è una previsione: l'errore residuo è fisico, non della rete.
- Una voce che cala di colpo di oltre 25 dB viene presa a lungo per un rumore di fondo (§2): per una quindicina di secondi le sue S restano come sono.
- Non ho trovato in letteratura un de-esser che usi il valore atteso della curva di compressione sotto una distribuzione prevista
  dalla rete. È l'esito di una ricerca limitata, non una prova di novità.
