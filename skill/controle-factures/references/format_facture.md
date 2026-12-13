# Format des factures XML du POC

> **Format simplifié, inspiré de CII / Factur-X (profil EN 16931), NON conforme à la norme.**
> Il reprend les espaces de noms et les noms d'éléments du *Cross Industry Invoice*
> (UN/CEFACT) pour les champs utiles au contrôle, mais il n'est validé par aucun schéma XSD
> ni par aucune règle Schematron. Une vraie facture Factur-X est un PDF/A-3 qui embarque un
> XML CII complet : son extraction n'est pas couverte par ce POC.

## Espaces de noms

| Préfixe | URI |
|---|---|
| `rsm` | `urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100` |
| `ram` | `urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100` |
| `udt` | `urn:un:unece:uncefact:data:standard:UnqualifiedDataType:100` |

Les dates sont au format `102` (AAAAMMJJ). Les montants utilisent le point décimal
(`6750.00`), sans séparateur de milliers.

## Champs lus par `controle.py`

| Donnée | Chemin (depuis `rsm:CrossIndustryInvoice`) | Terme EN 16931 indicatif |
|---|---|---|
| Numéro | `rsm:ExchangedDocument/ram:ID` | BT-1 |
| Date d'émission | `rsm:ExchangedDocument/ram:IssueDateTime/udt:DateTimeString` | BT-2 |
| Notes (champ libre) | `rsm:ExchangedDocument/ram:IncludedNote/ram:Content` (+ `ram:SubjectCode`) | BT-22 / BT-21 |
| Désignation (champ libre) | `…/ram:IncludedSupplyChainTradeLineItem/ram:SpecifiedTradeProduct/ram:Name` | BT-153 |
| Prix unitaire (TJM) | `…/ram:SpecifiedLineTradeAgreement/ram:NetPriceProductTradePrice/ram:ChargeAmount` | BT-146 |
| Quantité (jours) | `…/ram:SpecifiedLineTradeDelivery/ram:BilledQuantity` (`unitCode="DAY"`) | BT-129 |
| Total de ligne | `…/ram:SpecifiedLineTradeSettlement/ram:SpecifiedTradeSettlementLineMonetarySummation/ram:LineTotalAmount` | BT-131 |
| Fournisseur : nom, SIREN, ville | `…/ram:ApplicableHeaderTradeAgreement/ram:SellerTradeParty/` `ram:Name`, `ram:SpecifiedLegalOrganization/ram:ID` (`schemeID="0002"`), `ram:PostalTradeAddress/ram:CityName` | BT-27, BT-30, BT-37 |
| Client : nom, SIREN, ville | `…/ram:BuyerTradeParty/` (mêmes sous-éléments) | BT-44, BT-47, BT-52 |
| Bon de commande | `…/ram:ApplicableHeaderTradeAgreement/ram:BuyerOrderReferencedDocument/ram:IssuerAssignedID` | BT-13 |
| Période facturée | `…/ram:ApplicableHeaderTradeSettlement/ram:BillingSpecifiedPeriod/ram:StartDateTime` et `ram:EndDateTime` | BT-73, BT-74 |
| Motif d'exonération (293 B) | `…/ram:ApplicableHeaderTradeSettlement/ram:ApplicableTradeTax/ram:ExemptionReason` | BT-120 |
| Taux de TVA | `…/ram:ApplicableTradeTax/ram:RateApplicablePercent` | BT-119 |
| Échéance | `…/ram:SpecifiedTradePaymentTerms/ram:DueDateDateTime/udt:DateTimeString` | BT-9 |
| Total HT | `…/ram:SpecifiedTradeSettlementHeaderMonetarySummation/ram:TaxBasisTotalAmount` | BT-109 |
| Total TVA | `…/ram:SpecifiedTradeSettlementHeaderMonetarySummation/ram:TaxTotalAmount` (à défaut `ram:ApplicableTradeTax/ram:CalculatedAmount`) | BT-110 |
| Total TTC | `…/ram:SpecifiedTradeSettlementHeaderMonetarySummation/ram:GrandTotalAmount` | BT-112 |

`…` = `rsm:SupplyChainTradeTransaction`.

## Écarts assumés avec la norme

- **Mentions françaises portées par des notes.** La catégorie d'opération (« Catégorie
  d'opération : prestation de services ») et l'option pour les débits (« Option pour le
  paiement de la taxe d'après les débits ») sont écrites en clair dans une note
  `ram:IncludedNote` avec le code `REG`. La façon officielle de porter ces informations dans
  un CII / Factur-X relève des spécifications de la réforme de la facturation électronique :
  **à vérifier auprès des textes et spécifications en vigueur** avant toute industrialisation.
- **Une seule TVA, un seul taux** par facture (pas de ventilation multi-taux).
- **Pas de contrôle de schéma** : les éléments non listés ci-dessus sont ignorés, et l'ordre
  des éléments n'est pas vérifié.
- Le SIREN est lu dans `SpecifiedLegalOrganization/ram:ID` quel que soit le `schemeID`.

## Sécurité de lecture

Avant toute analyse, le script refuse les fichiers de plus de 1 Mo, les fichiers qui ne sont
pas en UTF-8 et ceux qui contiennent une déclaration `DOCTYPE` ou `ENTITY`. Les commentaires
XML sont ignorés par l'analyseur et ne sont donc jamais lus comme contenu.

## Ajouter une facture de test

Copier une facture existante de `data/fictives/factures/`, modifier les valeurs, puis
relancer `controle.py`. Pour un nouveau sous-traitant, compléter aussi `fournisseurs.csv`,
`bons_de_commande.csv` et créer le CRA `cra/<CODE>_<AAAA-MM>.csv`.
