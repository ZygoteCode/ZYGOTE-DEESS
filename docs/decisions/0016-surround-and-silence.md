# 0016 — Surround a coppie, e riposo sul silenzio

Data: 2026-12-22.

**Contesto.** Il de-essing dei dialoghi si fa anche su stem e letti multicanale, e tra i prodotti studiati solo soothe3
arriva a 9.1.6. Il motore ZYDA lavora su uno o due canali, con modi stereo pensati per una coppia.

**Decisione.** Il motore non cambia. Il plug-in accetta ogni disposizione discreta fino a 16 canali e la divide
([`ChannelGroups`](../../Source/PluginProcessor/ChannelGroups.h)):
- due diffusori specchiati (L/R, Ls/Rs, le coppie in alto) hanno un motore stereo: *Stereo Mode* e *Stereo Link*
  valgono dentro la coppia, come su una traccia stereo;
- un diffusore senza specchio (il centro) ha un motore mono;
- l'LFE non ha sibilanti: riceve solo la latenza degli altri.

I gruppi non sono collegati tra loro: una S nel centro non deve abbassare i surround. L'editor segue il gruppo con
la sibilante più forte del momento; LEARN PROFILE ascolta il centro, se c'è.

**Riposo.** In una disposizione grande molti canali tacciono. Un motore che ha avuto solo silenzio digitale per la sua
latenza e un secondo in più contiene solo silenzio: smette di lavorare e la sua uscita è il silenzio già presente nel
buffer. Riparte con il livello di voce che aveva, che è meglio di uno decaduto. Lo stesso prima del primo suono: così un
render non dipende da quanti blocchi vuoti l'host ha mandato prima (visto in REAPER con il CLAP), e le impostazioni
caricate dopo l'attivazione valgono senza dissolvenza.

**Verifica.** In 5.1 ogni coppia è identica al bit al plug-in stereo, il centro a quello mono, l'LFE all'ingresso ritardato
(`PluginProcessorTests`).

**Alternativa scartata.** *Un motore solo con N canali e un link globale:* riscrittura del motore, e un link tra tutti i
diffusori è quasi sempre sbagliato per una voce.
