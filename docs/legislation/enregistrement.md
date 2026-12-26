# Droits d'enregistrement et conservation foncière

The package models registration duties on real-estate acquisitions and company
capital contributions from **2021** (with BO-verified historical rates back to
2007/2008/2012/2016/2017 in the parameter tree, including `terrain_nu` at 4 %
from 17 May 2012 to 11 June 2017 and 5 % from 12 June 2017), gratuitous
transmissions (donations and succession acts) from **2026**, and
land-conservation fees (Décret n° 2-16-375, BO n° 6484).

## Rates

| Operation | Duty | Source |
|---|---|---|
| Acquisition of built premises (residential, commercial, professional, administrative) | **4 %** | CGI art. 133-I-F-1° |
| Acquisition of vacant land or buildings to be demolished | **5 %** | CGI art. 133-I-G-1° |
| Sale of a *fonds de commerce* (going concern) | **6 %** | CGI art. 133-I-A-1° |
| Company formation, **total subscribed capital** ≤ 500,000 DH **and a non-exempt apport** | **1,000 DH fixed** | CGI art. 135-I-1° |
| Company formation, total capital > 500,000 DH **and a non-exempt apport** | **0.5 % on the non-exempt apport**, minimum 1,000 DH | CGI art. 133-I-H and 133-II |
| Cash-only formation | **0** (exempt) | CGI art. 129-IV-23° |

The 500,000 DH threshold is the amount of the capital increase for the
operation, not the post-increase share capital (DGI circular 721); cash apports
count toward it but are excluded from the taxable base.

Proportional duties have a **100 DH minimum** (art. 133-II), raised to **1,000 DH for company formations**. A **2 % additional
duty** applies to acts executed from **1 July 2026** (LF n° 50-25 pour 2026,
art. 7-I and IV-15, BO n° 7465 bis pp. 3836 & 3842) when the deed omits the
payment modalities/references (`references_paiement_omises`) or when payment is
not made via a traceable method under art. 11-II (`paiement_par_moyen_tracable`).
For immovable property the surcharge applies when the **total price exceeds
300,000 DH**; a *fonds de commerce* has no threshold. On a mixed payment (part
cash, part traceable), supplying `montant_paye_en_especes` applies the 2 %
surcharge only to the cash portion (art. 133-III, final paragraph), whereas
omitted references or `paiement_par_moyen_tracable = False` with zero cash
portion apply 2 % to the full price. The act date is `date_acte_enregistrement`,
which defaults to 2026-07-01; set an earlier date for an act concluded before
July 2026.

The land-conservation fee is **1.5 % ad valorem + 100 DH fixed**, with a
**500 DH minimum** on the inscription. The **100 DH certificate of ownership**
is a separate, optional formality exposed by `demande_certificat_propriete`;
it is not part of the inscription tariff.

> Two rates in issue #42 were incorrect: 6 % applies to a *fonds de commerce*,
> not to built commercial premises (4 %), and a company formation is not
> simply 0.5 % — cash contributions are exempt and small non-exempt
> contributions pay a 1,000 DH fixed duty.

## Gratuitous transmissions and succession

**There is no inheritance tax in Morocco.** The 2026 CGI contains no
death-transfer tariff: the estate passes to the heirs without a mutation duty,
whatever the degree of kinship. `droits_mutation_par_deces` is therefore always
zero. The duties that arise on a death concern the acts that record it, and
donations between living persons:

| Act | Duty | Source |
|---|---|---|
| Testament, revocation, mortis causa gift | **200 DH fixed** | CGI art. 135-II-2° |
| Inventory after death (gross assets) | **1 %** | CGI art. 133-I-D-9° |
| Delivery of legacies | **1 %** | CGI art. 133-I-D-4° |
| Partition between co-heirs (net assets) | **1.5 %** | CGI art. 133-I-C-6° |
| Donation to direct line, spouse, siblings, kafala child | **1.5 %** | CGI art. 133-I-C-4° |
| Donation to anyone else — built property | **4 %** | CGI art. 133-I-F-1° |
| Donation to anyone else — vacant land | **5 %** | CGI art. 133-I-G-1° |
| Donation to anyone else — *fonds de commerce* | **6 %** | CGI art. 133-I-A-1° |
| Donation to anyone else — movable property | **3 %** | CGI art. 133-I-B-5° |

The taxable base follows CGI art. 132: the **net assets** to partition for a
partition (debts are deducted), the **value of the donated property without
deduction of charges** for a donation, and the **gross assets** for an
inventory after death. `valeur_biens_transmis` and `passif_successoral` are
separate inputs so that this distinction is explicit:
`base_imposable_transmission` deducts the liabilities only for a partition.

Proportional duties keep the **100 DH minimum** (art. 133-II); the 200 DH
testament duty is fixed. No abatement or allowance exists for donations: the
family rate is a reduced rate, not an exemption.

## Variables

Household:

- `valeur_bien_acquis`, `type_acquisition_immobiliere` (built / vacant land /
  *fonds de commerce*; **no default**, an unset type yields 0);
- `paiement_par_moyen_tracable`, `montant_paye_en_especes`,
  `references_paiement_omises`, `demande_certificat_propriete`;
- `droits_enregistrement`, `frais_conservation_fonciere`,
  `frais_acquisition_immobiliere_totaux`;
- for transmissions: `type_acte_transmission`, `valeur_biens_transmis`,
  `passif_successoral`, `lien_parente_donateur`, `nature_bien_transmis`,
  `base_imposable_transmission`, `droits_transmission_gratuite` and
  `droits_mutation_par_deces` (always zero).

Company: the same inputs and amounts with the `_societe` suffix, plus
`apport_capital_numeraires` (exempt but counted in the 500,000 DH threshold),
`apport_capital_non_exonere`, `apport_capital_total`,
`date_acte_enregistrement` / `date_acte_enregistrement_societe` and
`droits_enregistrement_constitution_societe`.

## What is not modelled

- notary fees, mortgage registration and other professional costs;
- bank-credit and similar specific traceable-payment carve-outs under CGI
  art. 11-II (the caller asserts `paiement_par_moyen_tracable`,
  `montant_paye_en_especes`, and `references_paiement_omises`);
- the share premium (*prime d'émission*), which is excluded from the 500,000 DH
  threshold but included in the 0.5 % base under circular 721; no input is
  provided;
- the exemptions of CGI art. 129 other than the cash-capital exemption, and the
  exemptions listed in article 1 of Décret 2-16-375;
- the 5× built-area limit for land attached to built premises;
- merchandise inventory sold with a *fonds de commerce* (art. 133-I-B-10°);
- the liabilities affecting capital contributions (art. 133-I-H);
- multiple acquisitions in the same entity-year: one value and one type per
  entity and year;
- lease agreements and the other fixed or proportional duties of arts. 127–135;
- for transmissions: the institutional exemptions of CGI art. 129 (e.g. the
  share-transfer exemption of 129-IV-25°, subject to an attestation), the
  usufruct / bare-ownership valuation table of art. 132-I-4° (the value is an
  input), the family home as a distinct asset (it has no special rule since
  there is no death duty), the succession scale by kinship (none exists), and
  the civil devolution of the estate (Moudawana), which the model does not
  reconstruct: `valeur_biens_transmis` is the value declared for the act;
- the rate history before 2026: the 2026 rules apply from 2026-01-01, except the
  2 % surcharge (acts from 2026-07-01). A lone pre-2026 act date is ignored; the
  value, type, payment or certificate input triggers the guard. Any pre-2026
  input for a duty (acquisition value, type, payment method or
  certificate; capital apport, including exempt cash, for the constitution
  duty) raises an error;
- the conservation formalities other than the inscription (morcellement,
  bornage, duplicata, etc.).

## Sources

- [Loi de finances n° 38-07, BO n° 5591 bis](https://www.sgg.gov.ma/BO/bo_fr/2007/bo_5591-bis_fr.pdf)
  (6 % rate on a *fonds de commerce*, applicable from 1 January 2008)
- [Loi de finances n° 22-12, BO n° 6048](https://www.sgg.gov.ma/BO/bo_fr/2012/bo_6048_fr.pdf)
  (4 % rate on built premises)
- [Loi de finances n° 73-16, BO n° 6577 bis](https://www.sgg.gov.ma/BO/bo_fr/2017/BO_6577-bis_Fr.pdf)
  (5 % rate on vacant land, created in 2017)
- [Loi de finances n° 115-12, BO n° 6113 bis](https://www.sgg.gov.ma/BO/bo_fr/2012/BO_6113-bis_Fr.pdf)
  (1,000 DH fixed duty and 500,000 DH threshold)
- [Loi de finances n° 65-20, BO n° 6944 bis](https://www.sgg.gov.ma/Portals/0/BO/2020/BO_6944-bis_Fr.pdf)
  (0.5 % capital rate)
- [Loi de finances n° 50-25, BO n° 7465 bis](https://www.sgg.gov.ma/BO/FR/2873/2025/BO_7465-bis_fr.pdf#page=28)
  (art. 7-I p. 3836 & art. 7-IV-15 [p. 3842](https://www.sgg.gov.ma/BO/FR/2873/2025/BO_7465-bis_fr.pdf#page=34) —
  2 % surcharge for acts from 1 July 2026; 300,000 DH threshold for immovable
  property, no threshold for a *fonds de commerce*, cash-only base on mixed
  payments)
- [CGI, BO 5487-bis](https://www.sgg.gov.ma/BO/bo_fr/2007/bo_5487-bis_fr.pdf)
  (100 DH proportional minimum)
- [Décret n° 2-16-375, BO n° 6484](https://www.sgg.gov.ma/BO/bo_fr/2016/BO_6484_Fr.pdf)
  (conservation-foncière tariff)

## Tests

`openfisca_morocco/tests/enregistrement.yaml` covers built property with and
without the certificate, vacant land, a *fonds de commerce*, the 100 DH and
500 DH floors, the 2 % surcharge, an unset type and a zero acquisition, plus
the transmission acts: no death duty for a spouse, a child, a collateral or an
unrelated beneficiary, partition with liabilities, inventory without deduction
of liabilities, delivery of a legacy, a testament, family donations (child,
spouse, sibling), donations to third parties by asset nature, the 100 DH floor
and an unset kinship;
`openfisca_morocco/tests/test_enregistrement.py` covers company acquisitions,
the certificate, the cash exemption, the fixed 1,000 DH band, the 0.5 % band,
the pre-2026 guards (including the transmission inputs), the 1 July 2026
surcharge start, the absence of a threshold for a *fonds de commerce* and the
300,000 DH boundary.
