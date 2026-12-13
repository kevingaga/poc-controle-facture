# Protocole de mesure — avant / après, usage observé, revue mensuelle

> **Modèle réutilisable** pour tout skill : remplacer « facture » par l'unité de travail du
> skill (CV, devis, compte rendu…).
>
> **Principe : on mesure l'outil, pas les personnes.** Les participants sont informés. Les
> résultats sont présentés de façon agrégée et ne servent jamais à évaluer quelqu'un.

## Calendrier

| Semaine | Étape | Durée |
|---|---|---|
| S0, avant le déploiement | §1 Mesure de référence (5 factures, contrôle manuel) | 1 h |
| S0 | Déploiement du skill, démonstration de 15 min aux utilisateurs | 30 min |
| S2 | §3 Test d'usage observé (2 utilisateurs × 30 min) | 1 h 30 avec la synthèse |
| S4 | §2 Mesure après (5 factures avec le skill), puis première revue mensuelle (§4) | 1 h 30 |
| Chaque mois ensuite | §4 Revue mensuelle | 30 min |

## 1. Mesure de référence (avant)

**Échantillon.** 5 factures réelles et récentes, représentatives : au moins un freelance en
franchise de TVA, un freelance assujetti et une société. Ne pas choisir des factures
« faciles ».

**Déroulé.** La personne qui contrôle habituellement fait son contrôle comme d'habitude. Un
observateur chronomètre de l'ouverture de la facture à la décision (« OK pour paiement » ou
« à corriger »), sans aider et sans commenter.

**Relevé :**

| # | Fournisseur (code) | Durée (min:s) | Sources ouvertes (BDC, CRA, Odoo, e-mails…) | Écarts trouvés | Remarques |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| **Médiane** | | | | | |

On retient la **médiane** (moins sensible qu'une moyenne à une facture exceptionnelle).

## 2. Mesure après 4 semaines

**Échantillon.** 5 nouvelles factures, de même composition qu'au §1, contrôlées par la même
personne.

**Déroulé.** Même chronométrage, du dépôt des fichiers à la décision. Le temps compte la
lecture du rapport **et** la vérification humaine des points signalés.

**Double contrôle de qualité.** Sur ces 5 factures, une seconde personne refait le contrôle à
la main sans voir le rapport. On compare les deux résultats :

| # | Durée avec le skill | Statut du skill | Écarts trouvés à la main | Écart manqué par le skill ? | Faux positif ? |
|---|---|---|---|---|---|
| 1 | | | | | |
| … | | | | | |

**Lecture.** Le gain de temps s'apprécie avec la qualité : un skill plus rapide qui laisse
passer un écart ne remplit pas le critère 2 de `fiche_cas_usage.md`.

## 3. Test d'usage observé (2 utilisateurs × 30 min)

**Objectif.** Voir où l'on bute vraiment, ce qui n'apparaît ni dans les chiffres ni dans les
réponses « oui / non ».

**Participants.** 2 utilisateurs prévus, dont au moins un qui n'a pas participé à la
conception. Une séance individuelle par personne.

**Tâche réelle.** « Contrôle les factures de sous-traitants reçues ce mois-ci et dis-moi
lesquelles tu mettrais en paiement. »

**Déroulé (30 min) :**

| Temps | Étape |
|---|---|
| 0–5 min | Accueil : « On teste l'outil, pas vous. Pensez à voix haute. » Aucune explication sur le skill. |
| 5–25 min | Réalisation de la tâche. L'observateur n'aide pas, sauf blocage de plus de 3 minutes (à noter dans la grille). |
| 25–30 min | Trois questions : « Qu'est-ce qui vous a ralenti ? », « À quel moment avez-vous douté du résultat ? », « Que changeriez-vous en premier ? » |

**Grille de frictions** (une ligne par friction observée) :

| Moment | Friction observée | Gravité | Verbatim | Piste |
|---|---|---|---|---|
| Découverte : trouver et lancer le skill | | | | |
| Préparation : réunir et déposer les fichiers | | | | |
| Lecture du rapport | | | | |
| Confiance dans le résultat | | | | |
| Décision et suite (paiement, relance) | | | | |
| Question de retour et journal | | | | |

Gravité : **bloquant** (la tâche ne peut pas aboutir sans aide), **gênant** (aboutit, mais
avec perte de temps ou erreur), **mineur** (inconfort).

**Synthèse (15 min après les deux séances).** Les frictions « bloquant » et « gênant » vont
directement en revue mensuelle, avec les motifs du journal.

## 4. Revue mensuelle (30 min)

**Participants.** Propriétaire du skill, 1 à 2 utilisateurs, référent IA de l'ESN.

**Préparation (5 min, par le référent).** Ouvrir `dashboard/adoption.html`, cliquer sur
« Charger un journal CSV » et sélectionner le journal du mois. Rien n'est envoyé : la page lit
le fichier sur le poste.

**Ordre du jour :**

| Temps | Point | Support |
|---|---|---|
| 5 min | Indicateurs : actifs, exécutions, taux de retour, part « utile », anomalies | Tableau de bord |
| 15 min | Les 3 motifs « À traiter ce mois-ci » (+ frictions du test d'usage) : pour chacun, décider **corriger**, **documenter** ou **ne rien faire**, et pourquoi | Encart « À traiter », grille de frictions |
| 5 min | Décision continuer / ajuster / arrêter | `fiche_cas_usage.md` |
| 5 min | Actions : quoi, qui, pour quand. Mise à jour du changelog si une version sort | `fiche_skill.md` |

**Livrable.** Un compte rendu d'une page : indicateurs, décisions par motif, actions. Le
numéro de version qui sort de la revue apparaît ensuite dans le journal, ce qui permet de
vérifier le mois suivant si le motif a reculé.

**Règle de sobriété.** Au plus 3 changements par version. Un skill qu'on modifie trop souvent
devient imprévisible pour ses utilisateurs.
