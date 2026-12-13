# Fiche cas d'usage — Contrôle des factures sous-traitants

> **Modèle réutilisable.** Une fiche par cas d'usage, rédigée **avant** de construire le skill
> et relue à chaque revue mensuelle. Elle sert à décider, preuves à l'appui, de continuer,
> d'ajuster ou d'arrêter. Le modèle vierge est en annexe.
>
> Les valeurs marquées *hypothèse* sont à confirmer avec le client. Les valeurs marquées
> *à mesurer* viennent du protocole (`docs/protocole_mesure.md`).

## Problème

Chaque mois, l'ESN reçoit les factures de ses sous-traitants placés en régie (freelances et
sociétés partenaires). Pour chacune, il faut vérifier à la main que le TJM est celui du bon de
commande, que les jours facturés correspondent au CRA validé, que la TVA est juste (franchise
en base ou non), que les mentions obligatoires sont présentes et que la facture n'a pas déjà
été reçue. Ce contrôle :

- prend du temps, car il faut rapprocher trois ou quatre sources ;
- varie d'une personne à l'autre (pratiques hétérogènes) ;
- laisse passer des erreurs coûteuses : jours en trop, TJM non à jour, doublons ;
- va changer avec la facturation électronique (nouvelles mentions, flux structurés).

## Utilisateurs

| Rôle | Usage attendu |
|---|---|
| Responsable administratif et financier | Utilisateur principal, contrôle mensuel de toutes les factures |
| Dirigeant | Contrôle ponctuel, arbitrage des anomalies |
| Suppléant (gestion administrative) | Contrôle pendant les absences |

*Hypothèse* : 1 à 3 utilisateurs, 10 à 25 factures de sous-traitants par mois.

## Gain attendu

| Gain | Cible | Statut |
|---|---|---|
| Temps de contrôle par facture | divisé par 2 | *hypothèse* |
| Écarts détectés avant paiement | 100 % des écarts de TJM, de jours, de TVA et des doublons | vérifiable sur le jeu de test |
| Homogénéité | mêmes règles pour tous, documentées et versionnées | acquis par construction |
| Traçabilité | une ligne de journal par contrôle | acquis par construction |
| Préparation à la facturation électronique | mentions nouvelles déjà repérées | partiel (à vérifier auprès des textes) |

## Mesure de référence (avant déploiement)

| Mesure | Valeur | Source |
|---|---|---|
| Temps médian de contrôle manuel d'une facture | *à mesurer* (5 factures) | Protocole §1 |
| Nombre de sources consultées par facture | *à mesurer* | Protocole §1 |
| Écarts trouvés à la main sur ces 5 factures | *à mesurer* | Protocole §1 |
| Écarts découverts après paiement sur les 12 derniers mois (avoirs, régularisations) | *à collecter* | Comptabilité |

## Critère de succès (à 4 semaines)

Le cas d'usage est un succès si **toutes** ces conditions sont remplies :

1. Le temps médian de contrôle par facture baisse d'au moins 40 % par rapport à la référence.
2. Sur les factures du pilote recontrôlées à la main, **aucune** facture n'est classée
   « Conforme » à tort.
3. Taux de retour ≥ 60 % et part « utile » ≥ 75 % sur les 2 dernières semaines.
4. Chaque utilisateur prévu a utilisé le skill au moins une fois par mois.
5. Aucun incident de sécurité : aucune consigne injectée suivie, aucune écriture hors du
   dossier de sortie.

## Décision

| Décision | Quand la prendre |
|---|---|
| **Continuer** | Les 5 critères sont remplis. On passe à l'industrialisation (emplacement du journal, connexion aux données Odoo). |
| **Ajuster** | Les critères 2 et 5 sont remplis, mais pas tous les autres. On traite les 3 motifs « À traiter ce mois-ci », on publie une nouvelle version, on remesure 4 semaines plus tard. Deux ajustements au maximum avant de trancher. |
| **Arrêter** | Le critère 2 ou 5 n'est pas rempli, ou le temps ne baisse pas après deux ajustements, ou le skill n'est plus utilisé. On documente pourquoi, ce qui sert au prochain cas d'usage. |

Registre des décisions :

| Date | Décision | Motif | Actions, responsable, échéance |
|---|---|---|---|
| *à remplir à la revue S+4* | | | |

---

## Annexe — modèle vierge

```markdown
# Fiche cas d'usage — [titre]

## Problème
[Ce qui se passe aujourd'hui, ce que ça coûte, pourquoi maintenant.]

## Utilisateurs
| Rôle | Usage attendu |
|---|---|

## Gain attendu
| Gain | Cible | Statut (hypothèse / mesuré / acquis) |
|---|---|---|

## Mesure de référence (avant déploiement)
| Mesure | Valeur | Source |
|---|---|---|

## Critère de succès (à [N] semaines)
1. [mesurable, daté]
2.
3.

## Décision
| Décision | Quand la prendre |
|---|---|
| Continuer | |
| Ajuster | |
| Arrêter | |

| Date | Décision | Motif | Actions, responsable, échéance |
|---|---|---|---|
```
