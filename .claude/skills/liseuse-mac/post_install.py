#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Configuration post-installation de la commande /liseuse.

Appele automatiquement par le prompt d'installation, une fois le skill copie
dans le coffre. Arguments : racine du coffre, nom du skill (« liseuse »).

Ce qu'il fait, dans l'ordre, et en s'arretant net au premier echec bloquant :

  1. verifier Python (3.8 ou plus) ;
  2. installer la voix (le module edge-tts) si elle manque ;
  3. poser le serveur dans ~/.claude/liseuse/ ;
  4. creer les commandes /liseuse-on et /liseuse-off ;
  5. brancher le crochet de fin de reponse dans ~/.claude/settings.json,
     sans toucher a aucun autre reglage, apres sauvegarde ;
  6. fabriquer une vraie phrase avec Vivienne, pour prouver que la voix marche.

Idempotent : le relancer repare une installation sans rien dupliquer.
Fonctionne a l'identique sous macOS, Windows et Linux.
"""

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

FICHIERS = ["serveur.py", "liseuse.py", "crochet.py", "prose.py", "page.html"]
DOSSIER = Path.home() / ".claude" / "liseuse"
REGLAGES = Path.home() / ".claude" / "settings.json"
MOTS_DE_VOIX = ("tts", "vocal", "voix", "piper", "speak", "kyutai", "edge_tts", "say ")


# =========================================================================
# Affichage
# =========================================================================

def ok(msg):   print("[OK]   " + msg)
def info(msg): print("[INFO] " + msg)
def warn(msg): print("[WARN] " + msg)
def err(msg):  print("[ERR]  " + msg)


def titre(msg):
    print()
    print("-" * 60)
    print(msg)
    print("-" * 60)


def chemin_pour_commande(chemin):
    """Un chemin utilisable dans une commande shell, sur toutes les plateformes.

    Sous Windows, Claude Code passe les commandes par Git Bash, qui lit les
    antislashes comme des echappements : on ecrit donc des barres obliques.
    """
    texte = str(chemin).replace("\\", "/")
    return '"%s"' % texte


# =========================================================================
# 1-2. Python et la voix
# =========================================================================

def voix_importable():
    essai = subprocess.run([sys.executable, "-c", "import edge_tts"],
                           capture_output=True, text=True)
    return essai.returncode == 0


def installer_voix():
    """pip install edge-tts, en contournant la protection PEP 668 si besoin.

    Le Python de Homebrew sur Mac refuse toute installation globale
    (« externally-managed-environment ») ; on retente alors avec
    --break-system-packages, la meme voie que celle du coffre pour Piper.
    """
    base = [sys.executable, "-m", "pip", "install", "--upgrade", "edge-tts"]
    for options in ([], ["--break-system-packages"], ["--user"], ["--user", "--break-system-packages"]):
        essai = subprocess.run(base + options, capture_output=True, text=True)
        if essai.returncode == 0 and voix_importable():
            return True, ""
        dernier = (essai.stderr or essai.stdout or "").strip().splitlines()
    return False, (dernier[-1] if dernier else "pip a echoue sans message")


# =========================================================================
# 4. Les deux commandes
# =========================================================================

GABARIT = """---
name: {nom}
description: "{description}"
---

# {titre}

Lance exactement cette commande, puis rapporte en une ou deux phrases ce qu'elle affiche :

```bash
{python} {script} {ordre}
```

Ne fais rien d'autre. Si elle signale une erreur, propose de relancer l'installation en tapant `/{reparer}`.
"""


def poser_commandes(racine, python, script, reparer):
    cibles = {
        "liseuse-on": dict(
            titre="Allumer la liseuse", ordre="on",
            description="Allume la liseuse locale : démarre le petit serveur sur ce poste et ouvre la page qui lit à voix haute les réponses de Claude Code, avec lecture, pause, relecture et vitesse. Tant qu'elle est allumée, le texte lu part chez Microsoft pour devenir une voix. Déclencher quand l'utilisateur tape /liseuse-on, dit « allume la liseuse », « lis-moi les réponses », « active la voix »."),
        "liseuse-off": dict(
            titre="Éteindre la liseuse", ordre="off",
            description="Éteint la liseuse locale : arrête le serveur, plus aucune réponse n'est lue ni envoyée chez Microsoft. À utiliser avant de travailler sur un contenu confidentiel. Déclencher quand l'utilisateur tape /liseuse-off, dit « éteins la liseuse », « coupe la voix », « arrête la lecture »."),
    }
    for nom, champs in cibles.items():
        dossier = racine / ".claude" / "skills" / nom
        dossier.mkdir(parents=True, exist_ok=True)
        (dossier / "SKILL.md").write_text(
            GABARIT.format(nom=nom, python=python, script=script, reparer=reparer, **champs),
            encoding="utf-8")
        ok("Commande /%s posée : %s" % (nom, dossier))


# =========================================================================
# 5. Le crochet de fin de reponse
# =========================================================================

def brancher_crochet(commande):
    reglages = {}
    if REGLAGES.is_file():
        try:
            texte = REGLAGES.read_text(encoding="utf-8")
            reglages = json.loads(texte) if texte.strip() else {}
        except (OSError, ValueError) as e:
            err("Le fichier de réglages de Claude Code est illisible : %s" % e)
            info("Fichier concerné : %s — corrige-le ou renomme-le, puis relance." % REGLAGES)
            return False

    hooks = reglages.setdefault("hooks", {})
    groupes = hooks.setdefault("Stop", [])
    autres_voix = []
    deja = False
    for groupe in groupes:
        for h in groupe.get("hooks", []) if isinstance(groupe, dict) else []:
            cmd = str(h.get("command", ""))
            if "liseuse" in cmd and "crochet.py" in cmd:
                h["command"] = commande
                h["timeout"] = 5
                deja = True
            elif any(m in cmd.lower() for m in MOTS_DE_VOIX):
                autres_voix.append(cmd)
    if not deja:
        groupes.append({"hooks": [{"type": "command", "command": commande, "timeout": 5}]})

    secours = REGLAGES.with_name("settings.json.avant-liseuse")
    if REGLAGES.is_file() and not secours.exists():
        try:
            shutil.copyfile(REGLAGES, secours)
            ok("Sauvegarde de tes réglages : %s" % secours)
        except OSError as e:
            err("Sauvegarde impossible, on s'arrête avant d'écrire : %s" % e)
            return False

    REGLAGES.parent.mkdir(parents=True, exist_ok=True)
    tmp = REGLAGES.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(reglages, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(REGLAGES)
    ok("Crochet de fin de réponse %s." % ("mis à jour" if deja else "branché"))

    if autres_voix:
        warn("Une autre voix lit déjà les réponses à voix haute sur ce poste :")
        for cmd in autres_voix:
            warn("    " + cmd)
        warn("Liseuse allumée, tu entendrais les deux en même temps. Assistant : signale-le")
        warn("à l'utilisateur et demande-lui s'il veut couper l'ancienne voix. Ne la retire")
        warn("pas de toi-même.")
    return True


# =========================================================================
# 6. Une vraie phrase
# =========================================================================

ESSAI = r"""
import asyncio, sys, edge_tts
async def go():
    c = edge_tts.Communicate("Bonjour. La liseuse est prête.", "fr-FR-VivienneMultilingualNeural")
    with open(sys.argv[1], "wb") as f:
        async for m in c.stream():
            if m.get("type") == "audio":
                f.write(m["data"])
asyncio.run(go())
"""


def essayer_la_voix():
    cible = DOSSIER / "cache" / "essai.mp3"
    cible.parent.mkdir(parents=True, exist_ok=True)
    debut = time.time()
    essai = subprocess.run([sys.executable, "-c", ESSAI, str(cible)],
                           capture_output=True, text=True, timeout=60)
    duree = time.time() - debut
    if essai.returncode == 0 and cible.is_file() and cible.stat().st_size > 1000:
        ok("Vivienne a parlé : une phrase fabriquée en %.1f s." % duree)
        return True
    sortie = (essai.stderr or "").strip().splitlines()
    motif = sortie[-1] if sortie else "aucun son reçu"
    if "403" in motif:
        warn("Le service de voix de Microsoft refuse la connexion (403).")
        info("Correctif habituel : %s -m pip install --upgrade edge-tts, puis relancer." % sys.executable)
    else:
        warn("La voix n'a pas pu être fabriquée : %s" % motif[:200])
        info("Vérifie la connexion internet, puis relance l'installation.")
    return False


# =========================================================================
# Programme principal
# =========================================================================

def main():
    if len(sys.argv) < 2:
        err("Usage : post_install.py <racine du coffre> [nom du skill]")
        return 1
    racine = Path(sys.argv[1]).expanduser().resolve()
    # Le nom du skill dit la version : « liseuse-pc » ou « liseuse-mac ». Le
    # moteur est le meme ; seules les consignes different.
    nom = sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parent.name
    sources = racine / ".claude" / "skills" / nom / "assets"
    if not sources.is_dir():
        sources = Path(__file__).resolve().parent / "skill" / "assets"

    titre("La liseuse locale — installation")

    attendu = {"liseuse-pc": "win32", "liseuse-mac": "darwin"}.get(nom)
    if attendu and sys.platform != attendu:
        warn("Tu installes la version %s sur un %s." % (
            "PC" if attendu == "win32" else "Mac",
            "Mac" if sys.platform == "darwin" else "PC" if sys.platform == "win32" else "poste Linux"))
        warn("Elle fonctionnera quand même, mais les consignes de la commande ne")
        warn("correspondront pas à ton système. Assistant : propose de prendre plutôt")
        warn("l'autre carte sur ressources.partenaria.fr.")

    # 1. Python
    if sys.version_info < (3, 8):
        err("Python %d.%d est trop ancien : il faut la version 3.8 ou plus." % sys.version_info[:2])
        info("Sur Mac : brew install python. Sur Windows : https://www.python.org/downloads/")
        return 2
    ok("Python %d.%d : %s" % (sys.version_info[0], sys.version_info[1], sys.executable))

    # 2. La voix
    if voix_importable():
        ok("La voix (edge-tts) est déjà installée.")
    else:
        info("Installation de la voix (edge-tts)…")
        reussi, motif = installer_voix()
        if not reussi:
            err("Impossible d'installer edge-tts : %s" % motif)
            info("Commande à essayer à la main : %s -m pip install edge-tts" % sys.executable)
            return 3
        ok("La voix (edge-tts) est installée.")

    # 3. Le serveur
    manquants = [f for f in FICHIERS if not (sources / f).is_file()]
    if manquants:
        err("Fichiers absents de l'archive : %s" % ", ".join(manquants))
        info("L'archive est incomplète : retélécharge-la.")
        return 4
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for f in FICHIERS:
        shutil.copyfile(sources / f, DOSSIER / f)
    ok("Serveur posé : %s" % DOSSIER)

    # 4. Les commandes
    python = chemin_pour_commande(sys.executable)
    poser_commandes(racine, python, chemin_pour_commande(DOSSIER / "liseuse.py"), nom)

    # 5. Le crochet
    if not brancher_crochet("%s %s" % (python, chemin_pour_commande(DOSSIER / "crochet.py"))):
        return 5

    # 6. L'essai
    voix_ok = essayer_la_voix()

    titre("Installation terminée" if voix_ok else "Installation terminée, voix à vérifier")
    print("""Assistant : propose maintenant ce premier test à l'utilisateur, étape par étape.

  1. Fermer Claude Code, puis le rouvrir : c'est ce qui charge les deux
     nouvelles commandes et le crochet de fin de réponse.
  2. Taper /liseuse-on. La page de la liseuse s'ouvre dans le navigateur.
  3. Dans la page, toucher ▶ une fois : le navigateur exige ce premier geste
     avant de laisser une voix partir toute seule.
  4. Revenir dans Claude Code et poser une question courte, par exemple
     « Dis-moi bonjour en une phrase. » La réponse doit être lue à voix
     haute quelques secondes après être apparue.
  5. Dans la page, essayer : pause, ↻ Relire, la vitesse, et la voix Henri.
     La colonne « Conversations » permet de rouvrir et d'écouter une
     ancienne conversation.
  6. Taper /liseuse-off. La page indique que la liseuse est éteinte.

À rappeler à l'utilisateur : tant que la liseuse est allumée, le texte lu est
envoyé chez Microsoft pour être transformé en voix. Pour un sujet confidentiel,
taper /liseuse-off avant d'en parler.""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
