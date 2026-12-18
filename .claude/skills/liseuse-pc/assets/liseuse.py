#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""liseuse.py - Allume et eteint la liseuse locale.

    python liseuse.py on      demarre le serveur et ouvre la page
    python liseuse.py off     arrete le serveur ; plus rien n'est lu
    python liseuse.py etat    dit si elle tourne, et a quelle adresse

Appele par les commandes /liseuse-on et /liseuse-off de Claude Code. Le
serveur tourne en arriere-plan, detache de la session : fermer la fenetre de
Claude Code ne l'arrete pas. Seul /liseuse-off l'arrete.
"""

import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

ICI = Path(__file__).resolve().parent
DOSSIER = Path(os.environ.get("LISEUSE_DOSSIER") or (Path.home() / ".claude" / "liseuse"))
EN_MARCHE = DOSSIER / "en-marche.json"
JOURNAL = DOSSIER / "serveur.log"
PORT_DEFAUT = 8742


def en_marche():
    """{"pid", "port"} si un serveur repond, sinon None."""
    try:
        infos = json.loads(EN_MARCHE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/etat" % infos["port"], timeout=1.5):
            return infos
    except Exception:
        return None


def port_libre(depart):
    for port in range(depart, depart + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return None


def adresse(port):
    return "http://127.0.0.1:%d/" % port


def allumer():
    deja = en_marche()
    if deja:
        print("La liseuse tourne déjà : %s" % adresse(deja["port"]))
        webbrowser.open(adresse(deja["port"]))
        return 0

    try:
        import edge_tts  # noqa: F401
    except ImportError:
        print("La voix n'est pas installée (module edge-tts absent).")
        print("Relance l'installation de la liseuse, ou : %s -m pip install edge-tts" % sys.executable)
        return 2

    port = port_libre(PORT_DEFAUT)
    if port is None:
        print("Aucun port libre entre %d et %d." % (PORT_DEFAUT, PORT_DEFAUT + 19))
        return 3

    DOSSIER.mkdir(parents=True, exist_ok=True)
    journal = open(JOURNAL, "ab")
    options = {"stdin": subprocess.DEVNULL, "stdout": journal, "stderr": journal,
               "cwd": str(ICI), "close_fds": True}
    if sys.platform == "win32":
        # Detache, sans fenetre, et hors du groupe de la session : sinon la fin
        # de la commande de Claude Code emporterait le serveur avec elle.
        options["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000 | 0x01000000
    else:
        options["start_new_session"] = True
    try:
        subprocess.Popen([sys.executable, str(ICI / "serveur.py"), str(port)], **options)
    except OSError:
        if sys.platform == "win32":
            # CREATE_BREAKAWAY_FROM_JOB refuse dans certains environnements.
            options["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000
            subprocess.Popen([sys.executable, str(ICI / "serveur.py"), str(port)], **options)
        else:
            raise

    for _ in range(40):
        time.sleep(0.25)
        if en_marche():
            break
    else:
        print("Le serveur n'a pas démarré. Journal : %s" % JOURNAL)
        return 4

    print("Liseuse allumée : %s" % adresse(port))
    print("La page s'ouvre dans ton navigateur. Touche ▶ une fois : ensuite, chaque")
    print("nouvelle réponse sera lue toute seule.")
    print("Rappel : tant qu'elle est allumée, le texte lu part chez Microsoft pour")
    print("devenir une voix. Pour un sujet confidentiel, tape /liseuse-off.")
    webbrowser.open(adresse(port))
    return 0


def eteindre():
    infos = en_marche()
    if not infos:
        try:
            EN_MARCHE.unlink()
        except OSError:
            pass
        print("La liseuse était déjà éteinte.")
        return 0
    try:
        requete = urllib.request.Request("http://127.0.0.1:%d/api/arret" % infos["port"],
                                         data=b"{}", method="POST",
                                         headers={"Content-Type": "application/json"})
        urllib.request.urlopen(requete, timeout=3).read()
    except Exception:
        pass
    for _ in range(20):
        time.sleep(0.25)
        if not en_marche():
            break
    else:
        try:
            os.kill(int(infos["pid"]), signal.SIGTERM)
        except (OSError, ValueError, KeyError):
            pass
    try:
        EN_MARCHE.unlink()
    except OSError:
        pass
    print("Liseuse éteinte. Plus aucune réponse n'est lue ni envoyée.")
    return 0


def etat():
    infos = en_marche()
    if infos:
        print("La liseuse est allumée : %s" % adresse(infos["port"]))
    else:
        print("La liseuse est éteinte. /liseuse-on pour l'allumer.")
    return 0


def main():
    ordre = (sys.argv[1] if len(sys.argv) > 1 else "etat").lower()
    if ordre in ("on", "allumer"):
        return allumer()
    if ordre in ("off", "eteindre"):
        return eteindre()
    return etat()


if __name__ == "__main__":
    sys.exit(main())
