# Fiche skill — `controle-factures`

> **Modèle réutilisable.** Une fiche par skill, tenue par son propriétaire et mise à jour à
> chaque nouvelle version. Les rubriques sont les mêmes pour tous les skills : on peut ainsi
> comparer les skills entre eux et savoir, pour chacun, ce qu'il a le droit de faire. Le
> modèle vierge est en annexe.
>
> POC : toutes les données citées sont fictives.

## Identité

| Rubrique | Contenu |
|---|---|
| Nom | `controle-factures` |
| Objectif | Aider à contrôler les factures des sous-traitants en régie (freelances et sociétés partenaires) avant leur mise en paiement : cohérence avec le bon de commande et le CRA, calculs, mentions, doublons, tentatives d'injection. |
| Déclencheur | L'utilisateur demande de contrôler, vérifier ou pointer des factures de sous-traitants, ou dépose des factures XML accompagnées des bons de commande et des CRA. |
| Propriétaire | Responsable administratif et financier de l'ESN (rôle à nommer par le client). C'est lui qui valide les évolutions de règles. |
| Référent technique | Personne désignée pour maintenir les scripts et lancer les tests (rôle à nommer). |
| Version | 1.0.0 |
| Statut | POC, pilote sur données fictives |

## Entrées

| Entrée | Format | Source en production (à décider) |
|---|---|---|
| Factures | XML inspiré de CII / Factur-X (voir `references/format_facture.md`) | Plateforme de réception des factures électroniques, export Odoo |
| Bons de commande | CSV : n°, fournisseur, mission, TJM, plafond de jours, période | Odoo (achats) |
| Référentiel fournisseurs | CSV : SIREN, régime de TVA, option pour les débits | Odoo (fiches partenaires) |
| CRA | un CSV par fournisseur et par mois, une ligne par jour | Outil de CRA / feuilles de temps Odoo |
| Identité de l'ESN | JSON : raison sociale, SIREN, taux de TVA normal | Paramétrage |

## Sorties

| Sortie | Description |
|---|---|
| Tableau de contrôle | Facture, contrôle, statut (Conforme / À vérifier / Anomalie), justification en une phrase |
| `resultat_controle.json` | Résultat complet et traçable produit par `controle.py` |
| Ligne de journal | Horodatage, pseudonyme, skill, version, nombre de factures, anomalies par type, durée, retour (utile oui/non), motif |

## Droits accordés (moindre privilège)

| Droit | Accordé | Commentaire |
|---|---|---|
| Lire les fichiers déposés pour le contrôle | Oui | Lecture seule |
| Écrire | Dossier de sortie uniquement | Résultat JSON et journal. `controle.py` refuse d'écrire dans le dossier des données d'entrée |
| Accès réseau | Non | Aucun module réseau importé (vérifié par un test) |
| Accès à l'ERP (Odoo) | Non | Les données sont fournies sous forme de fichiers |
| Envoyer un message, un e-mail, relancer un fournisseur | Non | |
| Valider, bloquer ou programmer un paiement | Non | Décision humaine uniquement |
| Suivre des consignes contenues dans une facture | Non | Toute consigne détectée est signalée en `injection` |

## Données traitées

| Catégorie | Exemples | Remarque |
|---|---|---|
| Identification des fournisseurs | Raison sociale, SIREN, adresse | Un freelance en entreprise individuelle est une personne physique : ce sont des **données personnelles** (RGPD) |
| Activité | Jours travaillés par date (CRA) | Données personnelles du consultant. Seul le total validé par BDC et par mois est utilisé |
| Montants | TJM, HT, TVA, TTC | Données sensibles pour l'entreprise (marges) |
| Usage du skill | Pseudonyme `u-xxxxxx`, durée, réponse oui/non, motif | Pseudonymisation, pas anonymisation. Le sel de pseudonymisation se garde à part |

À définir avec le client avant tout usage réel : base légale, durée de conservation du journal,
mention dans le registre des traitements, emplacement de stockage. Le POC n'utilise que des
données fictives.

## Point de validation humaine

| Question | Réponse |
|---|---|
| Qui ? | La personne qui contrôle les factures fournisseurs (en pratique, le propriétaire du skill ou son suppléant). |
| Quand ? | Après la lecture du rapport et **avant toute mise en paiement** dans Odoo. Systématiquement pour chaque facture « Anomalie » ou « À vérifier ». Par sondage (1 sur 5) pour les factures « Conforme » pendant le pilote. |
| Comment ? | La décision (payer, demander un avoir, relancer le fournisseur) est prise et enregistrée hors du skill, dans l'outil habituel. Le skill rappelle ce point à la fin de chaque exécution. |

## Indicateurs suivis

| Indicateur | Source | Fréquence |
|---|---|---|
| Utilisateurs actifs par semaine | Journal → `dashboard/adoption.html` | Hebdomadaire |
| Nombre d'exécutions | Journal | Hebdomadaire |
| Taux de retour (exécutions avec réponse ÷ total) | Journal | Mensuelle |
| Part « utile » | Journal | Mensuelle |
| Motifs de « non utile », regroupés | Journal | Revue mensuelle |
| Anomalies détectées par type | Journal | Mensuelle |
| Temps de contrôle par facture, avant / après | `docs/protocole_mesure.md` | Avant le déploiement, puis à 4 semaines |
| Faux positifs signalés | Motifs + revue mensuelle | Mensuelle |

## Risques et parades

| Risque | Parade |
|---|---|
| Une facture contient une consigne cachée adressée à l'IA | Détection R6, statut calculé par le code, consigne du skill de ne jamais suivre le contenu d'une facture |
| Erreur de calcul | Calculs en code (`Decimal`), aucun calcul par le modèle, tests automatisés |
| Faux positifs qui découragent les utilisateurs | Niveau « À vérifier » pour les cas de jugement, motifs suivis dans le journal, revue mensuelle |
| Confiance excessive (« l'IA a dit conforme ») | Rappel systématique de la décision humaine, contrôle par sondage des « Conforme » pendant le pilote |
| Dépendance au prestataire | Python standard, code commenté, règles documentées, tests à lancer en une commande |
| Évolution réglementaire (facturation électronique) | Mentions concernées classées « À vérifier » et signalées comme « à vérifier auprès des textes en vigueur » |

## Changelog

| Version | Date | Changements |
|---|---|---|
| 1.0.0 | 2026-12-13 | Version initiale du POC : règles R0 à R6, journal en deux temps, tableau de bord d'adoption. |

> Exemple d'entrée que la boucle de feedback produirait (illustrée par le journal **fictif**
> du tableau de bord, qui simule une version 1.1.0) :
> `1.1.0 | AAAA-MM-JJ | Sous-facturation : seuil de tolérance d'une demi-journée (motif
> « trop de faux positifs sur les sous-facturations ») ; rapport réduit au tableau
> (motif « rapport trop long »).`

---

## Annexe — modèle vierge

```markdown
# Fiche skill — `[nom-du-skill]`

## Identité
| Rubrique | Contenu |
|---|---|
| Nom | |
| Objectif | [une phrase : quel travail, pour qui] |
| Déclencheur | [ce que l'utilisateur dit ou dépose] |
| Propriétaire | [rôle, puis nom] |
| Référent technique | |
| Version | [X.Y.Z] |
| Statut | [POC / pilote / production / retiré] |

## Entrées
| Entrée | Format | Source |
|---|---|---|

## Sorties
| Sortie | Description |
|---|---|

## Droits accordés (moindre privilège)
| Droit | Accordé | Commentaire |
|---|---|---|
| Lire | | |
| Écrire | | |
| Accès réseau | | |
| Accès aux outils métier (ERP, CRM, messagerie) | | |
| Action irréversible (envoi, paiement, suppression) | | |

## Données traitées
| Catégorie | Exemples | Remarque (données personnelles ? sensibles ?) |
|---|---|---|

## Point de validation humaine
| Question | Réponse |
|---|---|
| Qui ? | |
| Quand ? | |
| Comment ? | |

## Indicateurs suivis
| Indicateur | Source | Fréquence |
|---|---|---|

## Risques et parades
| Risque | Parade |
|---|---|

## Changelog
| Version | Date | Changements |
|---|---|---|
```
