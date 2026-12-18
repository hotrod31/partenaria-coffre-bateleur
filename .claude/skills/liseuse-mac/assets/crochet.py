#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""crochet.py - Appele par Claude Code a la fin de chaque reponse (crochet Stop).

Transmet la reponse qui vient d'etre livree au serveur de la liseuse, s'il
tourne. Liseuse eteinte, il sort aussitot sans rien faire ni rien envoyer.

Il ne doit JAMAIS gener Claude Code : aucune erreur ne remonte, et l'envoi est
borne a deux secondes.
"""

import json
import os
import sys
import urllib.request
from pathlib import Path

DOSSIER = Path(os.environ.get("LISEUSE_DOSSIER") or (Path.home() / ".claude" / "liseuse"))


def main():
    try:
        infos = json.loads((DOSSIER / "en-marche.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return   # liseuse eteinte
    try:
        charge = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    except (ValueError, OSError):
        return
    message = {
        "session_id": charge.get("session_id") or "",
        "texte": charge.get("last_assistant_message") or "",
    }
    requete = urllib.request.Request(
        "http://127.0.0.1:%d/api/arrivee" % int(infos["port"]),
        data=json.dumps(message).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json"})
    urllib.request.urlopen(requete, timeout=2).read()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
