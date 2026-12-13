#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Serveur local de la démo guidée (POC, données fictives).

Une page (demo/index.html) déroule la démo étape par étape. Chaque bouton appelle
une route de ce serveur, qui lance les VRAIS scripts du skill dans un processus
séparé et renvoie leur sortie :

  POST /api/controle            -> scripts/controle.py --donnees data/fictives --sortie demo/sortie/...
  POST /api/journal/enregistrer -> scripts/journal.py enregistrer ...
  POST /api/journal/retour      -> scripts/journal.py retour ...
  POST /api/tests               -> python -m unittest discover -s tests
  POST /api/reinitialiser       -> vide demo/sortie/
  GET  /api/donnees             -> le jeu fictif (lecture seule)
  GET  /api/journal             -> le journal de la session (CSV)

Ce serveur n'écoute que sur 127.0.0.1, n'écrit que dans demo/sortie/ et ne sert
que la page de démo et le tableau de bord. Python standard uniquement.

Lancement, depuis le dossier poc-controle-factures :
    python demo/serveur.py            (ouvre le navigateur)
    python demo/serveur.py --port 9000 --sans-navigateur
"""
from __future__ import annotations

import argparse
import csv
import os
import json
import shutil
import subprocess
import sys
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DEMO = RACINE / "demo"
SORTIE = DEMO / "sortie"
DONNEES = RACINE / "data" / "fictives"
SCRIPTS = RACINE / "skill" / "controle-factures" / "scripts"
RESULTAT = SORTIE / "resultat_controle.json"
JOURNAL = SORTIE / "journal_controle.csv"

# Seuls fichiers statiques servis : chemin URL -> fichier
STATIQUES = {
    "/": (DEMO / "index.html", "text/html; charset=utf-8"),
    "/index.html": (DEMO / "index.html", "text/html; charset=utf-8"),
    "/dashboard/adoption.html": (RACINE / "dashboard" / "adoption.html", "text/html; charset=utf-8"),
}
TAILLE_MAX_CORPS = 10_000


def rel(p: Path) -> str:
    """Chemin relatif à la racine du POC, avec des / (pour l'affichage)."""
    return p.relative_to(RACINE).as_posix()


def lancer(args: list, delai: int = 120) -> dict:
    """Lance une commande depuis la racine du POC et renvoie sa trace complète."""
    commande = [sys.executable] + args
    t0 = time.perf_counter()
    proc = subprocess.run(commande, cwd=RACINE, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=delai,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return {
        "commande": "python " + " ".join(a if " " not in a else f'"{a}"' for a in args),
        "code_retour": proc.returncode,
        "duree_ms": round((time.perf_counter() - t0) * 1000),
        "stdout": proc.stdout,
        "stderr": proc.stderr,
    }


def lire_csv(chemin: Path) -> list:
    with chemin.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def donnees() -> dict:
    return {
        "dossier": rel(DONNEES),
        "societe": json.loads((DONNEES / "societe.json").read_text(encoding="utf-8-sig")),
        "fournisseurs": lire_csv(DONNEES / "fournisseurs.csv"),
        "bons_de_commande": lire_csv(DONNEES / "bons_de_commande.csv"),
        "cra": [{"fichier": p.name, "lignes": lire_csv(p)} for p in sorted((DONNEES / "cra").glob("*.csv"))],
        "factures": [{"fichier": p.name, "xml": p.read_text(encoding="utf-8-sig")}
                     for p in sorted((DONNEES / "factures").glob("*.xml"))],
    }


def journal_texte() -> str:
    return JOURNAL.read_text(encoding="utf-8-sig") if JOURNAL.exists() else ""


def action_controle(_corps: dict) -> dict:
    SORTIE.mkdir(exist_ok=True)
    trace = lancer([rel(SCRIPTS / "controle.py"), "--donnees", rel(DONNEES), "--sortie", rel(RESULTAT)])
    trace["resultat"] = json.loads(trace["stdout"]) if trace["code_retour"] == 0 else None
    trace["stdout"] = trace["stdout"][:1500] + ("\n…" if len(trace["stdout"]) > 1500 else "")
    return trace


def action_enregistrer(corps: dict) -> dict:
    if not RESULTAT.exists():
        raise ValueError("lancer d'abord le contrôle")
    utilisateur = str(corps.get("utilisateur", ""))[:60]
    trace = lancer([rel(SCRIPTS / "journal.py"), "enregistrer", "--journal", rel(JOURNAL),
                    "--resultat", rel(RESULTAT), "--utilisateur", utilisateur])
    trace["reponse"] = json.loads(trace["stdout"]) if trace["code_retour"] == 0 else None
    trace["journal"] = journal_texte()
    return trace


def action_retour(corps: dict) -> dict:
    trace = lancer([rel(SCRIPTS / "journal.py"), "retour", "--journal", rel(JOURNAL),
                    "--id", str(corps.get("id", ""))[:40], "--utile", str(corps.get("utile", ""))[:5],
                    "--motif", str(corps.get("motif", ""))[:200]])
    trace["reponse"] = json.loads(trace["stdout"]) if trace["code_retour"] == 0 else None
    trace["journal"] = journal_texte()
    return trace


def action_tests(_corps: dict) -> dict:
    trace = lancer(["-m", "unittest", "discover", "-s", "tests"], delai=300)
    # unittest écrit son rapport sur stderr : on le garde, en ne conservant que la fin.
    trace["rapport"] = "\n".join(trace["stderr"].strip().splitlines()[-6:])
    trace["stderr"] = trace["stderr"][-3000:]
    return trace


def action_reinitialiser(_corps: dict) -> dict:
    if SORTIE.exists():
        shutil.rmtree(SORTIE)
    SORTIE.mkdir()
    return {"ok": True}


ACTIONS = {
    "/api/controle": action_controle,
    "/api/journal/enregistrer": action_enregistrer,
    "/api/journal/retour": action_retour,
    "/api/tests": action_tests,
    "/api/reinitialiser": action_reinitialiser,
}


class Gestionnaire(BaseHTTPRequestHandler):
    server_version = "DemoControleFactures/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("  %s\n" % (fmt % args))

    def _envoyer(self, statut: int, corps: bytes, type_mime: str):
        self.send_response(statut)
        self.send_header("Content-Type", type_mime)
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(corps)

    def _json(self, statut: int, objet):
        self._envoyer(statut, json.dumps(objet, ensure_ascii=False).encode("utf-8"),
                      "application/json; charset=utf-8")

    def do_GET(self):
        chemin = self.path.split("?", 1)[0]
        try:
            if chemin in STATIQUES:
                fichier, mime = STATIQUES[chemin]
                return self._envoyer(200, fichier.read_bytes(), mime)
            if chemin == "/api/donnees":
                return self._json(200, donnees())
            if chemin == "/api/journal":
                return self._envoyer(200, journal_texte().encode("utf-8"), "text/csv; charset=utf-8")
            self._json(404, {"erreur": "introuvable"})
        except Exception as e:  # la démo ne doit jamais planter : on renvoie l'erreur à la page
            self._json(500, {"erreur": str(e)})

    def do_POST(self):
        action = ACTIONS.get(self.path.split("?", 1)[0])
        if action is None:
            return self._json(404, {"erreur": "introuvable"})
        # Garde-fou : on refuse les requêtes venant d'une autre origine que la page de démo.
        origine = self.headers.get("Origin")
        if origine and origine != f"http://{self.headers.get('Host')}":
            return self._json(403, {"erreur": "origine refusée"})
        try:
            n = min(int(self.headers.get("Content-Length") or 0), TAILLE_MAX_CORPS)
            corps = json.loads(self.rfile.read(n) or b"{}")
            self._json(200, action(corps if isinstance(corps, dict) else {}))
        except subprocess.TimeoutExpired:
            self._json(504, {"erreur": "le script a dépassé le délai"})
        except Exception as e:
            self._json(400, {"erreur": str(e)})


def main(argv=None) -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(description="Démo guidée du POC contrôle des factures (serveur local).")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--sans-navigateur", action="store_true", help="ne pas ouvrir le navigateur")
    args = p.parse_args(argv)

    action_reinitialiser({})  # chaque démo repart d'un journal vide
    serveur = ThreadingHTTPServer(("127.0.0.1", args.port), Gestionnaire)
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Démo disponible sur {url}  (Ctrl+C pour arrêter)")
    if not args.sans_navigateur:
        webbrowser.open(url)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt de la démo.")
    finally:
        serveur.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
