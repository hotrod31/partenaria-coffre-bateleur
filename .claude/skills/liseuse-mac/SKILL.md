---
name: liseuse-mac
tags: vocal, lecture, outil, gratuit, macos
deps_geres_par_le_skill: edge-tts, edge_tts
external_service_name: Microsoft Edge — lecture à voix haute
external_service_url: https://github.com/rany2/edge-tts
description: "VERSION MAC (macOS). Une liseuse qui lit à voix haute les réponses de ton IA partenaire, directement sur ton ordinateur, sans serveur distant ni abonnement. Tu l'allumes avec /liseuse-on depuis Claude Code, tu l'éteins avec /liseuse-off. Une page s'ouvre dans ton navigateur : chaque nouvelle réponse y est lue toute seule, et tu peux mettre en pause, relire, changer la vitesse, choisir Vivienne ou Henri, et réécouter n'importe quelle conversation passée. Sur PC, prends la carte liseuse-pc. Déclencher quand l'utilisateur tape /liseuse-mac, dit « installe la liseuse », « la liseuse ne marche pas », « où en est la liseuse »."
---

# La liseuse — version Mac (macOS)

> **Note de vocabulaire.** Dans la communauté PartenarIA, on parle de **commande**. Techniquement, dans Claude Code, cela s'appelle un **skill** : c'est la même chose.

> **Tu es sur PC ?** Prends plutôt la carte **liseuse-pc** sur [ressources.partenaria.fr](https://ressources.partenaria.fr/). Le moteur est le même, mais les consignes ne sont pas les mêmes.

La liseuse donne une voix aux réponses de ton IA partenaire. Tout se passe depuis ta session de Claude Code : rien à installer sur le bureau, aucun raccourci, aucun compte.

| Commande | Ce qu'elle fait |
| --- | --- |
| `/liseuse-on` | allume la liseuse et ouvre sa page dans ton navigateur |
| `/liseuse-off` | l'éteint : plus rien n'est lu, plus rien n'est envoyé |
| `/liseuse-mac` | dit si elle est allumée, et répare l'installation si besoin |

## Ce que fait la page

- **Chaque nouvelle réponse est lue toute seule**, quelques secondes après être apparue dans Claude Code. Si plusieurs fenêtres répondent en même temps, elles sont lues l'une après l'autre.
- **Pause, reprise, recul de dix secondes, relecture depuis le début**, et une vitesse de 0,8 à 2.
- **Tu suis la lecture dans le texte** : la phrase lue est surlignée, et la page défile toute seule. **Touche une phrase** pour reprendre la lecture à cet endroit.
- **Elle se souvient où tu t'es arrêté** : rouvre une réponse entamée, la lecture reprend là, même après avoir fermé la page. ↻ Relire repart du début.
- **Les flèches ‹ ›** passent d'une réponse à l'autre, toutes conversations confondues, dans l'ordre où elles sont arrivées : ‹ vers les plus anciennes, › vers les plus récentes.
- **Deux voix** : Vivienne (féminine) et Henri (masculin). Le choix vaut pour les lectures suivantes. Pour changer de voix en cours d'écoute, touche **« Refaire avec Henri, ici »** (ou avec Vivienne) : la lecture reprend avec la nouvelle voix à la phrase où tu en étais.
- **Toutes tes conversations passées** sont listées à gauche : tu peux en rouvrir une et réécouter n'importe laquelle de ses réponses.
- **Une relecture ne coûte rien** : chaque voix fabriquée est gardée quinze jours sur ton poste.

## Ce qu'il faut savoir — à dire franchement

| | |
| --- | --- |
| **Le texte sort de ta machine** | Les voix sont fabriquées par un service de Microsoft. Tant que la liseuse est allumée, le texte de chaque réponse lue y transite. **Avant de travailler sur un contenu confidentiel, tape `/liseuse-off`.** Liseuse éteinte, rien ne part. |
| **Il faut une connexion** | Sans internet, la page s'affiche mais ne parle pas. |
| **Un premier geste** | À chaque ouverture de la page, le navigateur exige que tu touches ▶ une fois avant de laisser une voix partir seule. |
| **Sur ce poste seulement** | La page n'est visible que sur l'ordinateur où elle tourne, pas sur le téléphone. |
| **Safari** | Si Safari refuse de lire le son au fur et à mesure qu'il arrive, la page redemande automatiquement le son complet : la lecture démarre alors un peu plus tard sur les longues réponses. Chrome n'est pas concerné. |

## Prérequis sur Mac

**Python 3.8 ou plus.** L'installation le vérifie elle-même. S'il manque, l'installer avec Homebrew puis relancer :

```bash
brew install python
```

Si `brew` lui-même est introuvable, installer d'abord Homebrew depuis https://brew.sh, puis ajouter les trois lignes que son installateur affiche à la fin (sans elles, `brew` reste introuvable à chaque nouveau terminal).

Tout le reste — la bibliothèque de voix `edge-tts`, le serveur, les deux commandes, le crochet de fin de réponse — est installé automatiquement. Le Python de Homebrew refuse les installations globales (protection dite « PEP 668 ») : l'installation le sait et passe outre, comme pour les autres voix du coffre.

## Ce que fait /liseuse-mac

Quand l'utilisateur tape `/liseuse-mac` :

1. Lancer la commande d'état et rapporter ce qu'elle dit :

   ```bash
   python3 ~/.claude/liseuse/liseuse.py etat
   ```

2. Si le fichier est introuvable, ou si l'utilisateur dit que la liseuse ne marche pas, **réparer** en relançant l'installation depuis ce skill :

   ```bash
   python3 "<racine du coffre>/.claude/skills/liseuse-mac/post_install.py" "<racine du coffre>" liseuse-mac
   ```

   Lire ce qu'il affiche et suivre ses indications. Il est sans danger : il ne duplique rien et sauvegarde les réglages avant d'y toucher.

## En cas de souci

| Ce qu'on voit | Ce qu'il faut faire |
| --- | --- |
| La page dit « La liseuse est éteinte » | taper `/liseuse-on` |
| « Le service de voix de Microsoft refuse la connexion » | mettre la voix à jour : `python3 -m pip install --upgrade --break-system-packages edge-tts`, puis `/liseuse-off` et `/liseuse-on` |
| Une réponse arrive dans Claude Code mais rien ne s'affiche dans la page | fermer et rouvrir Claude Code : le crochet de fin de réponse ne se charge qu'au démarrage |
| On entend deux voix en même temps | une ancienne commande vocale (Piper, par exemple) lit aussi les réponses ; la couper, ou garder la liseuse éteinte |

## Ce qui est installé, et où

- `~/.claude/liseuse/` : le serveur, la page, le cache des voix (purgé au-delà de quinze jours), et `reglages.json` (voix et lecture automatique).
- `.claude/skills/liseuse-on/` et `.claude/skills/liseuse-off/` dans ton coffre : les deux commandes.
- `~/.claude/settings.json` : un crochet de fin de réponse, qui ne fait **rien** quand la liseuse est éteinte. Une sauvegarde de l'état d'avant est gardée dans `settings.json.avant-liseuse`.
