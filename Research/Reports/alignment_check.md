# Controllo delle etichette di fono (PTDB-TUG, allineamento forzato)

4718 frasi, 20 parlanti, 189220 segmenti di fono, 17156 sibilanti. Etichette automatiche (`align_ptdb.py`), non riviste a mano.

## 1. Laringografo (mai usato dall'allineatore)

Quota di istanti sonori a più di 15 ms dai limiti di ogni segmento, su circa 40 frasi per parlante. Due letture: la decisione distribuita con il dataset (prudente) e il segnale del laringografo stesso.

| Classe | Istanti | Sonori (dataset) | Sonori (segnale) |
|---|---|---|---|
| vocali | 141436 | 82.2 % | 87.3 % |
| sonoranti (l r m n w y) | 81124 | 86.0 % | 89.3 % |
| /s sh ch/ | 29137 | 1.7 % | 3.2 % |
| /z zh jh/ | 11792 | 22.5 % | 26.8 % |
| /f th/ | 11291 | 6.5 % | 8.8 % |
| /v dh/ | 8257 | 58.2 % | 64.8 % |
| /h/ | 4448 | 34.4 % | 35.1 % |
| chiusura sorda | 25974 | 11.3 % | 18.9 % |
| rilascio /p t k/ | 5889 | 0.6 % | 2.2 % |
| pausa, silenzio | 695576 | 0.4 % | 0.4 % |
| pausa, respiro o rumore di bocca | 92847 | 1.6 % | 3.3 % |

Distanza tra il punto in cui il segnale del laringografo passa la soglia e il limite etichettato, fricativa sorda accanto a vocale:

| Limite | Casi | Mediana | Metà centrale | Entro 20 ms dalla mediana |
|---|---|---|---|---|
| fine fricativa, la voce riparte | 1101 | +10 ms | +2 … +17 ms | 86 % |
| inizio fricativa, la voce si ferma | 1194 | +3 ms | -6 … +17 ms | 71 % |

## 2. Stabilità (due allineatori addestrati su metà diverse delle frasi)

Stesso numero di sibilanti in 800/800 frasi.

| Limite della sibilante | Casi | Differenza mediana assoluta | Entro 10 ms | Entro 20 ms |
|---|---|---|---|---|
| inizio | 3032 | 0 ms | 94.6 % | 96.2 % |
| fine | 3032 | 0 ms | 95.1 % | 97.7 % |

## 3. A occhio

96 sibilanti a caso, due fogli da 48, spettrogrammi da 0 a 16 kHz con i limiti sovrapposti (esame visivo, non d'ascolto): il suono indicato è al posto giusto in 95 casi, uno è incerto. I limiti cadono sul rumore in 87; negli altri 9, quasi tutti /z/ deboli o affricate deboli, l'inizio è troppo presto di 20-60 ms. Quegli istanti sono esclusi dagli esempi e dalle misure del rilevatore (`zd/ptdb.py`).

## Durate

| Classe | Segmenti | Mediana | 5° – 95° percentile |
|---|---|---|---|
| vocali | 63910 | 74 ms | 15 – 186 ms |
| sonoranti (l r m n w y) | 36905 | 80 ms | 25 – 155 ms |
| /s sh ch/ | 10755 | 91 ms | 47 – 159 ms |
| /z zh jh/ | 6401 | 67 ms | 34 – 151 ms |
| /f th/ | 3992 | 98 ms | 47 – 164 ms |
| /v dh/ | 6474 | 60 ms | 15 – 114 ms |
| /h/ | 2826 | 60 ms | 15 – 125 ms |
| chiusura sorda | 19863 | 60 ms | 17 – 106 ms |
| rilascio /p t k/ | 14713 | 32 ms | 10 – 72 ms |
| pausa, silenzio | 25932 | 315 ms | 5 – 2390 ms |
| pausa, respiro o rumore di bocca | 26538 | 68 ms | 25 – 380 ms |
