#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Journal d'exécution et de retour utilisateur — boucle de feedback réutilisable.

Ce script est indépendant du skill de contrôle des factures : n'importe quel skill
peut l'appeler avec --skill / --version / --nb-elements / --anomalies.

Deux temps, une seule ligne par exécution :
  1. `enregistrer` : juste après le rapport, ajoute la ligne (retour vide) ;
  2. `retour`      : après la réponse de l'utilisateur, complète cette même ligne.
Une exécution sans réponse reste donc comptée : le taux de retour est mesurable.

Garde-fous :
  - n'écrit que dans le fichier journal indiqué (extension .csv, dossier existant) ;
  - refuse un fichier existant dont l'en-tête n'est pas celui d'un journal ;
  - pseudonymise l'utilisateur (empreinte SHA-256 salée) ;
  - neutralise les formules tableur dans le motif (=, +, -, @) ;
  - aucun accès réseau. Python standard uniquement.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import secrets
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ENTETE = ["id_execution", "horodatage", "utilisateur", "skill", "version", "nb_elements",
          "anomalies", "duree_s", "retour_utile", "motif"]
SEPARATEUR = ";"
SEL_PAR_DEFAUT = "poc-controle-factures-sel-a-changer"
MOTIF_MAX = 200
_RE_SKILL = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
_RE_VERSION = re.compile(r"\d+\.\d+\.\d+")
_RE_CODE = re.compile(r"[a-z0-9_]{1,64}")
_RE_PSEUDO = re.compile(r"u-[0-9a-f]{6}")


class ErreurJournal(Exception):
    pass


def pseudonymiser(identifiant: str | None, sel: str | None = None) -> str:
    """Renvoie « u-xxxxxx » (stable pour un même identifiant et un même sel), ou « anonyme ».

    Pseudonymisation, pas anonymisation : avec le sel et la liste des identifiants,
    on peut retrouver la personne. Le sel se règle via la variable JOURNAL_SEL.
    """
    ident = (identifiant or "").strip()
    if not ident:
        return "anonyme"
    if _RE_PSEUDO.fullmatch(ident):
        return ident
    sel = sel if sel is not None else os.environ.get("JOURNAL_SEL", SEL_PAR_DEFAUT)
    empreinte = hashlib.sha256(f"{sel}|{ident.lower()}".encode("utf-8")).hexdigest()
    return "u-" + empreinte[:6]


def neutraliser(valeur: str | None, longueur_max: int = MOTIF_MAX) -> str:
    """Texte libre sur une ligne, tronqué, sans formule tableur exécutable."""
    v = re.sub(r"[\r\n\t]+", " ", valeur or "").strip()[:longueur_max]
    if v and v[0] in "=+-@":
        v = "'" + v
    return v


def serialiser_anomalies(anomalies: dict) -> str:
    """{'tjm_bdc': 1, 'injection': 2} -> 'injection=2|tjm_bdc=1' (ordre alphabétique)."""
    morceaux = []
    for code, nombre in sorted(anomalies.items()):
        if not _RE_CODE.fullmatch(str(code)):
            raise ErreurJournal(f"code d'anomalie invalide : {code!r}")
        n = int(nombre)
        if n < 0:
            raise ErreurJournal(f"nombre négatif pour {code}")
        if n:
            morceaux.append(f"{code}={n}")
    return "|".join(morceaux)


def lire_anomalies_cli(texte: str | None) -> dict:
    """'tjm_bdc=1,injection=2' (ou séparées par |) -> dict."""
    res = {}
    for morceau in re.split(r"[,|]", texte or ""):
        morceau = morceau.strip()
        if not morceau:
            continue
        code, sep, nombre = morceau.partition("=")
        if not sep or not nombre.strip().isdigit():
            raise ErreurJournal(f"format attendu code=nombre : {morceau!r}")
        res[code.strip()] = int(nombre)
    return res


def normaliser_utile(valeur: str) -> str:
    v = (valeur or "").strip().lower()
    if v in ("oui", "o", "yes", "y"):
        return "oui"
    if v in ("non", "n", "no"):
        return "non"
    raise ErreurJournal("réponse attendue : oui ou non")


def _verifier_journal(journal: Path, doit_exister: bool = False) -> bool:
    """Contrôle le chemin du journal. Renvoie True s'il existe déjà (et n'est pas vide)."""
    if journal.suffix.lower() != ".csv":
        raise ErreurJournal("le journal doit être un fichier .csv")
    if not journal.parent.is_dir():
        raise ErreurJournal(f"dossier de sortie inexistant : {journal.parent}")
    if not journal.exists() or journal.stat().st_size == 0:
        if doit_exister:
            raise ErreurJournal(f"journal introuvable : {journal}")
        return False
    with journal.open("r", encoding="utf-8-sig", newline="") as fh:
        premiere = next(csv.reader(fh, delimiter=SEPARATEUR), [])
    if premiere != ENTETE:
        raise ErreurJournal("ce fichier n'a pas l'en-tête d'un journal : écriture refusée")
    return True


def enregistrer(journal: Path, skill: str, version: str, nb_elements: int, anomalies: dict,
                debut: str | None = None, utilisateur: str | None = None,
                maintenant: datetime | None = None) -> dict:
    """Ajoute une ligne d'exécution (retour vide). Renvoie l'identifiant et le pseudonyme."""
    journal = Path(journal)
    if not _RE_SKILL.fullmatch(skill or ""):
        raise ErreurJournal(f"nom de skill invalide : {skill!r}")
    if not _RE_VERSION.fullmatch(version or ""):
        raise ErreurJournal(f"version invalide (X.Y.Z attendu) : {version!r}")
    if int(nb_elements) < 0:
        raise ErreurJournal("nb_elements doit être positif")
    existe = _verifier_journal(journal)

    maintenant = maintenant or datetime.now().astimezone()
    duree = ""
    if debut:
        try:
            d = datetime.fromisoformat(debut)
        except ValueError:
            raise ErreurJournal(f"horodatage de début invalide : {debut!r}") from None
        if d.tzinfo is None:
            d = d.astimezone()
        duree = str(max(0, int((maintenant - d).total_seconds())))

    id_execution = maintenant.strftime("%Y%m%dT%H%M%S") + "-" + secrets.token_hex(3)
    pseudo = pseudonymiser(utilisateur)
    ligne = [id_execution, maintenant.isoformat(timespec="seconds"), pseudo, skill, version,
             str(int(nb_elements)), serialiser_anomalies(anomalies), duree, "", ""]
    # utf-8-sig : l'indicateur d'ordre des octets n'est écrit qu'en début de fichier (Excel).
    with journal.open("a", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=SEPARATEUR, lineterminator="\n")
        if not existe:
            w.writerow(ENTETE)
        w.writerow(ligne)
    return {"id_execution": id_execution, "utilisateur": pseudo, "journal": str(journal)}


def enregistrer_retour(journal: Path, id_execution: str, utile: str, motif: str | None = None) -> dict:
    """Complète la ligne `id_execution` avec la réponse de l'utilisateur."""
    journal = Path(journal)
    _verifier_journal(journal, doit_exister=True)
    utile = normaliser_utile(utile)
    with journal.open("r", encoding="utf-8-sig", newline="") as fh:
        lignes = list(csv.reader(fh, delimiter=SEPARATEUR))
    i_id, i_utile, i_motif = ENTETE.index("id_execution"), ENTETE.index("retour_utile"), ENTETE.index("motif")
    cible = next((l for l in lignes[1:] if l and l[i_id] == id_execution), None)
    if cible is None:
        raise ErreurJournal(f"exécution inconnue : {id_execution!r}")
    if cible[i_utile]:
        raise ErreurJournal("un retour est déjà enregistré pour cette exécution")
    cible[i_utile] = utile
    cible[i_motif] = neutraliser(motif)

    # Réécriture atomique dans le même dossier (aucune écriture ailleurs).
    fd, tmp = tempfile.mkstemp(prefix=".journal-", suffix=".tmp", dir=str(journal.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8-sig", newline="") as fh:
            csv.writer(fh, delimiter=SEPARATEUR, lineterminator="\n").writerows(lignes)
        os.replace(tmp, journal)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    return {"id_execution": id_execution, "retour_utile": utile, "journal": str(journal)}


def main(argv=None) -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(description="Journal d'exécution et de retour utilisateur (réutilisable par tout skill).")
    sous = p.add_subparsers(dest="commande", required=True)

    e = sous.add_parser("enregistrer", help="ajoute la ligne d'une exécution (retour vide)")
    e.add_argument("--journal", required=True, help="fichier CSV du journal (dans le dossier de sortie)")
    e.add_argument("--resultat", help="JSON produit par le skill (bloc resume_journal) ; remplace les options suivantes")
    e.add_argument("--skill")
    e.add_argument("--version")
    e.add_argument("--debut", help="horodatage ISO 8601 du début d'exécution (sert à calculer la durée)")
    e.add_argument("--nb-elements", type=int)
    e.add_argument("--anomalies", default="", help="ex. : tjm_bdc=1,injection=1")
    e.add_argument("--utilisateur", default="", help="identifiant à pseudonymiser (vide = anonyme)")

    r = sous.add_parser("retour", help="complète une exécution avec le retour de l'utilisateur")
    r.add_argument("--journal", required=True)
    r.add_argument("--id", required=True, dest="id_execution")
    r.add_argument("--utile", required=True, help="oui ou non")
    r.add_argument("--motif", default="", help="motif en quelques mots (surtout si non)")

    args = p.parse_args(argv)
    try:
        if args.commande == "enregistrer":
            if args.resultat:
                donnees = json.loads(Path(args.resultat).read_text(encoding="utf-8-sig"))
                resume = donnees.get("resume_journal", donnees)
                res = enregistrer(Path(args.journal), resume["skill"], resume["version"], resume["nb_elements"],
                                  resume.get("anomalies", {}), resume.get("debut"), args.utilisateur)
            else:
                if not (args.skill and args.version and args.nb_elements is not None):
                    raise ErreurJournal("sans --resultat, --skill, --version et --nb-elements sont obligatoires")
                res = enregistrer(Path(args.journal), args.skill, args.version, args.nb_elements,
                                  lire_anomalies_cli(args.anomalies), args.debut, args.utilisateur)
        else:
            res = enregistrer_retour(Path(args.journal), args.id_execution, args.utile, args.motif)
    except (ErreurJournal, KeyError, json.JSONDecodeError, OSError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
