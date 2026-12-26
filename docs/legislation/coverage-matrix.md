# Coverage matrix

Instrument-level register of what `openfisca-morocco` models. `docs/coverage.md`
explains the modeled pipelines in detail; this page is the honest summary: for
each instrument, whether it is modeled, partial, planned, undecided or
excluded, and why.

Statuses:

| Status | Meaning |
|---|---|
| `modeled` | The rules are encoded and tested. |
| `partial` | Some rules are encoded; the missing part is named. |
| `planned` | Tracked by an open issue. |
| `undecided` | Assessed by an open issue before any commitment. |
| `excluded` | Deliberately out of scope, with a reason. |

## Income tax (IR)

| Instrument | Status | Modeled as | Source | Issue |
|---|---|---|---|---|
| Salaries and assimilated income, progressive scale, family deduction | `partial` | `salaire_brut_imposable` → `impot_sur_le_revenu` (2007+), including overtime, allowances and benefits in kind | CGI arts. 56–74 | Art. 59 B/C forfait categories not modelled |
| Monthly payroll withholding | `modeled` | `ir_prelevement_source_mensuel` (2016+) | CGI arts. 73-I, 74 | — |
| Professional expenses (forfait) | `modeled` | `frais_professionnels`, `frais_professionnels_mensuel` | CGI art. 59 | — |
| Rental income and withholding | `modeled` | `revenus_fonciers_bruts`, `retenue_fonciere` | CGI arts. 64-II, 160 bis | — |
| Capital and investment income (liberatory) | `modeled` | `impot_capitaux_mobiliers`, `impot_sur_le_revenu_menage` | CGI | 2026+ |
| Real-estate capital gains | `modeled` | `impot_plus_value_immobiliere` | CGI | 2026+ |
| Foreign income | `modeled` | `revenu_etranger_imposable` (gross) | CGI art. 25 | 2026+ |
| Professional regimes (net réel, net simplifié, CPU, auto-entrepreneur) | `partial` | `regime_professionnel` → `impot_regimes_professionnels`, `cotisations_independant` (net réel 2007+, simplified/CPU/auto-entrepreneur 2022+) | CGI arts. 40-I, 73-III ; lois 98-15, 99-15 | the forfait income is a caller input (`revenu_forfaitaire_independant`); the pension opt-in threshold and the 2023 80,000 DH single-client 30 % withholding are not modelled |
| Retirement income | `partial` | Gross pensions `pension_vieillesse_cnss`, `pension_invalidite_cnss`, `pension_survivants_cnss`, `pension_retraite_rcar`; IR on pensions via `pension_nette_imposable_annuelle` and `reduction_ir_pensions_regimes_base` (2007+); career reconstruction and revalorisation not modelled | Dahir 1-72-184; décret 2-77-551; CGI arts. 57-27°, 60-I | Art. 76 foreign-pension 80 % reduction not modelled |
| Agricultural income | `excluded` | — | CGI arts. 46–51 (forfait fixed by communal commissions) and 91-I-A (VAT exemption); see [`agriculture.md`](agriculture.md) | assessed in #95 (closed) |

## Corporate tax

| Instrument | Status | Modeled as | Source | Issue |
|---|---|---|---|---|
| Impôt sur les sociétés and cotisation minimale | `modeled` | `is_net_a_payer`, `cotisation_minimale` (Company, 2023+ convergence trajectory & 2014+ CM minimum) | CGI arts. 19, 144, 247-XXXVII-A | — |

## Indirect taxation

| Instrument | Status | Modeled as | Source | Issue |
|---|---|---|---|---|
| VAT rates, taxable base and deduction prorata | `modeled` | `tva_*` (2004–2026) | CGI arts. 88–106 | — |
| Excise duties (tobacco, alcohol, fuel) and price compensation | `partial` | `accises.tic` parameters (cigarettes, drinks, selected energy products) and `accises.compensation` (dated butane, sugar and flour subsidies) | Dahir 1-77-340 art. 9; finance laws; Cour des comptes compensation report | no open issue: TIC lines without a published table are not modelled |
| Stamp duties and insurance premium tax | `modeled` | `droit_timbre`, `taxe_assurance` (2026+) | CGI arts. 249–253 and 283–284 | — |

## Social contributions and benefits

| Instrument | Status | Modeled as | Source | Issue |
|---|---|---|---|---|
| CNSS and AMO contributions, employer charges, TFP | `modeled` | `cotisation_cnss_*`, `cotisation_amo_*`, `cotisations_sociales_*` | Dahir 1-72-184, Loi 65-00, Décret 2-01-2723 | — |
| Bounded AMO reimbursement (CNSS, TNR, ALD/ALC) | `modeled` | `remboursement_amo`, `reste_a_charge_amo`, `taux_remboursement_amo` | Loi 65-00 (art. 7–9, 12), Décret 2-05-737, Décret 2-05-733 | — |
| Family allowances (CNSS) | `modeled` | `allocations_familiales`, `remplit_condition_salaire_af`, `remplit_condition_108_jours_af` | Dahir 1-72-184 arts. 38–41 (art. 40 as amended by Loi 17-02), Décrets 2-08-358 arts. 1–3, 2-19-750, 2-23-715 | 2008-07+ |
| Direct social assistance (ASD) and school allowance | `modeled` | `aide_sociale_directe`, `aide_rentree_scolaire`, `prime_exceptionnelle_asd` | Loi 58-23, Décrets 2-23-1067/1068 | 2023-12+ |
| Unemployment benefit (IPE) | `modeled` | `eligible_ipe`, `salaire_reference_ipe`, `indemnite_perte_emploi_mensuelle`, `mois_restants_ipe` | Loi 03-14 arts. 46 bis–sexies, Décret 2-14-540 | — |
| Self-employed social contributions (AMO/CNSS, Loi 98-15) | `modeled` | `amo_independant`, `retraite_independant`, `cotisations_independant` | Loi 98-15 | — |
| CNSS short-term benefits (sickness, maternity, death grant) | `modeled` | `indemnite_journaliere_maladie`, `indemnite_journaliere_maternite`, `allocation_deces` | Dahir 1-72-184 arts. 32–38 & 43–46; Loi 2-91; Loi 17-02; Décret 2-91-52 | — |

## Labour code

| Instrument | Status | Modeled as | Source | Issue |
|---|---|---|---|---|
| SMIG floor, seniority bonus, legal severance | `modeled` | `salaire_conforme_smig`, `prime_anciennete_legale`, `indemnite_licenciement_legale` (2004-07+) | Code du travail arts. 350, 353, 356, 52–53 | — |
| Overtime, allowances, benefits in kind, paid leave | `modeled` | `remuneration_heures_supplementaires`, `heures_supplementaires_conformes`, `conges_jours_acquis`; benefits and allowances enter `salaire_brut_global` (2004-07+) | Code du travail arts. 196–202, 231–232, 238; Décret 2-04-570 | — |

## Registration duties

| Instrument | Status | Modeled as | Source | Issue |
|---|---|---|---|---|
| Registration duties and land-conservation fees on acts, acquisitions and company capital | `modeled` | `droits_enregistrement*` (2026+) | CGI arts. 133, 135; Décret 2-16-375 | — |
| Inheritance and donation duties | `modeled` | `droits_transmission_gratuite`, `droits_mutation_par_deces`; there is no inheritance tax, only registration duties on donations and succession acts | CGI 2026, arts. 127–135 | — |

## Local taxes

| Instrument | Status | Modeled as | Source | Issue |
|---|---|---|---|---|
| Taxe d'habitation, taxe de services communaux, taxe professionnelle | `modeled` | `taxe_habitation`, `taxe_services_communaux`, `taxe_professionnelle` (annual, 2008+); the commune valuation and rates are caller inputs | Loi 47-06 | — |
| Taxe sur les terrains urbains non bâtis | `modeled` | `taxe_terrains_urbains_non_batis` (annual, 2008+); the commune tariff is a caller input within the legal bounds | Loi 47-06 arts. 39–49 | — |
| Taxe sur les débits de boissons et taxe de séjour | `modeled` | `taxe_debits_boissons`, `taxe_sejour` (Company, annual, 2008+); municipal rate/tariff clamped to legal bounds; from 2021 (Loi 07-20) riads category (art. 73-d) and end of the art. 71 establishment exemptions | Loi 47-06 arts. 64–76, mod. Loi 07-20 | — |

## Retirement

| Instrument | Status | Modeled as | Source | Issue |
|---|---|---|---|---|
| CNSS and RCAR pensions, survivors, disability | `partial` | `pension_vieillesse_cnss`, `pension_invalidite_cnss`, `pension_survivants_cnss`, `pension_retraite_rcar` | Dahir 1-72-184 arts. 47–61; décret 2-77-551; décret 2-20-935 | career reconstruction and revalorisation of pensions in payment are not modelled |

## Explicitly excluded

| Instrument | Status | Reason |
|---|---|---|
| Full care-basket health reimbursement | `excluded` | Needs acts, tariffs and consumption patterns; no peer country package models it. A bounded AMO reimbursement calculator (`remboursement_amo`) covers the statutory 70 % / 90 % TNR subset. |
| Public-sector pay and pensions (CMR) | `excluded` | HR-specific scales, not a household tax-benefit rule. |
| Customs duties | `excluded` | Separate legal domain (tariff nomenclature, origin, procedures); no active OpenFisca package models it. |
| Informal-sector income | `excluded` | No assessable base; a proxy would be a guess. |
| Individual survey microdata | `undecided` | Nothing shipped: #146 mapped the public ENCDM files (no income variables) and #147 refreshed the assessment. HCP broad-diffusion files: no microdata licence found, redistribution needs written HCP confirmation. A data repository is tracked by #151. |

## Keeping this page current

A new domain is added here in the same pull request that models it (or that
excludes it with a decision). A `planned` row must link an open issue; if the
issue is closed without modeling, the row becomes `excluded` with the reason.
