# -*- coding: utf-8 -*-
"""prose.py - Ce qui se lit a voix haute dans une reponse de Claude Code.

Une reponse est ecrite en Markdown pour l'ecran. Lue telle quelle, elle
prononcerait des diezes, des barres de tableau et des adresses web entieres.
On garde la prose, et seulement elle :

  - les blocs de code et les tableaux sont retires ;
  - les titres, le gras et l'italique perdent leurs signes ;
  - un lien garde son texte, perd son adresse ;
  - une adresse web nue disparait.
"""

import re


def extraire(texte):
    paragraphes = []
    courant = []
    dans_le_code = False

    def vider():
        if courant:
            paragraphes.append(" ".join(courant))
            courant.clear()

    for ligne in (texte or "").split("\n"):
        nette = ligne.strip()
        if nette.startswith("```"):
            dans_le_code = not dans_le_code
            vider()
            continue
        if dans_le_code or nette.startswith("|"):
            continue
        if re.match(r"^[-*_]{3,}$", nette) or not nette:
            vider()
            continue
        propre = re.sub(r"^#{1,6}\s+", "", nette)
        propre = re.sub(r"^>\s?", "", propre)
        propre = re.sub(r"\*{1,3}([^*\n]+)\*{1,3}", r"\1", propre)
        propre = re.sub(r"`([^`\n]+)`", r"\1", propre)
        propre = re.sub(r"\[([^\]\n]+)\]\([^)\n]+\)", r"\1", propre)
        propre = re.sub(r"\[\[(?:[^\]|\n]+\|)?([^\]\n]+)\]\]", r"\1", propre)
        propre = re.sub(r"https?://\S+", "", propre)
        propre = re.sub(r"<[^>\n]+>", "", propre)
        propre = re.sub(r"^([-*+]|\d+[.)])\s+", "", propre)
        propre = " ".join(propre.split())
        if propre:
            courant.append(propre)
            # Une puce est une phrase a part : sans point final, deux puces
            # collees se liraient d'une traite.
            if re.match(r"^\s*([-*+]|\d+[.)])\s+", ligne) and not re.search(r"[.!?:;…]$", propre):
                courant[-1] = propre + "."
    vider()
    return "\n\n".join(paragraphes)


# =========================================================================
# Le decoupage en phrases, et l'instant ou chacune commence
# =========================================================================
#
# C'est ce qui permet a la page de surligner la phrase en cours et de reprendre
# la lecture a la phrase que l'on touche. Edge donne l'instant de chaque MOT ;
# on le reporte sur la phrase qui le contient.

LONGUEUR_MAX_PHRASE = 400
# Le guillemet fermant francais suit une espace (« oui. ») : il appartient a la
# phrase qu'il ferme, pas a la suivante.
_ESPACES_FINES = " " + chr(0xA0) + chr(0x202F)
_FIN_DE_PHRASE = re.compile(r"[.!?…]+(?:[" + _ESPACES_FINES + r"]?»)?[\"'\)\]]*(?=\s|$)")


def _paragraphes(texte):
    """-> (decalage, texte) pour chaque bloc separe par une ligne vide."""
    saut = chr(10)
    for m in re.finditer("[^" + saut + "]+(?:" + saut + "[^" + saut + "]+)*", texte):
        yield m.start(), m.group(0)


def _recouper_les_trop_longues(bornes, para):
    sortie = []
    for a, b in bornes:
        while b - a > LONGUEUR_MAX_PHRASE:
            fenetre = para[a:a + LONGUEUR_MAX_PHRASE]
            coupe = max(fenetre.rfind(", "), fenetre.rfind(" ; "),
                        fenetre.rfind(" : "), fenetre.rfind(" - "))
            if coupe <= 0:
                coupe = fenetre.rfind(" ")
            if coupe <= 0:
                break
            sortie.append((a, a + coupe + 1))
            a += coupe + 1
            while a < b and para[a].isspace():
                a += 1
        if a < b:
            sortie.append((a, b))
    return sortie


def _phrases_du_paragraphe(para):
    bornes, debut = [], 0
    for m in _FIN_DE_PHRASE.finditer(para):
        bornes.append((debut, m.end()))
        debut = m.end()
    if debut < len(para):
        bornes.append((debut, len(para)))
    propres = []
    for a, b in bornes:
        while a < b and para[a].isspace():
            a += 1
        while b > a and para[b - 1].isspace():
            b -= 1
        if a < b:
            propres.append((a, b))
    return _recouper_les_trop_longues(propres, para)


def decouper(texte):
    """-> [(index_paragraphe, debut, fin)] en positions dans `texte`."""
    bornes = []
    for p, (decalage, para) in enumerate(_paragraphes(texte)):
        for a, b in _phrases_du_paragraphe(para):
            bornes.append((p, decalage + a, decalage + b))
    return bornes


def minuter(texte, mots, complet):
    """Les phrases de `texte`, chacune avec l'instant ou la voix l'attaque.

    `mots` est la liste (mot, secondes) rendue par Edge, eventuellement encore
    incomplete. Un mot que la voix a transforme -- un nombre dit en toutes
    lettres -- ne se retrouve pas dans le texte : on le saute, et la phrase
    prend l'instant du mot suivant.

    Tant que la voix se fabrique, une phrase que la voix n'a pas encore atteinte
    garde `t` a None : la page sait alors qu'on ne peut pas encore y sauter.
    -> [{"p": 0, "t": 0.0, "texte": "..."}, ...]
    """
    bornes = decouper(texte)
    temps = [None] * len(bornes)
    pos, i = 0, 0
    for mot, instant in mots:
        mot = (mot or "").strip()
        if not mot:
            continue
        j = texte.find(mot, pos)
        if j < 0:
            continue
        pos = j + len(mot)
        while i < len(bornes) and j >= bornes[i][2]:
            i += 1
        if i >= len(bornes):
            break
        if temps[i] is None and j >= bornes[i][1]:
            temps[i] = float(instant)

    atteinte = max([k for k, v in enumerate(temps) if v is not None], default=-1)
    if complet:
        atteinte = len(temps) - 1
    # Trous : une phrase sans aucun mot retrouve herite de la precedente. On
    # force aussi la croissance -- un minutage qui recule ferait sauter le
    # surlignage en arriere.
    dernier = 0.0
    for k in range(len(temps)):
        if k > atteinte:
            temps[k] = None
        elif temps[k] is None:
            temps[k] = dernier
        else:
            dernier = max(dernier, temps[k])
            temps[k] = dernier
    if temps:
        temps[0] = 0.0          # la lecture commence au debut, toujours
    return [{"p": p, "t": t, "texte": texte[a:b]}
            for (p, a, b), t in zip(bornes, temps)]
