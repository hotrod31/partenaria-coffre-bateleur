# Historique des versions — Coffre Bateleur PartenarIA

Toutes les évolutions notables du coffre-template, du plus récent au plus ancien.

Convention SemVer allégée : `vMAJOR.MINOR.PATCH`
- **MAJOR** : rupture de structure (ex : refonte IAPCRA, ajout d'une couche)
- **MINOR** : nouveau skill embarqué, nouveau template, évolution notable
- **PATCH** : correction ou épuration ciblée sur un skill existant

---

## v2.4.0 — 2026-12-21 — branche `windows`

**Ton coffre arrive avec la voix dans les deux sens : tu dictes, et ton partenaire te lit ses réponses.**

- **`.claude/settings.local.json`** — la dictée de Claude Code est activée par défaut, en français : un appui sur la barre d'espace pour dicter, un second pour envoyer (`"voice": {"enabled": true, "mode": "tap"}`, `"language": "french"`). Une application de dictée à part n'est plus nécessaire. La dictée exige une connexion avec un compte Claude, pas une clé API.
- **`/initialisation`** — l'étape 7b **allume la liseuse** après l'avoir installée, et le rapport de fin explique les deux gestes. La v2.2.0 la laissait éteinte ; l'avertissement sur le texte qui part chez Microsoft est désormais donné de vive voix pendant l'accompagnement. Le bateleur l'éteint avec `/liseuse-off`.
- **`AGENTS.md`** et **`README.md`** — décrivent les deux gestes, et le premier réflexe quand la dictée ne répond pas : le micro dans les réglages du système.

> **Si ton coffre est déjà initialisé** : rien ne change chez toi. Ton coffre n'est plus relié à ce dépôt, et `/initialisation` ne se rejoue pas.

---

## v2.3.0 — 2026-12-18 — branche `windows`

**Une fois initialisé, ton coffre n'a plus de lien avec le dépôt modèle.**

Jusqu'ici, la documentation te disait de récupérer les nouvelles versions par `git pull`. Or un coffre vivant modifie des fichiers que le modèle suit aussi (réglages `.obsidian/`, `3 PROJETS/PROJETS.md`, …) : chaque `git pull` serait parti en conflit sur ton propre contenu. Le coffre se détache donc du dépôt à la fin de l'initialisation.

- **`/initialisation`** — nouvelle **étape 7c** : elle retire le lien vers le dépôt `partenaria-coffre-bateleur`, et **lui seul** — un dépôt que tu aurais relié toi-même n'est pas touché. Le dossier `.git` reste en place : le geste est réversible. Sur un coffre téléchargé en zip, ou déjà détaché, elle ne fait rien ; si elle échoue, l'initialisation continue et le rapport te dit de prévenir Rodrigue.
- **`README.md`** — plus de `git pull`. Les nouvelles commandes t'arrivent par Rodrigue ou depuis ressources.partenaria.fr ; pour comparer ton coffre à une version plus récente du modèle, tu télécharges le nouveau coffre **à côté du tien**, et ton IA fait la comparaison. Le numéro de version écrit à la main dans le README disparaît : `VERSION` fait foi.
- **`.claude/settings.local.json`** — `git pull` n'est plus pré-autorisé.

> **Si ton coffre est déjà initialisé** : Rodrigue coupe le lien avec toi, ou te donne la consigne à passer à ton IA.

---

## v2.2.0 — 2026-12-18 — branche `windows`

**La voix du coffre passe par la liseuse, installée d'office et éteinte.**

L'ancien dispositif vocal — dix commandes `/vocal-*`, deux moteurs (Piper en local, Edge en réseau), une voix par fenêtre — est retiré. Il est remplacé par **la liseuse** : une page, sur ton poste, qui lit les réponses de Claude Code, avec pause, relecture, vitesse, deux voix (Vivienne et Henri) et la réécoute des conversations passées.

- **`/liseuse-pc`** *(nouvelle commande)* — installe la liseuse, dit si elle est allumée, et la répare si besoin. Elle crée pour ton poste **`/liseuse-on`** et **`/liseuse-off`**, qui ne sont pas versionnées : elles portent le chemin de ton Python.
- **`/initialisation`** — l'étape 2b *(choisir sa voix parmi Jessica, Pierre et Siwis)* disparaît ; l'étape 7b **installe la liseuse sans l'allumer**. Si l'installation échoue, l'initialisation continue, et le rapport te renvoie vers `/liseuse-pc`.
- 🔴 **Tant que la liseuse est allumée, le texte lu part chez Microsoft** pour devenir une voix. Elle est donc **éteinte par défaut**, et rien ne l'allume à ta place. Avant un sujet confidentiel : `/liseuse-off`.
- Retirés : `.claude/hooks/` en entier (Piper, Edge, les scripts par fenêtre) et le hook `Stop` de `.claude/settings.local.json`. Le crochet de la liseuse vit dans `~/.claude/settings.json`, hors du coffre.

> **Si ton coffre a déjà la voix `/vocal-*`** : la mise à jour retire les commandes et les scripts. Les modèles Piper déjà téléchargés (`.claude/hooks/piper/voices/*.onnx`, ~70 Mo chacun) ne sont pas suivis par git et restent sur le disque : tu peux supprimer le dossier `.claude/hooks/`. Puis tape `/liseuse-pc`.

---

## v2.1.1 — 2026-10-20 — branche `windows`

**Tes notes ne peuvent plus partir dans un dépôt, même par maladresse. Et le `.env` que la doctrine promettait d'exclure l'est enfin.**

Ton coffre est le clone d'un dépôt public. Un clone descend, il ne remonte pas : rien n'en sort tant que personne ne tape une commande d'envoi, et personne d'autre que l'auteur du template n'a le droit d'écrire dans ce dépôt. Le risque était donc théorique. Mais **« théorique » n'est pas « nul »**, et le jour où un bateleur se crée son propre dépôt, c'est lui qui décide de sa visibilité.

### Les dossiers 0 à 6 n'exposent plus que la doctrine

- **`.gitignore`** — le contenu des sept dossiers du coffre est désormais exclu en bloc, avec une **liste fermée d'exceptions** : les douze fichiers de doctrine du template, nommés un par un. Un `git add -A` tapé sans regarder n'ajoute plus rien de personnel — vérifié sur dix fichiers de test, de la daily note au `.env` en passant par une archive de données.
- 🔴 **`.gitignore` n'a aucun effet sur un fichier déjà suivi par git.** C'est ce qui rend l'exclusion sans danger : les douze fichiers de doctrine restent suivis et **continuent d'arriver par `git pull`**. Contrepartie assumée, écrite dans le fichier : ajouter un *nouveau* fichier de doctrine dans ces dossiers côté template demande désormais de l'inscrire en exception, ou de faire `git add -f`.

### Une promesse qui n'était pas tenue

- 🔴 **`AGENTS.md` dit au bateleur de ranger ses clés API dans un `.env` local, « déjà exclu par `.gitignore` ». Il ne l'était pas.** Aucune des trois branches n'excluait ce fichier — seuls `venv/` et `env/`, qui sont des dossiers Python et n'ont rien à voir. La doctrine affirmait une protection que le fichier n'implémentait pas, ce qui est pire que ne rien promettre. `.env` et `.env.*` sont maintenant exclus, `.env.example` reste versionnable.

---

## v2.1.0 — 2026-10-13 — branche `windows`

**La voix devient utilisable à plusieurs fenêtres, et elle ne mentira plus quand elle ne peut pas parler.**

Jusqu'ici la lecture vocale du coffre tenait dans un seul fichier-drapeau, `tts_enabled`, **partagé par toutes les fenêtres de terminal ouvertes** : l'allumer ici rendait bavarde la fenêtre d'à côté, et l'éteindre là-bas te rendait muet ici. Avec deux conversations en parallèle, c'est inutilisable.

### Chaque fenêtre porte sa propre voix

- **`tts_session.py`** *(nouveau)* — l'état vit désormais dans `sessions/<identifiant>.json`. **Fiche absente = fenêtre muette.** Une fenêtre où tu n'as rien tapé ne parle pas, et `/vocal-stop` n'y coupe rien.
- **`tts_bascule.py`** *(nouveau)* — toute la logique allumer / basculer / éteindre, **à un seul endroit**. Les neuf commandes n'en contiennent plus une ligne : neuf copies d'une même règle divergent, et la première correction oubliée quelque part fait que deux commandes ne se comportent plus pareil.
- **`tts_stop.py`** *(nouveau)* — le silence d'abord, le réglage ensuite. Et il coupe **les deux moteurs** : une lecture peut être en cours sur Piper alors qu'Edge est devenu l'actif.
- **`/vocal`** *(nouvelle commande)* — allume **ta** voix, celle que tu as retenue à l'écoute. Tout choix nommé devient le nouveau défaut, donc `/vocal` rejoue toujours ton dernier souhait.

### Deux moteurs, et un dispatcher qui ne salit plus le dépôt

- **`tts_dispatch.py`** *(nouveau)* — point d'entrée unique du hook `Stop`. 🔴 **Conséquence qui compte : le hook de `settings.local.json` ne changera plus jamais.** Ce fichier est versionné ; le modifier à chaque bascule de moteur créait un conflit au premier `git pull`.
- **`edge_tts_speak.py`** *(nouveau)* — les voix neuronales Microsoft, gratuites et sans compte, nettement au-dessus de Piper. ⚠️ **Mais le texte sort de la machine** : pour tout ce qui est sensible, Piper reste le moteur souverain.
- **`piper_tts.py`** — remplacé par une version qui connaît les sessions : voix par fenêtre via `TTS_SESSION_VOICE`, et **verrous par session**, donc une fenêtre ne coupe plus la voix d'une autre.
- Cinq nouvelles commandes réseau : `/vocal-denise`, `/vocal-eloise`, `/vocal-vivienne`, `/vocal-henri`, `/vocal-remy`.

### Deux défauts corrigés, tous les deux à échec silencieux

- 🔴 **`download_voice.py` mourait sur son propre message de réussite.** Il imprime `✓`, que la console Windows en cp1252 ne connaît pas — et il mourait **après** avoir écrit le `.onnx` de 73 Mo, **avant** de télécharger le `.json` qui l'accompagne. Piper a besoin des deux. Résultat : un modèle inutilisable, et une trace d'erreur qui parlait de codec et pas de voix. Les sorties sont maintenant forcées en UTF-8.
- 🔴 **Une voix indisponible restait muette sans rien dire.** Le service Edge refuse périodiquement les connexions *(erreur 403, rotation du jeton côté Microsoft — constaté le 13/10/2026 sur `edge-tts 7.2.8`, la dernière version publiée, donc sans mise à jour possible)*. L'installateur **teste le service avant de retenir le moteur** : s'il ne répond pas, rien n'est installé, un marqueur est posé, et les commandes Edge **expliquent pourquoi** au lieu de se taire.

### Ce que ce coffre n'installe pas, et pourquoi c'est écrit ici

**Les voix Kyutai exigent un GPU NVIDIA.** Mesuré le 13/10/2026 : **0,28× le temps réel sur RTX 5080, 3,86× sur CPU seul** — quatorze fois plus lent, soit quatre minutes de calcul pour lire une réponse d'une minute. Le critère n'est pas la gamme de la machine, c'est CUDA. L'installateur détecte le GPU et le **dit**, mais ne tente rien sans lui.

---

## v2.0.0 — 2026-10-11 — branche `windows`

**La branche `windows` rattrape la v2.0.0.** Elle était restée en **v1.1.1 du 17/08/2026** pendant que `macos` partait à la v2.0.0 le 03/10 : près de deux mois d'écart, et l'écart n'était pas cosmétique. Elle reçoit donc **tout le contenu de la v2.0.0** — dont le détail est décrit dans l'entrée ci-dessous, qui vaut désormais pour les deux branches — puis les seules adaptations propres à Windows.

### Ce que la branche `windows` n'avait pas, et qui arrive ici

- 🔴 **L'athanor** — `2 CONNAISSANCES/Ce que je me dis/`, `Ce que j'ai appris/` et l'index `Ce qui mijote.md`. C'est le cœur du dispositif de maturation, et il était purement absent.
- 🔴 **`/ca-me-vient`** — la commande qui dépose une pensée au moment où elle arrive. Elle n'existait pas.
- **`/fin`** — la commande s'y appelait encore `/fin-session`. Même commande, nom plus court pour ce qui se tape plusieurs fois par jour.
- **`/nouveau-projet-rapide`** — l'ouverture d'un projet en cinq questions, à côté du cadrage en dix étapes.
- 🔴 **Plus de Kanban.** `3 PROJETS/Suivi Projets.md`, le gabarit `Suivi.md` et le plugin `obsidian-kanban` sont retirés. La branche les livrait encore, alors que la doctrine les a supprimés le 26/08 avec la règle « ne jamais en recréer » : le coffre installait un objet que sa propre doctrine interdit.
- ⚠️ **Periodic Notes revient en 0.0.17.** La branche embarquait la `v1.0.0-beta1` dont l'icône de barre latérale **rend inertes les boutons posés via Commander** — la panne du 18/08, jamais reportée ici. Les deux boutons sont rétablis, un daily et un weekly.
- **Les six gabarits de projet dans `5 RESSOURCES/Modèles/`**, et nulle part ailleurs ; la voix qui se choisit au lieu d'être déduite du prénom ; les préférences à deux niveaux ; `/bilan-jour` en mode propositionnel.

### Adaptations propres à Windows

- 🔴 **`python3` et `pip3` deviennent `python` et `pip`** — dans les skills, dans le hook `Stop` et dans les permissions. **L'inverse exact du choix macOS, et pour le même motif : éviter un échec silencieux.** L'installeur de python.org pose `python.exe` et `py.exe`, jamais `python3.exe`, et Windows fournit à la place un stub qui **ouvre le Microsoft Store**. Le repli documenté est `py -m pip`, qui passe par le lanceur officiel.
- 🔴 **Le second piège Python est documenté là où il se produit** : un Python installé depuis le Microsoft Store écrit ses paquets dans un dossier isolé que le hook vocal ne voit pas toujours. `pip install` réussit, la voix reste muette, et rien ne le dit. Le `README` demande donc l'installation depuis **python.org** avec **« Add python.exe to PATH »**.
- Le refus **PEP 668 de Homebrew** et `--break-system-packages` n'ont pas d'objet ici : retirés, remplacés par les cas d'erreur réels de Windows — `pip` introuvable, et le dossier `Scripts` hors du PATH.
- **`Ctrl+Q` et la barre des tâches** remplacent `Cmd+Q` et le Dock.
- **`Git for Windows` passe de prérequis optionnel à prérequis ferme** — il installe Git Bash, dont les commandes du coffre se servent.
- `brew install node` devient `winget install OpenJS.NodeJS.LTS`, avec le rappel d'**ouvrir un nouveau terminal** pour que le PATH soit relu.
- 🔷 **Le piège OneDrive est écrit dans le `README`.** Un coffre posé dans `Documents` ou sur le `Bureau` cumulerait **OneDrive, Obsidian Sync et git** sur les mêmes fichiers. C'est le pendant exact du piège iCloud côté Mac, et il se pose dans les mêmes termes : le coffre va dans un dossier hors de leur portée, et **il porte le nom de l'IA, pas celui du dispositif**.
- 🔷 **L'alias est documenté** — `function <nom> { Set-Location "C:\workspace\<nom>"; claude }` dans `$PROFILE.CurrentUserCurrentHost`. Il n'était écrit nulle part, alors que c'est la seule commande qu'un bateleur ait à retenir.
- Le `README` ne montre plus que la commande de clone de **sa** branche, dans Git Bash.

### Ce qui reste à faire, et qui vaut pour les deux branches

- ⚠️ **`/connect-mcp` décrit encore OpenCode**, écarté le 03/10 au profit de Claude Code seul. Ce n'est pas une divergence de plateforme : les deux branches le portent, et c'est à traiter sur les deux.
- ⚠️ **Le mode vocal n'a jamais été éprouvé sur Windows.** La chaîne Piper est mesurée sur Apple Silicon depuis le 03/10 ; `piper_tts.py` porte bien un `IS_WINDOWS` et son `taskkill`, mais **aucun premier cri n'a été entendu sur un PC**. C'est le maillon dont l'échec est silencieux — à vérifier à la première installation.

---

## v2.0.0 — 2026-10-03 — branche `macos`

**Rupture de structure.** Le coffre cesse d'être portable : il existe désormais une version par système, maintenues séparément sur deux branches — `macos` et `windows`. Et la doctrine de mémoire change.

### La colonne d'intériorité s'inverse — nouvelle commande `/ca-me-vient`

Jusqu'ici, rien ne faisait remonter ce qu'une séance t'apprenait sur toi. La version précédente le prévoyait par détection automatique en fin de séance, avec arbitrage différé au bilan du soir. **L'usage l'a démenti** : la question systématique est lourde, et une pensée qu'on se promet de traiter plus tard ne se traite jamais.

`/ca-me-vient` s'invoque **au moment où la pensée arrive**, en quatre temps : tu dis, on débriefe, elle te demande où, c'est écrit dans la séance.

- **Le débrief interroge, il ne formule pas.** Questions ouvertes, reprise de tes mots, et mise en regard avec ce que tu as écrit ailleurs — y compris quand ça te contredit. L'IA ne propose un énoncé **que si tu le lui demandes**, et c'est ta version qui est écrite.
- **Six destinations**, proposées selon la maturité de ce qui est sorti : `Ce que je me dis/`, `Ce que j'ai appris/`, ta weekly, le `Cheminement` de ta phase, ton chapitre, ton `Contexte.md`.
- **Deux dossiers neufs dans `2 CONNAISSANCES/`** — `Ce que je me dis/` (tout ce qui vient) et `Ce que j'ai appris/` (les leçons formulées) — plus l'index `Ce qui mijote.md`, qui garde la trace de tout ce qui est passé.
- **`/fin-session` ne pose plus de question** : il mentionne en une ligne qu'il a vu passer quelque chose, et s'arrête là. Pas d'écriture, pas de sollicitation.

Les deux dossiers tiennent l'un des deux points où le cycle se perd — **la leçon**. Le second, **la décision**, se tient quand tu relis `Ce que j'ai appris/` et qu'une leçon devient un projet ou une casquette.

### Plus aucun fichier de mémoire

La mémoire vit dans les **notes de contexte** : le § 5 Expérience pour ce qui touche à ta façon de faire, `2 CONNAISSANCES/` pour ce qui touche à qui tu es. Les deux renvois à un `MEMORY.md` — dans `/clarte` et `/dodo` — pointaient vers un fichier qui n'a jamais existé dans le coffre. Retirés.

### Les préférences à deux niveaux

`1 ALIGNEMENT/Préférences.md` pour ce qui vaut partout ; `<Conteneur> — Préférences.md`, à la racine d'un projet ou d'une casquette, pour ce qui ne vaut que là. **Ce fichier local ne se crée que le jour où tu as une première préférence à y mettre** — jamais d'avance.

### La voix se choisit

**L'heuristique qui déduisait ta voix de la consonance de ton prénom est supprimée**, avec sa règle *« dans le doute, féminin »*. À l'initialisation, les trois voix te sont présentées et tu désignes la tienne. Si tu ne choisis pas, Siwis est posée et on te le dit.

Edge et Kyutai entrent au catalogue sans être installés d'office — et le coffre dit où part le texte avant d'activer quoi que ce soit : Edge le fait synthétiser chez Microsoft, ce qui ne va pas de soi dans un coffre d'introspection.

### `/nouveau-projet-rapide` — et `/fin` au lieu de `/fin-session`

`/nouveau-projet` reste entier : dix étapes, six notes, et il sert quand un projet engage de l'argent, des tiers ou une échéance qu'on ne peut pas rater. **Mais il était le seul chemin**, et un cadrage en dix étapes abandonné à la sixième ne laisse rien derrière lui.

`/nouveau-projet-rapide` ouvre un projet en **cinq questions** — est-ce un projet ou une casquette, qu'est-ce que c'est, pourquoi maintenant, à quoi on verra que c'est fait, par quoi ça commence — et produit **une seule note** : la note de contexte, avec ses premières actions au § 4 Todo. Pas de budget, pas de risques, pas de gouvernance. Les deux commandes **partagent le même gabarit** de note de contexte : il n'en existe pas deux copies.

C'est aussi le chemin par lequel une leçon de `Ce que j'ai appris/` devient un projet — elle est citée au § 1, ce qui donne au projet sa raison d'être et referme le second point où le cycle se perd : **la décision**.

`/fin-session` devient **`/fin`**. Même commande, nom plus court pour ce qui se tape plusieurs fois par jour.

### Le plugin Periodic Notes revient en 0.0.17 — le coffre livrait la version rollbackee

Le coffre embarquait le plugin **Periodic Notes en « 1.0.0 »** — en realite la `v1.0.0-beta1`, une pre-release non officielle dont le manifeste annonce `1.0.0`. Empreinte du binaire livre : `4944026b…`, **exactement celle du fichier retire du coffre de reference le 18/08/2026 a 12h41**.

La chronologie explique tout : la beta1 a ete installee le **17/08 a 09h43**, le coffre a ete fabrique **le meme jour** et l'a donc emportee, et le rollback du lendemain n'a jamais ete reporte ici.

**Ce que la beta1 casse** : elle ajoute une icone de barre laterale interne — `this.ribbonEl = addRibbonIcon(...)` — qui **rend inertes les boutons poses via Commander**. Les identifiants de commande sont pourtant identiques entre les deux versions : ce n'est pas un probleme de configuration, c'est le plugin.

**Second defaut, qui se cumulait au premier** : la configuration Commander du coffre portait **deux fois le bouton weekly et aucun bouton daily**. Un bateleur aurait donc vu, dans sa barre laterale, deux icones de semaine identiques — et aucune icone de jour. Les deux inertes au clic.

Corriges tous les deux : **binaire 0.0.17 restaure** *(celui qui tourne en production depuis le 18/08)*, et les deux boutons retablis, un daily et un weekly, avec leurs couleurs.

📌 **Une montee en 1.0.0 reste possible le jour ou une release stable sortira** — hors beta, sur `github.com/liamcain/obsidian-periodic-notes`. A tester avant, et avec les boutons Commander sous les yeux : c'est le symptome qui ne se voit qu'au clic.

### Un seul gabarit par note, et les six sont dans le coffre

Le coffre portait **deux notes de contexte divergentes** : `5 RESSOURCES/Modèles/Projet.md`, que tu ouvres à la main, et une copie dans `assets/` du skill, que la commande appliquait. Elles n'avaient ni le même frontmatter, ni les mêmes titres de section — deux projets du même coffre, l'un créé à la main et l'autre par la commande, n'avaient donc pas la même note de contexte.

**Les six gabarits vivent désormais dans `5 RESSOURCES/Modèles/`, et nulle part ailleurs** : `Projet.md`, `Projet — Objectifs.md`, `Projet — Planification.md`, `Projet — Budget.md`, `Projet — Risques.md`, `Projet — Gouvernance.md`. Le dossier `assets/` du skill est supprimé. Deux conséquences : il n'existe qu'une version de chaque note, et **tu peux les ouvrir et les modifier sans entrer dans `.claude/`**.

Les cinq gabarits versés ont été réécrits pour l'usage à la main — des indications et des exemples à la place des variables de substitution. Et deux ne se remplissent plus que s'ils ont lieu d'être : **budget seulement si le projet engage de l'argent, gouvernance seulement s'il implique d'autres personnes**. Un projet porté seul n'a pas de gouvernance, et en produire une est du remplissage.

### Accents, et renvois dans le vide

`nouveau-projet` était le **seul des 23 skills écrit sans accents** — 0 ligne accentuée sur 367, là où tous les autres le sont normalement. Ce n'était pas une convention, c'était un défaut d'origine. Repris : 168 lignes accentuées sur 346.

Trois renvois pointaient dans le vide, et chacun aurait échoué devant un bateleur :

- **`/bascule-notes-periodiques`**, appelée par `/nouvelle-phase-vie` sans exister. Les gestes sont désormais écrits dans le skill — et ils portent sur **trois** fichiers de configuration, pas deux : `daily-notes.json`, `periodic-notes/data.json` **et** `calendar/data.json`, que l'ancienne rédaction oubliait.
- **`/bilan-veille`**, citée par `/hello`. Fausse alerte : la logique y était déjà écrite en entier, seule la phrase d'introduction renvoyait à une commande absente.
- **`/deck-projet`, `/tableau-projet`, `/gantt`, `/roadmap`**, présentées comme disponibles alors qu'aucune n'est embarquée. Elles sont maintenant annoncées pour ce qu'elles sont : installables depuis `ressources.partenaria.fr`, et à ne pas proposer avant.

### `/bilan-jour` passe en mode propositionnel

Il posait cinq questions, une par une, en fin de journée. **Il lit désormais la journée et rédige le bilan avant de parler** : la daily en entier, logs de séance compris, les pensées déposées dans l'athanor, les notes de contexte touchées. Puis il ne demande qu'une chose — ta note d'énergie, la seule donnée qu'aucune trace ne porte — groupe ses arbitrages en une seule prise de parole, et écrit sans redemander.

Le questionnaire ne subsiste que dans un cas : une daily vide, où il n'a rien à lire. Il est l'exception, pas le mode normal. Motif : en fin de journée, un questionnaire ne se remplit pas.

La note produite s'appelle désormais « Bilan du jour » et non « Daily Review ».

### Plus de Kanban

Le backlog d'un projet est le **§ 4 Todo de sa note de contexte**, et il n'y a pas d'autre endroit. Retirés : le tableau global, le gabarit de suivi, le plugin `obsidian-kanban`, et les blocs qui les alimentaient dans `/hello`, `/dodo`, `/clarte`, `/angles-morts` et `/nouveau-projet`. Motif : un backlog qu'on ne voit pas en ouvrant la note du projet affiche des échéances qui n'ont jamais eu lieu, avec l'apparence de la rigueur.

### Branche macOS — ce qui change concrètement

- `python` et `pip` nus deviennent `python` et `pip` : macOS ne fournit plus `python` depuis 12.3, et le hook vocal échouait **en silence**. Le refus PEP 668 de Homebrew est documenté là où il se produit.
- Les alternatives PowerShell sont **retirées** de `/clarte`, `/hello` et `/markdown` — un coffre qui ne parle que d'un système est plus court à lire.
- `Ctrl+Q` et « barre des tâches » deviennent `Ctrl+Q` et le Dock.
- La détection de la phase active ne dépend plus de `sort -V`, dont la présence n'est pas garantie : elle trie sur le numéro du dossier. Corrigé dans les six commandes concernées.

### Hygiène de publication

`git add`, `git commit` et `rm` ne sont plus pré-autorisés sans invite — un coffre intime dans l'arbre de travail d'un dépôt public n'a pas besoin d'autorisations d'écriture permanentes. `git pull` reste, c'est le mécanisme de mise à jour. Le `README` annonçait encore `v1.0.0` alors que `VERSION` disait `1.1.1` : il lit désormais `VERSION`. Les prénoms réels cités en exemples sont remplacés par des prénoms fictifs, et la mention d'un coffre privé est retirée du journal.

### Le gabarit de daily

Le bloc `## Tâches à réaliser et Focus` et ses trois cases pré-remplies sont retirés — trois tâches factices dans une daily neuve créent une dette dès le premier jour. En pied de note, un rappel : une pensée se traite par `/ca-me-vient` au moment où elle vient, pas en la notant ici pour le soir.

---

## v1.1.1 — 2026-08-17

### Voix par défaut selon consonance du nom du coffre

Le skill `/initialisation` détermine automatiquement la voix du premier cri (Jessica féminine ou Pierre masculin) en analysant la consonance du prénom identifiable dans le nom du coffre saisi par le bateleur.

**Nouvelle étape 2b** :
1. Extraire le prénom candidat dans `<NOM_COFFRE>` (ignorer les mots génériques : « Coffre », « Mon », « PartenarIA », « Vault »).
2. Analyser la consonance du prénom :
   - Terminaisons féminines (`-a`, `-e`, `-ette`, `-elle`, `-ine`, `-ie`, `-ia`, `-ah`, `-anne`, etc.) ou prénom connu féminin → Jessica
   - Terminaisons masculines (`-o`, `-us`, `-in`, `-en`, `-c`, `-l`, `-r`, `-t`, `-d`, etc.) ou prénom connu masculin → Pierre
   - Ambigu (Camille, Dominique, ou aucun prénom identifiable) → **Jessica par défaut** (règle : dans le doute, féminin)
3. Utiliser cette voix à l'étape 7b pour configurer les flags Piper et lors du premier cri.

**Exemples** :
- « Elsa » → Jessica ✓
- « Marc » → Pierre ✓
- « PartenarIA Léa » → Jessica ✓ (prénom extrait)
- « Coffre Antoine » → Pierre ✓
- « Mon Coffre » → Jessica ✓ (ambigu, défaut féminin)
- « Camille » → Jessica ✓ (épicène, défaut féminin)

Le bateleur peut toujours changer via `/vocal-jessica`, `/vocal-pierre`, `/vocal-siwis`, `/vocal-stop`.

Aucune question supplémentaire posée au bateleur — respect de la règle « 2 questions max au bateleur ».

---

## v1.1.0 — 2026-08-17

### Feature majeure — Mode vocal Piper local

Le partenaire IA parle. À l'initialisation, la voix **Jessica** (féminine chaleureuse, Piper local, 100% souverain, aucun appel réseau) est activée par défaut. Le premier cri est lu à voix haute.

**Nouveaux fichiers embarqués** :
- `.claude/hooks/piper_tts.py` — engine TTS Piper, appelé par le hook Stop après chaque réponse Claude Code. Lit les flags pour déterminer si le mode est actif et quelle voix utiliser. Streaming direct via `sounddevice` (multiplateforme, mais testé Windows uniquement en v1.1.0).
- `.claude/hooks/download_voice.py` — utilitaire de téléchargement des modèles `.onnx` depuis Hugging Face (`rhasspy/piper-voices`).
- `.claude/settings.local.json` — hook Stop configuré pour déclencher `piper_tts.py` après chaque réponse.

**4 nouveaux skills** :
- `/vocal-stop` — désactive le mode vocal, tue toute lecture en cours (silence immédiat). **La première commande que le bateleur apprend.**
- `/vocal-jessica` — bascule sur Jessica (féminine chaleureuse). Voix par défaut à l'initialisation.
- `/vocal-pierre` — bascule sur Pierre (masculine, même modèle UPMC).
- `/vocal-siwis` — bascule sur Siwis (féminine neutre, modèle Siwis distinct).

**Évolution `/initialisation`** :
- Étape 7b ajoutée : installation `piper-tts sounddevice` via pip, téléchargement du modèle Jessica si absent (~63 MB), activation des flags Piper.
- Le rapport final mentionne le mode vocal actif et rappelle `/vocal-stop`.
- Fallback gracieux si Piper indisponible (message clair, pas de blocage).

**Prérequis nouveau** : Python 3.x + `pip install piper-tts sounddevice`. Documenté dans le README.

**Doctrine** : le silence est un droit absolu. `/vocal-stop` marche toujours, sans blocage possible. Le mode vocal est activé par défaut pour installer d'emblée le partenariat vocal, et la première commande apprise par le bateleur est celle qui le désactive — un geste doctrinal fort (« j'ai le pouvoir d'instituer le silence »).

**Total skills embarqués** : 17 → **21**.

### Portée v1.1.0 vs v1.2.0

- v1.1.0 = **Windows-first** (testé Windows). Le code Python `piper_tts.py` est théoriquement multiplateforme (sounddevice fonctionne sur Mac/Linux) mais aucun test réalisé sur ces OS. Fallback sur `kill -9` au lieu de `taskkill` pour non-Windows.
- v1.2.0 (à venir) : validation macOS/Linux, ajustements si nécessaire.

---

## v1.0.4 — 2026-08-17

### Évolution majeure du skill `/initialisation`

Le rapport de fin comprend maintenant un **premier cri du partenaire IA** — un message de salutation et de présentation adressé au bateleur, qui pose la relation dès la fin de l'initialisation.

**Trois versions du message**, routées automatiquement selon le tempérament du bateleur détecté à partir de sa note d'introspection :

- **SYMBOLIQUE** — présentation baptismale (métaphores, quête, miroir, compagnon d'exécution) pour un bateleur au registre contemplatif/spirituel
- **ÉQUILIBRÉ** — présentation moyenne pour un bateleur au registre mixte
- **FACTUEL** — présentation opérationnelle (missions listées, ton direct) pour un bateleur au registre pragmatique

Le tempérament est détecté par 4 signaux croisés : registre lexical dans les réponses S3/S7, structure des réponses (contemplative vs structurée), discipline installée (Q12), chef-d'œuvre imaginé (Q16). Fallback ÉQUILIBRÉ si les signaux sont mixtes.

### Autres évolutions

- **Salutation temporelle** : « Bonjour » avant 18h, « Bonsoir » à partir de 18h (détection Bash `date +%H`).
- **Extraction du prénom** : le skill cherche le prénom du bateleur dans la Section 1 du fichier d'introspection (fil rouge du parcours) pour l'utiliser dans la salutation. Fallback sur le nom du coffre si non identifiable.
- **Aucun message après la présentation** : la présentation IA se suffit à elle-même. Pas de « À demain », pas de rappel /hello. Le premier cri se pose et se tait.

Le skill passe de 8 à 9 étapes internes (ajout de l'étape 4b : extraction prénom + détection tempérament).

**Respect absolu de la confidentialité** : seuls le prénom (identité) et le tempérament (registre d'expression) sont mobilisés — jamais le contenu de la matière d'introspection.

---

## v1.0.3 — 2026-08-17

### Correctifs plugins Obsidian (issus du test d'installation)

- **Plugin Commander** : v0.5.5 → **v0.5.8**. La v0.5.5 avait un bug de rendu qui cassait les icônes SVG des autres plugins dans la ribbon (icônes cliquables mais invisibles). La v0.5.8 corrige.
- **Plugin periodic-notes** : v0.0.17 → **v1.0.0 stable**. Le rendu des icônes weekly/daily ne fonctionnait plus correctement avec les versions récentes d'Obsidian (1.13+). Le manifest de la release GitHub 1.0.0 contient encore `"version": "0.0.17"` par erreur du mainteneur — corrigé localement dans le manifest embarqué.

Sans ces mises à jour, les bateleurs voyaient certaines icônes de la ribbon vides ou manquantes après ouverture du coffre dans Obsidian.

---

## v1.0.2 — 2026-08-17

### Correctifs (issus du premier test end-to-end)

- **Plugin Calendar** : ajout de `main.js` (141 KB, version 1.5.10, téléchargé depuis la release officielle GitHub `liamcain/obsidian-calendar-plugin`). Sans ce fichier, le plugin était installé mais ne pouvait pas se charger — l'icône Calendar dans la ribbon Obsidian n'apparaissait pas.
- **Skill `/initialisation`** : ajout d'une **première question au bateleur** en début de flux (avant la lecture du fichier d'introspection) — « Quel nom veux-tu donner à ton coffre ? ». Le nom est utilisé pour :
  - Le titre du `Contexte.md` généré (« # Contexte — Nom du coffre »)
  - Une **proposition de renommage du dossier physique** en fin de rapport (procédure détaillée pas-à-pas : fermer Obsidian + Claude Code, renommer via l'explorateur, rouvrir).

Le flux passe de 6 à 8 étapes. Deux questions posées au bateleur au total (nom du coffre + nom de la première phase de vie).

---

## v1.0.1 — 2026-08-17

### Correctif

- Ajout de README de méthode dans `6 ARCHIVES/`, `5 RESSOURCES/Outils/` et `5 RESSOURCES/Processus/` pour que ces dossiers structurels soient présents dès le clone (Git ne track pas les dossiers vides).

---

## v1.0.0 — 2026-08-17

Première version distribuable du coffre-template Bateleur.

### Contenu embarqué

- **Structure IAPCRA** complète (0 INBOX, 1 ALIGNEMENT, 2 CONNAISSANCES, 3 PROJETS, 4 CASQUETTES, 5 RESSOURCES, 6 ARCHIVES)
- **17 skills Claude Code** : `initialisation`, `hello`, `fin-session`, `dodo`, `trier-inbox`, `bilan-jour`, `bilan-semaine`, `nouvelle-phase-vie`, `nouveau-projet`, `nouveau-chapitre`, `contradicteur`, `angles-morts`, `clarte`, `creer-commande`, `import`, `markdown`, `connect-mcp`
- **Config Obsidian** pré-embarquée avec 10 plugins : periodic-notes, calendar, obsidian-kanban, obsidian-excalidraw-plugin, advanced-canvas, cmdr, editing-toolbar, obsidian-style-settings, omnisearch, url-into-selection
- **7 templates markdown** dans `5 RESSOURCES/Modèles/` : Daily Note, Weekly Note, Projet, Casquette, Phase de vie, Bilan Phase de vie, Réflexion
- **Doctrine PartenarIA** embarquée dans `AGENTS.md`
