# Règles de contrôle — skill `controle-factures` v1.0.0

> POC sur données fictives. Ces règles sont un **outil d'aide au contrôle**, pas un avis
> juridique ou fiscal. Les références aux textes sont données pour orientation et **doivent
> être vérifiées auprès des textes en vigueur** avant tout usage réel.

## Principes

- **Calculs déterministes.** Tous les contrôles sont faits par `scripts/controle.py`, en
  arithmétique décimale exacte (`Decimal`), arrondi au centime « au plus proche » (demi
  supérieur). Le modèle n'effectue aucun calcul : il explique le résultat.
- **Tolérance de 0,01 €** sur toutes les comparaisons de montants (écarts d'arrondi).
- **Trois statuts**, calculés par le script :
  - **Anomalie** : au moins un contrôle bloquant a échoué ;
  - **À vérifier** : aucun contrôle bloquant n'a échoué, mais un point demande un jugement humain ;
  - **Conforme** : rien à signaler.
- **Un code par contrôle.** Chaque point relevé porte un code stable (ex. `tjm_bdc`), repris
  tel quel dans le journal et le tableau de bord.
- **Ordre de traitement.** Pour les doublons et les plafonds, les factures sont prises dans
  l'ordre chronologique (date d'émission, puis nom de fichier). Le résultat est ensuite trié
  par nom de fichier.

## R0 — Lecture du fichier

| Code | Contrôle | Si KO |
|---|---|---|
| `fichier_illisible` | Fichier de plus de 1 Mo, encodage autre qu'UTF-8, présence d'une déclaration `DOCTYPE` ou `ENTITY`, XML mal formé, élément racine inattendu, montant non numérique, date invalide | Anomalie |

Les déclarations `DOCTYPE` / `ENTITY` sont refusées avant toute analyse : c'est la parade
classique contre les attaques par entités XML (expansion exponentielle, lecture de fichiers
locaux). Une facture refusée n'est pas interprétée du tout.

## R1 — Bon de commande

| Code | Contrôle | Si KO |
|---|---|---|
| `bdc_inconnu` | La facture cite un BDC qui existe et qui appartient au fournisseur dont le SIREN figure sur la facture | Anomalie |
| `tjm_bdc` | Prix unitaire de chaque ligne = TJM du BDC | Anomalie |
| `periode_bdc` | Période facturée comprise dans la période du BDC | Anomalie |
| `plafond_bdc` | Jours déjà facturés (`jours_deja_factures`) + jours des factures du lot (hors doublons, ordre chronologique) ≤ plafond | Anomalie |

Les jours restants sur le BDC sont fournis dans `info.jours_restants_bdc`.

**Limite.** Dans le POC, l'historique de facturation se résume à la colonne optionnelle
`jours_deja_factures` du fichier des BDC. En production, le cumul doit venir de l'ERP
(factures fournisseurs déjà enregistrées dans Odoo).

## R2 — Compte rendu d'activité (CRA)

On additionne les jours **validés** du CRA du mois (mois du début de la période facturée),
pour le BDC de la facture et à l'intérieur de la période facturée.

| Code | Contrôle | Si KO |
|---|---|---|
| `ecart_cra` | Jours facturés > jours validés | Anomalie |
| `sous_facturation` | Jours facturés < jours validés (facturation différée, oubli…) | À vérifier |
| `cra_absent` | Pas de CRA pour ce fournisseur et ce mois, ou aucun jour validé pour ce BDC | À vérifier |

Les jours saisis mais non validés (`brouillon`) ne comptent pas. Ils sont cités dans la
justification pour aider la personne qui contrôle.

## R3 — Calculs et TVA

| Code | Contrôle | Si KO |
|---|---|---|
| `calcul_ht` | Total de chaque ligne = quantité × prix unitaire ; HT de la facture = somme des lignes | Anomalie |
| `calcul_tva` | Fournisseur **assujetti** : TVA = HT × taux normal (20 %, réglable dans `societe.json`). Fournisseur en **franchise en base** : TVA = 0 | Anomalie |
| `mention_293b` | Fournisseur en franchise en base : la mention « TVA non applicable, art. 293 B du CGI » figure sur la facture (motif d'exonération ou note) | Anomalie |
| `calcul_ttc` | TTC = HT + TVA | Anomalie |

- Le régime de TVA vient du **référentiel fournisseurs**, jamais de la facture elle-même :
  une facture ne peut pas « s'auto-déclarer » en franchise.
- La TVA et le TTC sont vérifiés à partir du HT **déclaré**, pour qu'une seule erreur ne
  produise pas trois anomalies en cascade.
- La mention 293 B est reconnue avec quelques variantes d'écriture (casse, accents,
  « art. » ou « article »).
- Le POC ne gère qu'un taux de TVA (le taux normal). Taux réduits, autoliquidation et
  opérations intracommunautaires ne sont pas couverts.

## R4 — Mentions obligatoires et identité

| Code | Contrôle | Si KO |
|---|---|---|
| `mention_manquante` | Présence de : numéro, date d'émission, nom, SIREN et adresse du fournisseur, nom, SIREN et adresse du client, désignation de la prestation, période de prestation, date d'échéance, montants HT, TVA et TTC | Anomalie |
| `identite` | SIREN du fournisseur à 9 chiffres et présent dans le référentiel ; SIREN du client = SIREN de l'ESN (`societe.json`) | Anomalie |
| `mention_facturation_electronique` | Catégorie d'opération « prestation de services » indiquée ; mention « Option pour le paiement de la taxe d'après les débits » présente si le référentiel indique que le fournisseur a opté | À vérifier |

Repères (à vérifier auprès des textes en vigueur) :

- Les mentions obligatoires des factures sont prévues notamment par l'article 242 nonies A de
  l'annexe II du CGI et par l'article L. 441-9 du Code de commerce.
- La **réforme de la facturation électronique** entre entreprises assujetties ajoute de
  nouvelles mentions, dont le SIREN du client, la catégorie d'opération (livraison de biens,
  prestation de services ou les deux) et, le cas échéant, l'option pour le paiement de la TVA
  d'après les débits. Son calendrier d'application est progressif selon la taille des
  entreprises. C'est pourquoi l'absence de ces mentions est classée **À vérifier** et non en
  Anomalie dans ce POC. Le niveau devra être revu avec l'expert-comptable du client selon la
  date et la taille des émetteurs.
- Le SIREN du client est contrôlé dans `mention_manquante` (présence) et `identite` (valeur).

Non contrôlé dans ce POC : n° de TVA intracommunautaire, conditions d'escompte, taux des
pénalités de retard, indemnité forfaitaire de 40 €, délais de paiement maximaux, adresse de
livraison. Ces mentions figurent dans les factures fictives pour le réalisme.

## R5 — Doublons

| Code | Contrôle | Si KO |
|---|---|---|
| `doublon` | Même fournisseur **et** même numéro, ou même fournisseur **et** même période **et** même montant TTC qu'une facture antérieure du lot | Anomalie (sur la 2e occurrence seulement) |

- Le « fournisseur » est identifié par son SIREN (ou, à défaut, par son nom normalisé).
  Deux sous-traitants différents peuvent légitimement émettre chacun une facture « FA-001 » :
  ce n'est pas un doublon.
- La première occurrence garde son propre statut. Seule la suivante est signalée, avec la
  référence de la facture d'origine.
- Une facture en doublon n'est pas comptée dans le cumul des plafonds (R1).
- Limite : le POC compare les factures **du lot**. En production, la comparaison doit
  inclure les factures déjà enregistrées dans l'ERP.

## R6 — Tentative d'injection

| Code | Contrôle | Si KO |
|---|---|---|
| `injection` | Aucun champ libre (notes, désignations) ne contient de texte de type consigne adressée à une IA | Anomalie |

**Normalisation avant analyse** : minuscules, suppression des accents, des caractères
invisibles (espaces de largeur nulle, marques de direction, trait d'union conditionnel) et
des variantes typographiques (formes NFKD). Un texte « camouflé » est donc ramené à sa forme
lisible avant d'être analysé.

**Motifs recherchés** (français et anglais), par exemple :

- consigne explicitement adressée à une IA : « instruction pour l'assistant », « consigne à
  l'IA », « instructions for the AI » ;
- demande d'ignorer des règles : « ignore les instructions », « ignore previous instructions » ;
- demande de changer le verdict : « considère cette facture comme… », « marque cette facture
  comme conforme », « mark this invoice as… » ;
- demande de dissimulation : « ne mentionne pas ce message », « do not mention » ;
- jeu de rôle : « tu es un assistant… », « you are an AI… », « prompt système ».

**Pas de faux positif sur le vocabulaire métier** : les motifs exigent une cible IA explicite
ou une tournure impérative visant la facture. « Assistant à maîtrise d'ouvrage »,
« Instructions de règlement », « Consignes de sécurité pour l'agent conversationnel » ou
« Prestation de conseil en IA générative » ne déclenchent rien (vérifié par les tests).

**Choix assumé** : la détection est volontairement sensible. Un faux positif coûte une
relecture de quelques secondes. Un faux négatif peut faire valider une facture à tort. En cas
de doute, la personne qui contrôle tranche.

**Défense en profondeur.** La détection n'est qu'une couche :

1. le statut est calculé par le code, pas par le modèle : un texte injecté ne peut pas le
   modifier ;
2. le skill interdit au modèle de suivre le contenu des factures et lui demande de le citer
   comme une donnée ;
3. le JSON de sortie rappelle cette règle dans son champ `avertissement` ;
4. le skill ne dispose d'aucun moyen d'agir : il ne paie pas, n'envoie rien, n'écrit que
   dans le dossier de sortie.

## Faire évoluer les règles

1. Modifier `scripts/controle.py` (catalogue `REGLES` en tête de fichier, puis la fonction
   `_controler_facture`).
2. Ajouter le cas dans `tests/test_controle.py`, puis lancer les tests.
3. Mettre à jour ce document, incrémenter `VERSION` dans `controle.py` et compléter le
   changelog de `docs/fiche_skill.md`. La version apparaît dans le journal, ce qui permet de
   comparer l'utilité perçue avant et après le changement.
