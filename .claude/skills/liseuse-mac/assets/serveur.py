#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""serveur.py - Le serveur local de la liseuse.

Lance par `liseuse.py on`, arrete par `liseuse.py off`. Il n'ecoute que sur
127.0.0.1 : rien de ce qu'il sert n'est visible depuis une autre machine.

Ce qu'il fait :

  - il lit les conversations que Claude Code enregistre sur le poste
    (~/.claude/projects/*/*.jsonl) et en extrait les reponses ;
  - il recoit, par le crochet de fin de reponse (crochet.py), chaque reponse
    qui vient d'etre livree ;
  - il fabrique la voix avec Edge (Vivienne ou Henri) AU MOMENT ou la page la
    demande, et l'envoie au fur et a mesure : la lecture commence avant que
    toute la reponse soit synthetisee ;
  - il garde chaque son fabrique dans un cache local, pour qu'une relecture ne
    renvoie rien chez Microsoft.

Le texte ne quitte la machine qu'a un seul moment : quand la page demande la
voix d'une reponse. Liseuse eteinte, rien ne part.
"""

import asyncio
import hashlib
import json
import os
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import prose  # noqa: E402

DOSSIER = Path(os.environ.get("LISEUSE_DOSSIER") or (Path.home() / ".claude" / "liseuse"))
PROJETS = Path(os.environ.get("LISEUSE_PROJETS") or (Path.home() / ".claude" / "projects"))
CACHE = DOSSIER / "cache"
EN_MARCHE = DOSSIER / "en-marche.json"
REGLAGES = DOSSIER / "reglages.json"
PAGE = ICI / "page.html"

VOIX = {
    "vivienne": "fr-FR-VivienneMultilingualNeural",
    "henri": "fr-FR-HenriNeural",
}

MAX_SESSIONS = 40
MAX_ARRIVEES = 200
JOURS_DE_CACHE = 14


# =========================================================================
# Reglages
# =========================================================================

def lire_reglages():
    defaut = {"voix": "vivienne", "auto": True}
    try:
        valeurs = json.loads(REGLAGES.read_text(encoding="utf-8"))
        if valeurs.get("voix") in VOIX:
            defaut["voix"] = valeurs["voix"]
        if isinstance(valeurs.get("auto"), bool):
            defaut["auto"] = valeurs["auto"]
    except (OSError, ValueError):
        pass
    return defaut


def ecrire_json(chemin, valeur):
    """Ecriture atomique : un echec a mi-course ne laisse jamais un fichier tronque."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    tmp = chemin.with_suffix(chemin.suffix + ".tmp")
    tmp.write_text(json.dumps(valeur, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, chemin)


# =========================================================================
# Lecture des conversations de Claude Code
# =========================================================================

_cache_sessions = {}    # chemin -> (mtime, taille, resume)
_cache_reponses = {}    # chemin -> (mtime, taille, reponses)
_textes = {}            # cle -> prose a lire
_verrou = threading.Lock()


def cle_de(texte):
    return hashlib.sha1(texte.encode("utf-8")).hexdigest()[:16]


def enregistrer_texte(texte):
    """Rend la cle sous laquelle la page demandera la voix de ce texte."""
    cle = cle_de(texte)
    with _verrou:
        _textes[cle] = texte
    return cle


def _texte_du_prompt(contenu):
    """Le texte d'une question de l'utilisateur, ou None si ce n'en est pas une.

    Une ligne `user` n'est pas toujours une question : les resultats d'outils
    passent aussi par la, et ne doivent pas couper une reponse en deux.
    """
    if isinstance(contenu, str):
        return contenu
    if not isinstance(contenu, list):
        return None
    morceaux = []
    for bloc in contenu:
        if not isinstance(bloc, dict):
            continue
        if bloc.get("type") == "tool_result":
            return None
        if bloc.get("type") == "text":
            morceaux.append(bloc.get("text") or "")
    return "\n".join(morceaux) if morceaux else None


def _intitule_question(texte):
    commande = re.search(r"<command-name>\s*/?([^<\s]+)", texte or "")
    if commande:
        return "/" + commande.group(1)
    propre = re.sub(r"<[^>]+>", " ", texte or "")
    propre = " ".join(propre.split())
    return propre[:110] + ("…" if len(propre) > 110 else "")


def lire_reponses(chemin):
    """Toutes les reponses d'une conversation, dans l'ordre ou elles ont ete livrees.

    Une reponse est le DERNIER message de texte de l'assistant avant la question
    suivante -- exactement ce que Claude Code livre a la fin de son tour. Les
    messages intermediaires (« je regarde le fichier… ») ne sont pas des reponses.
    """
    try:
        stat = chemin.stat()
    except OSError:
        return []
    deja = _cache_reponses.get(str(chemin))
    if deja and deja[0] == stat.st_mtime and deja[1] == stat.st_size:
        return deja[2]

    reponses = []
    tour = {"question": None, "messages": {}, "ordre": [], "t": None}

    def clore():
        for ident in reversed(tour["ordre"]):
            texte = "\n\n".join(tour["messages"][ident]).strip()
            if texte:
                reponses.append({"question": _intitule_question(tour["question"]),
                                 "brut": texte, "t": tour["t"]})
                break

    try:
        with open(chemin, encoding="utf-8", errors="replace") as f:
            for ligne in f:
                try:
                    d = json.loads(ligne)
                except ValueError:
                    continue
                if d.get("isSidechain") or d.get("isMeta"):
                    continue
                genre = d.get("type")
                message = d.get("message") or {}
                if genre == "user":
                    question = _texte_du_prompt(message.get("content"))
                    if question is None:
                        continue
                    clore()
                    tour = {"question": question, "messages": {}, "ordre": [], "t": None}
                elif genre == "assistant":
                    contenu = message.get("content")
                    if not isinstance(contenu, list):
                        continue
                    textes = [b.get("text") or "" for b in contenu
                              if isinstance(b, dict) and b.get("type") == "text"]
                    if not textes:
                        continue
                    ident = message.get("id") or d.get("uuid") or str(len(tour["ordre"]))
                    if ident not in tour["messages"]:
                        tour["messages"][ident] = []
                        tour["ordre"].append(ident)
                    tour["messages"][ident].extend(textes)
                    tour["t"] = d.get("timestamp") or tour["t"]
        clore()
    except OSError:
        return []

    for n, r in enumerate(reponses, 1):
        r["n"] = n
        r["texte"] = prose.extraire(r.pop("brut"))
        r["cle"] = enregistrer_texte(r["texte"]) if r["texte"] else None
    _cache_reponses[str(chemin)] = (stat.st_mtime, stat.st_size, reponses)
    return reponses


def _lire_bornes(chemin, taille, tete=65536, queue=600000):
    with open(chemin, "rb") as f:
        debut = f.read(tete).decode("utf-8", errors="replace")
        if taille > queue:
            f.seek(taille - queue)
            f.readline()
        else:
            f.seek(0)
        fin = f.read().decode("utf-8", errors="replace")
    return debut, fin


def resumer_session(chemin):
    """Titre, dossier de travail et date d'une conversation, sans la lire en entier."""
    try:
        stat = chemin.stat()
    except OSError:
        return None
    deja = _cache_sessions.get(str(chemin))
    if deja and deja[0] == stat.st_mtime and deja[1] == stat.st_size:
        return deja[2]
    try:
        debut, fin = _lire_bornes(chemin, stat.st_size)
    except OSError:
        return None

    titres = re.findall(r'"aiTitle"\s*:\s*"((?:[^"\\]|\\.)*)"', fin) or \
        re.findall(r'"aiTitle"\s*:\s*"((?:[^"\\]|\\.)*)"', debut)
    titre = None
    if titres:
        try:
            titre = json.loads('"%s"' % titres[-1]).strip()
        except ValueError:
            titre = None

    dossier = None
    premiere_question = None
    for ligne in debut.splitlines():
        try:
            d = json.loads(ligne)
        except ValueError:
            continue
        dossier = dossier or d.get("cwd")
        if premiere_question is None and d.get("type") == "user" and not d.get("isMeta"):
            premiere_question = _texte_du_prompt((d.get("message") or {}).get("content"))
        if dossier and premiere_question:
            break
    if not dossier:
        # Une premiere ligne enorme -- une image collee -- peut repousser le
        # dossier de travail hors du debut lu : on le cherche aussi a la fin.
        trouve = re.findall(r'"cwd"\s*:\s*"((?:[^"\\]|\\.)*)"', fin)
        if trouve:
            try:
                dossier = json.loads('"%s"' % trouve[-1])
            except ValueError:
                dossier = None

    resume = {
        "id": chemin.stem,
        "titre": titre or _intitule_question(premiere_question or "") or chemin.stem[:8],
        "dossier": Path(dossier).name if dossier else chemin.parent.name,
        "maj": stat.st_mtime,
    }
    _cache_sessions[str(chemin)] = (stat.st_mtime, stat.st_size, resume)
    return resume


def fichier_de_session(ident):
    if not re.fullmatch(r"[0-9a-fA-F-]{8,64}", ident or ""):
        return None
    for chemin in PROJETS.glob("*/%s.jsonl" % ident):
        return chemin
    return None


def lister_sessions():
    try:
        fichiers = sorted(PROJETS.glob("*/*.jsonl"),
                          key=lambda c: c.stat().st_mtime, reverse=True)
    except OSError:
        return []
    sessions = []
    for chemin in fichiers[:MAX_SESSIONS]:
        resume = resumer_session(chemin)
        if resume:
            sessions.append(resume)
    return sessions


SESSIONS_DU_FIL = 15
REPONSES_DU_FIL = 80


def fil_chronologique():
    """Les dernieres reponses de TOUTES les conversations, de la plus recente a
    la plus ancienne. C'est ce que parcourent les fleches de la page.

    L'ordre est celui du temps, pas celui des conversations : quand plusieurs
    fenetres repondent en parallele, ce qu'on veut rattraper est ce qui est
    arrive, pas ce qui appartient au meme fil.
    """
    fil = []
    for resume in lister_sessions()[:SESSIONS_DU_FIL]:
        chemin = fichier_de_session(resume["id"])
        if not chemin:
            continue
        for r in lire_reponses(chemin):
            if r["texte"] and r["t"]:
                fil.append(dict(r, session=resume["id"], titre=resume["titre"]))
    fil.sort(key=lambda r: r["t"], reverse=True)
    return fil[:REPONSES_DU_FIL]


# =========================================================================
# Les reponses qui arrivent par le crochet
# =========================================================================

_arrivees = []
_sequence = [0]


def recevoir(charge):
    """Une reponse vient d'etre livree dans une fenetre de Claude Code."""
    ident = str(charge.get("session_id") or "")
    brut = charge.get("texte") or ""
    chemin = fichier_de_session(ident)
    if not brut and chemin:
        # Une version de Claude Code qui ne transmet pas le texte au crochet :
        # on le relit dans la conversation, ou il vient d'etre ecrit.
        time.sleep(0.4)
        reponses = lire_reponses(chemin)
        texte = reponses[-1]["texte"] if reponses else ""
    else:
        texte = prose.extraire(brut)
    if not texte:
        return None
    resume = resumer_session(chemin) if chemin else None
    with _verrou:
        _sequence[0] += 1
        arrivee = {
            "seq": _sequence[0],
            "session": ident,
            "titre": (resume or {}).get("titre") or ident[:8],
            "dossier": (resume or {}).get("dossier") or "",
            "texte": texte,
            "cle": cle_de(texte),
            "t": time.time(),
        }
        _textes[arrivee["cle"]] = texte
        _arrivees.append(arrivee)
        del _arrivees[:-MAX_ARRIVEES]
    # Lecture automatique cochee : cette reponse sera lue de toute facon, on
    # en commence la voix tout de suite. Decochee, rien ne part tant que
    # l'utilisateur n'a pas appuye sur lecture.
    reglages = lire_reglages()
    if reglages["auto"]:
        fabriquer(arrivee["cle"], reglages["voix"])
    return arrivee


# =========================================================================
# La voix
# =========================================================================

_echecs = {}    # cle -> message lisible


def _motif(exc):
    message = str(exc)
    if "403" in message:
        return ("Le service de voix de Microsoft refuse la connexion. Mettre a jour : "
                "pip install --upgrade edge-tts")
    if isinstance(exc, (OSError, asyncio.TimeoutError)) or "Cannot connect" in message:
        return "Pas de connexion au service de voix : verifier internet."
    return "%s : %s" % (type(exc).__name__, message.split("url=")[0][:160])


def chemin_audio(cle, voix):
    return CACHE / ("%s-%s.mp3" % (cle, voix))


def chemin_mots(cle, voix):
    return CACHE / ("%s-%s.mots.json" % (cle, voix))


def en_cache(cle, voix):
    """Le son ET l'instant de ses mots. Un son garde sans ses mots -- fabrique
    avant le 20/11/2026 -- est refait une fois : sans eux, la page ne peut ni
    suivre la lecture ni y sauter."""
    return chemin_audio(cle, voix).is_file() and chemin_mots(cle, voix).is_file()


def synthetiser(texte, voix, ecrire, noter_mot):
    """Fabrique la voix et appelle `ecrire(octets)` a chaque morceau recu,
    `noter_mot(mot, secondes)` a chaque mot dont Edge donne l'instant."""
    import edge_tts

    async def flux():
        communication = edge_tts.Communicate(texte, VOIX[voix], boundary="WordBoundary")
        async for morceau in communication.stream():
            genre = morceau.get("type")
            if genre == "audio" and morceau.get("data"):
                ecrire(morceau["data"])
            elif genre == "WordBoundary":
                # offset en unites de 100 ns
                noter_mot(morceau.get("text") or "", morceau.get("offset", 0) / 1e7)

    asyncio.run(flux())


class Fabrication:
    """Une voix en cours de fabrication, que plusieurs lecteurs peuvent suivre.

    --- POURQUOI ELLE COMMENCE AVANT QUE LA PAGE LA DEMANDE ---

    Mesure du 12/11/2026 dans Chrome : le premier son arrive de Microsoft en 0,8
    a 1,7 s, puis le navigateur attend encore autant pour s'en constituer une
    reserve, faute de connaitre la longueur du flux. Si la fabrication ne
    commence qu'a la demande de la page, ces delais s'ajoutent a celui du
    battement. Elle commence donc des que le crochet transmet la reponse, et la
    page, quand elle arrive, trouve une partie du son deja la.

    Plusieurs demandes du meme son -- le navigateur en refait parfois une --
    suivent la meme fabrication : on ne paie jamais deux fois la synthese.
    """

    def __init__(self, cle, voix, texte):
        self.cle, self.voix = cle, voix
        self.octets = bytearray()
        self.mots = []
        self.fini = False
        self.erreur = None
        self.condition = threading.Condition()
        threading.Thread(target=self._fabriquer, args=(texte,), daemon=True).start()

    def _ajouter(self, morceau):
        with self.condition:
            self.octets.extend(morceau)
            self.condition.notify_all()

    def _fabriquer(self, texte):
        try:
            synthetiser(texte, self.voix, self._ajouter,
                        lambda mot, t: self.mots.append((mot, t)))
            if self.octets:
                # Les mots d'abord : un son present sans ses mots serait refait.
                ecrire_json(chemin_mots(self.cle, self.voix), self.mots)
                cible = chemin_audio(self.cle, self.voix)
                tmp = cible.with_suffix(".part")
                tmp.write_bytes(bytes(self.octets))
                os.replace(tmp, cible)
                _echecs.pop(self.cle, None)
        except Exception as exc:
            self.erreur = _motif(exc)
            _echecs[self.cle] = self.erreur
        finally:
            with self.condition:
                self.fini = True
                self.condition.notify_all()
            with _verrou:
                _fabrications.pop((self.cle, self.voix), None)

    def suivre(self, ecrire):
        """Rend les octets au fur et a mesure. -> False si rien n'a pu etre rendu."""
        position = 0
        while True:
            with self.condition:
                while position >= len(self.octets) and not self.fini:
                    self.condition.wait(20)
                morceau = bytes(self.octets[position:])
                position = len(self.octets)
                termine = self.fini and position >= len(self.octets)
            if morceau and not ecrire(morceau):
                return True
            if termine:
                return position > 0


_fabrications = {}


def fabriquer(cle, voix):
    """La fabrication en cours de ce son, ou une nouvelle. None si le texte est inconnu."""
    with _verrou:
        en_cours = _fabrications.get((cle, voix))
        if en_cours:
            return en_cours
        texte = _textes.get(cle)
        if not texte or en_cache(cle, voix):
            return None
        CACHE.mkdir(parents=True, exist_ok=True)
        nouvelle = Fabrication(cle, voix, texte)
        _fabrications[(cle, voix)] = nouvelle
        return nouvelle


def minutage(cle, voix):
    """Les phrases d'une reponse et l'instant ou la voix attaque chacune.

    Pendant la fabrication, le minutage grandit avec le son : `complet` reste
    faux, et les phrases que la voix n'a pas encore atteintes ont `t` a None.
    La page redemande jusqu'a ce qu'il soit complet.
    """
    if voix not in VOIX:
        voix = lire_reglages()["voix"]
    with _verrou:
        texte = _textes.get(cle)
        travail = _fabrications.get((cle, voix))
    if not texte:
        return {"phrases": [], "complet": True}
    if travail is not None and not travail.fini:
        return {"phrases": prose.minuter(texte, list(travail.mots), False), "complet": False}
    try:
        mots = json.loads(chemin_mots(cle, voix).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        # Pas encore demandee, ou echouee : le texte se decoupe quand meme,
        # sans instants.
        return {"phrases": prose.minuter(texte, [], False), "complet": False}
    return {"phrases": prose.minuter(texte, mots, True), "complet": True}


def purger_cache():
    limite = time.time() - JOURS_DE_CACHE * 86400
    for fichier in list(CACHE.glob("*.mp3")) + list(CACHE.glob("*.mots.json")):
        try:
            if fichier.stat().st_mtime < limite:
                fichier.unlink()
        except OSError:
            pass


# =========================================================================
# Le serveur HTTP
# =========================================================================

class Gestionnaire(BaseHTTPRequestHandler):
    server_version = "Liseuse/1.0"

    def log_message(self, *args):
        pass

    # --- reponses simples ------------------------------------------------
    def _json(self, valeur, code=200):
        corps = json.dumps(valeur, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corps)

    def _corps(self):
        try:
            longueur = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(longueur).decode("utf-8")) if longueur else {}
        except (ValueError, UnicodeDecodeError):
            return {}

    # --- GET -------------------------------------------------------------
    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        route = url.path

        if route in ("/", "/index.html"):
            corps = PAGE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corps)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corps)
        elif route == "/api/etat":
            self._json(dict(lire_reglages(), seq=_sequence[0], voix_possibles=list(VOIX)))
        elif route == "/api/fil":
            self._json({"reponses": fil_chronologique()})
        elif route == "/api/sessions":
            self._json({"sessions": lister_sessions()})
        elif route == "/api/session":
            chemin = fichier_de_session(q.get("id", ""))
            if not chemin:
                return self._json({"erreur": "conversation introuvable"}, 404)
            reponses = [r for r in lire_reponses(chemin) if r["texte"]]
            self._json({"session": resumer_session(chemin), "reponses": reponses})
        elif route == "/api/nouvelles":
            try:
                depuis = int(q.get("depuis", "0"))
            except ValueError:
                depuis = 0
            with _verrou:
                neuves = [a for a in _arrivees if a["seq"] > depuis]
            self._json({"arrivees": neuves, "seq": _sequence[0]})
        elif route == "/api/echec":
            self._json({"message": _echecs.get(q.get("cle", ""), "")})
        elif route == "/api/audio":
            self._audio(q.get("cle", ""), q.get("voix", ""), q.get("entier") == "1")
        elif route == "/api/minutage":
            self._json(minutage(q.get("cle", ""), q.get("voix", "")))
        else:
            self._json({"erreur": "inconnu"}, 404)

    # --- la voix ---------------------------------------------------------
    def _audio(self, cle, voix, entier=False):
        if voix not in VOIX:
            voix = lire_reglages()["voix"]
        cible = chemin_audio(cle, voix)
        if en_cache(cle, voix):
            return self._servir_fichier(cible)
        travail = fabriquer(cle, voix)
        if travail is None:
            if en_cache(cle, voix):     # terminee entre-temps
                return self._servir_fichier(cible)
            return self._json({"erreur": "texte inconnu, recharger la page"}, 404)

        if entier:
            # Le filet de Safari : certains lecteurs refusent un son dont ils
            # ne connaissent pas la longueur. On attend la fin de la
            # fabrication, et on sert le fichier complet, requetes partielles
            # comprises.
            travail.suivre(lambda octets: True)
            if cible.is_file():
                return self._servir_fichier(cible)
            return self._json({"erreur": travail.erreur or "aucun son recu"}, 502)

        etat = {"entete": False}

        def ecrire(octets):
            # Un lecteur qui decroche (pause, autre reponse) n'arrete pas la
            # fabrication : elle se termine pour le cache.
            try:
                if not etat["entete"]:
                    self.send_response(200)
                    self.send_header("Content-Type", "audio/mpeg")
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    etat["entete"] = True
                self.wfile.write(octets)
                self.wfile.flush()
                return True
            except OSError:
                return False

        rendu = travail.suivre(ecrire)
        if not rendu and not etat["entete"]:
            try:
                self._json({"erreur": travail.erreur or "aucun son recu"}, 502)
            except OSError:
                pass

    def _servir_fichier(self, chemin):
        """Sert un son deja fabrique, avec les requetes partielles : c'est ce
        qui permet au lecteur de se deplacer dans la lecture."""
        donnees = chemin.read_bytes()
        total = len(donnees)
        plage = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
        if plage and (plage.group(1) or plage.group(2)):
            if plage.group(1):
                debut = int(plage.group(1))
                fin = int(plage.group(2)) if plage.group(2) else total - 1
            else:
                debut, fin = max(0, total - int(plage.group(2))), total - 1
            fin = min(fin, total - 1)
            if debut > fin:
                self.send_response(416)
                self.send_header("Content-Range", "bytes */%d" % total)
                self.end_headers()
                return
            morceau = donnees[debut:fin + 1]
            self.send_response(206)
            self.send_header("Content-Range", "bytes %d-%d/%d" % (debut, fin, total))
        else:
            morceau = donnees
            self.send_response(200)
        self.send_header("Content-Type", "audio/mpeg")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(len(morceau)))
        self.end_headers()
        try:
            self.wfile.write(morceau)
        except OSError:
            pass

    # --- POST ------------------------------------------------------------
    def do_POST(self):
        route = urlparse(self.path).path
        corps = self._corps()
        if route == "/api/arrivee":
            arrivee = recevoir(corps)
            self._json({"ok": True, "seq": arrivee["seq"] if arrivee else None})
        elif route == "/api/reglages":
            reglages = lire_reglages()
            if corps.get("voix") in VOIX:
                reglages["voix"] = corps["voix"]
            if isinstance(corps.get("auto"), bool):
                reglages["auto"] = corps["auto"]
            ecrire_json(REGLAGES, reglages)
            self._json(reglages)
        elif route == "/api/arret":
            self._json({"ok": True})
            threading.Thread(target=self.server.shutdown, daemon=True).start()
        else:
            self._json({"erreur": "inconnu"}, 404)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8742
    DOSSIER.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    purger_cache()
    serveur = ThreadingHTTPServer(("127.0.0.1", port), Gestionnaire)
    serveur.daemon_threads = True
    ecrire_json(EN_MARCHE, {"pid": os.getpid(), "port": port, "depuis": time.time()})
    try:
        serveur.serve_forever()
    finally:
        serveur.server_close()
        try:
            EN_MARCHE.unlink()
        except OSError:
            pass


if __name__ == "__main__":
    main()
