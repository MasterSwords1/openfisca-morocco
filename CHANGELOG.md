## 0.26.0 - 2026-12-26

- **Impôt sur le revenu**: encode BO-verified 2007–2008 (LF n° 43-06) and 2009 (LF n° 40-08) IR progressive scales, family-charge deductions (180 DH / 360 DH), and professional-expense rates/caps (17 % / 24 000 DH and 20 % / 28 000 DH), unlocking annual IR simulations back to 2007 (#212).
- Unlock pre-2026 IR pension taxation (2007–2025), including historical CGI art. 60-I abatements (40 % in 2007–2012, flat 55 % in 2013, 55 %/40 % in 2014–2019, 60 %/40 % in 2020–2022, 70 %/40 % from 2023) and the 2025 transitional 50 % IR reduction on base-scheme pensions only (`reduction_ir_pensions_regimes_base`, LF 60-24 art. 8-IV-8) (#213).
- Fix RCAR proportional retirement bug (`abattement_proportionnelle` set to `0.0` per Dahir 1-77-216 art. 21; 30 % cap in Décret 2-20-935 art. 33 applies only to early retirement), encode 1977 vs 2021 RCAR early-retirement reduction schedule (`0.4 %`/mo max `24 %` → `0.5 %`/mo max `30 %`), and encode CNSS Loi 02-24 art. 57 survivor-pension 1,320-day minimum threshold (`survivants.duree_minimum_jours`) (#214).
- Back-date registration duties to 2021 (`DEBUT_ENREGISTREMENT = 2021`, with BO-verified historical rates from 2007/2008/2012/2016/2017 including `terrain_nu` 4 % from 2012-05-17 → 5 % from 2017-06-12), professional regimes to 2022 (`DEBUT_REGIMES_PROFESSIONNELS = 2022`, with historical net simplifié 2007, auto-entrepreneur 2014/2019, and CPU 2021/2022 BO dates), and historical dividend rate (15 % 2007–2022); add candidate-domain evaluation note (`docs/project/candidate-domains.md`) (#215).
- **Code du travail & Allocations familiales**: model SMAG (2004–2026, incl. April 1 split dates in 2025/2026), historical textile SMIG (2008–2013), `salaire_conforme_smag` (art. 357), and agricultural 60 % SMAG floor in CNSS family allowances (#222).
- **Enregistrement**: apply CGI art. 133-III 2 % surcharge only to the cash portion on mixed payments (`montant_paye_en_especes`) and add explicit omitted-references flag (`references_paiement_omises`) for households and companies (#223).
- **Impôt sur les sociétés**: model LF n° 50-25 pour 2026 CGI art. 19-I-C five-year microfinance SA exclusion from the 40 % rate (#224).
- **Impôt sur le revenu**: model CGI art. 144 cotisation minimale for IR professional income (RNR/RNS: 2007–2026 rates, 1 500 DH floor, 4 % liberal professions, 3-year startup exemption, and art. 144-I-E proportional regularisation) (#225).
- Encode the RCAR statutory salary ceiling (`multiplicateur_plafond`, `salaire_plafond_annuel`, `salaire_plafond_mensuel`, 1978–2025, from 36 000 DH/year to 257 328 DH/year per Dahir 1-77-216 art. 17, Décret 2-77-551 arts. 28 & 35, Décret 2-20-935 arts. 35–36, and CNRA `data.gov.ma`) and cap SAMCR in `pension_retraite_rcar` (#227).
- **Tooling**: eliminate parallel-PR merge conflicts by supporting `changelog.d/` fragments for batched releases (`scripts/cut_release.py`), generating Explorer variable categories from module names (`explorer/module_categories.json`, `explorer/generate_variable_categories.js`), and accepting per-file `metadata.verified` dates in `test_parameter_vintage.py`.

## 0.25.0

* Minor change (historical values of CNSS family allowance amounts, 1979-2008).
* Impacted areas: `openfisca_morocco/parameters/prestations_sociales/allocations_familiales/cnss.yaml`,
  `openfisca_morocco/tests/test_allocations_familiales.py`,
  `openfisca_morocco/tests/test_adversarial_allocations_familiales.py`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - `montant_enfants_1_a_3`: 36 DH (1979-01-01, décret 2-78-622, BO 3469 p. 258), 54 DH (1988-01-01, décret 2-87-745, BO 3923 p. 47), 80 DH (1991-01-01, décret 2-91-51, BO 4088 p. 105), 100 DH (1994-07-01, décret 2-94-529, BO 4268 p. 401-402), 150 DH (1996-07-01, décret 2-96-808, BO 4436 p. 785-786), before the existing 200 DH (2008-07-01).
  - `montant_enfants_4_a_6`: 36 DH from 1979-01-01 (same amount for every rank before 1988).
  - The pre-2008 wage condition was a fixed amount (80 DH in 1979, 500 DH from 21 March 2002, décret 2-01-2722, BO 4988 p. 159), not a share of the SMIG; it is documented but not modelled, so `part_smig_minimale` and `plafond_enfants` still start on 2008-07-01 and `allocations_familiales` before that date still raises `ParameterNotFoundError`.
  - All texts read on the page images of the French edition (édition de traduction officielle) of the Bulletin officiel.

## 0.24.3 - [#205](https://github.com/MasterSwords1/openfisca-morocco/issues/205)

* Patch release (reorganize `docs/` into structured subdirectories, modernize `README.md`/`README.fr.md`/`docs/index.md`, remove stale `ROADMAP.md` and legacy `.github/ISSUE_TEMPLATE.md`, and upgrade `mkdocs.yml`).
* Impacted areas: `docs/`, `mkdocs.yml`, `scripts/`, `README.md`, `README.fr.md`,
  `ROADMAP.md`, `CITATION.cff`, `explorer/README.md`, `.github/`,
  `openfisca_morocco/variables/retraite.py`, `openfisca_morocco/parameters/accises/tic.yaml`,
  `openfisca_morocco/tests/test_api_surface.py`, `openfisca_morocco/tests/test_parameter_vintage.py`,
  `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - Group documentation under `docs/{legislation,api,explorer,guides,project}/` (including `docs/guides/notebooks/`) and update all internal links, `scripts/build_notebooks.py`, and references.
  - Rewrite `README.md`, `README.fr.md`, and `docs/index.md` in a lean OpenFisca package style with direct links to the docs site and live Parameters Explorer.
  - Remove redundant `ROADMAP.md` and `docs/project/roadmap.md` (work is tracked directly in GitHub Issues and Milestones).
  - Merge duplicate `- Project:` sections in `mkdocs.yml`, enable Material `navigation.tabs` / `navigation.top` / `search.highlight`, and delete legacy duplicate `.github/ISSUE_TEMPLATE.md`.

## 0.24.2 - [#204](https://github.com/MasterSwords1/openfisca-morocco/issues/204)

* Patch release (replace remaining non-authoritative source URLs with official BO/DGI sources and delete obsolete scratchpad/vendor docs).
* Impacted areas: `openfisca_morocco/variables/ir_patrimoine.py`,
  `openfisca_morocco/variables/ir_regimes_professionnels.py`,
  `openfisca_morocco/variables/ir_deductions_globales.py`,
  `openfisca_morocco/data/tva_article15_catalog.json`,
  `openfisca_morocco/data/tva_lar_2006_article101.json`,
  `openfisca_morocco/data/tva_article100_rates.json`,
  `openfisca_morocco/tests/fixtures/public_anchors.yaml`,
  `openfisca_morocco/tests/test_tva_article15.py`,
  `docs/`, `mkdocs.yml`, `README.md`, `README.fr.md`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - Replace all 30 `maloi.ma` `Variable.reference` URLs in `ir_*.py` and 10 links in `docs/impot-revenu-categories.md` with official DGI CGI (`www.tax.gov.ma`) references.
  - Replace `fr.scribd.com` (`tva_article15_catalog.json`) with BO n° 3818 (p. 7, Loi n° 30-85 art. 15) / BO n° 4965 bis (p. 1415, LF n° 44-01 pour 2002 art. 9), and `ajconsulting.ma` (`tva_lar_2006_article101.json`) with BO n° 5382 bis (p. 46, LF n° 35-05 pour 2006 art. 101).
  - Delete obsolete vendor/scratchpad docs (`docs/tva-source-review.md`, `docs/aide-sociale-directe-notes/`, `docs/work-packages/`, `docs/evidence/`).
  - Enrich `public_anchors.yaml` worked examples with official BO / CGI primary-source citations.

## 0.24.1 - [#203](https://github.com/MasterSwords1/openfisca-morocco/issues/203)

* Patch release (CNSS contributions: align effective date to `2002-04-01` and add BO n° 4988 pp. 159–160 folios and 7.50 % 2002 employer family-allowance rate from Décret n° 2-01-2723).
* Impacted areas: `openfisca_morocco/parameters/prestations_sociales/cotisations/cnss.yaml`,
  `openfisca_morocco/tests/test_cotisations_sociales.py`,
  `openfisca_morocco/data/parameter_vintage.json`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - Move `plafond_mensuel`, `court_terme.{salarie,employeur}`, and `long_terme.{salarie,employeur}` start date from `2002-07-11` (left over from the nonexistent Décret n° 2-02-175) to `2002-04-01` (Décret n° 2-01-2723 art. 6, BO n° 4988 du 21 mars 2002, pp. 159–160).
  - Add the `2002-04-01` employer family-allowance contribution rate (`7.50 %`, Décret n° 2-01-2723 art. 1er, BO n° 4988 p. 159) before the `2009-01-01` reduction to `6.40 %` (Décret n° 2-08-359).

## 0.24.0 - [#196](https://github.com/MasterSwords1/openfisca-morocco/issues/196)

* Minor release (pensions: fix CGI art. 60-I abattement history and implement CNSS Loi n° 02-24 / Décret n° 2-25-265).
* Impacted areas: `openfisca_morocco/parameters/impot_revenu/pensions.yaml`,
  `openfisca_morocco/parameters/prestations_sociales/retraites/cnss.yaml`,
  `openfisca_morocco/variables/impot_pensions.py`,
  `openfisca_morocco/variables/retraite.py`,
  `openfisca_morocco/tests/test_impot_pensions.py`,
  `openfisca_morocco/tests/test_retraite.py`,
  `openfisca_morocco/tests/retraite.yaml`,
  `openfisca_morocco/data/parameter_vintage.json`,
  `docs/retraite.md`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - CGI art. 60-I (`impot_revenu/pensions.yaml`): replace erroneous LF 48-09 (2010) and LF 70-15 (2016) citations with primary-source BO-verified history (LF 43-06 for 2007: 40%; LF 115-12 for 2013: 55%; LF 110-13 for 2014 & LF 100-14 for 2015: 168 000 DH threshold and 40% surplus; LF 70-19 for 2020: 60%; LF 50-22 for 2023: 70%).
  - CNSS pensions (`prestations_sociales/retraites/cnss.yaml`, `variables/retraite.py`): implement Loi n° 02-24 (BO n° 7383) and Décret n° 2-25-265 (BO n° 7399) from 2023-01-01: proportional old-age pension from 1 320 days (`round_(0.5 * jours / 3240, 4)`), tiered old-age minimum (600 / 700 / 800 / 900 / 1 000 DH), 1 000 DH invalidity minimum, and art. 13 exclusion for insured persons born before 1963-01-01.

## 0.23.2 - [#195](https://github.com/MasterSwords1/openfisca-morocco/pull/195)

* Patch release (taxes locales: align taxe de séjour, TNB effective date and BO folios with Loi n° 07-20 and Loi n° 14-25).
* Impacted areas: `openfisca_morocco/parameters/taxes_locales/taxe_sejour.yaml`,
  `openfisca_morocco/parameters/taxes_locales/taxe_terrains_urbains_non_batis.yaml`,
  `openfisca_morocco/parameters/taxes_locales/taxe_professionnelle.yaml`,
  `openfisca_morocco/parameters/taxes_locales/taxe_habitation.yaml`,
  `openfisca_morocco/variables/taxes_locales_indirectes.py`,
  `openfisca_morocco/variables/taxes_locales.py`,
  `openfisca_morocco/tests/taxes_locales_indirectes.yaml`,
  `openfisca_morocco/tests/test_taxes_locales_indirectes.py`,
  `openfisca_morocco/data/parameter_vintage.json`,
  `docs/taxes-locales.md`, `docs/coverage-matrix.md`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - Taxe de séjour (Loi n° 07-20, BO n° 7014, art. 71 p. 1197 and art. 73 p. 1194, in force 1 January 2021 per art. 6 p. 1199): add `tarif_communal.riad_maison_touristes` (10–25 DH, art. 73-d) and the `riad_maison_touristes` category; from 2021 the former `exonere` establishments (unclassified hotels, pensions, campings, youth hostels) are no longer exempt (art. 71 now exempts only children under 12) and fall under the residual category 73-g (2–5 DH). The 2007 star-rating scale is kept: the 2021 art. 73-b is printed as dots in the BO.
  - Comments only: the art. 73-b star scale and the art. 9-II minimum duty (300/600/1 200 DH with an urban perimeter, 200/300/400 DH without) are confirmed by the Adala consolidated text of Loi 47-06 as of 3 July 2025 (pp. 14 and 45); values unchanged.
  - TNB (Loi n° 14-25, art. 4: in force on publication in the BO): move the new art. 45 zones from 2025-07-03 (French translation, BO n° 7418) to 2025-06-12 (BO n° 7412, Arabic general edition) and fix the broken BO 7418 link (`/BO/FR/2873/2025/BO_7418_fr.pdf`).
  - Fix BO folios: Loi 07-20 art. 9-II and 10-II p. 1190 (was 1191); Loi 47-06 art. 10-II p. 1265 (was 1264), art. 45 p. 1270 (was 1271), art. 22-I-B and 22-II p. 1267 (was 1266).

## 0.23.1

* Patch release (CNSS short-term benefits: dated history of the sickness waiting period and of the maternity leave duration, read on the BO images).
* Impacted areas: `openfisca_morocco/parameters/prestations_sociales/prestations_court_terme.yaml`,
  `openfisca_morocco/data/parameter_vintage.json`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - `maladie.delai_carence_jours`: the 1972 reference cited art. 34 of BO n° 3121 for « 4ème jour », but the 1972 text leaves the starting point to a decree (« Le point de départ du début de la période ouvrant droit à l'indemnité est déterminé par décret », p. 1153). Now `0` from `1992-12-30` (Loi n° 2-91 : « à compter du premier jour de l'incapacité », BO n° 4183 bis, p. 678) and `3` from `2004-11-18` (Loi n° 17-02 : « à partir du quatrième jour », BO n° 5266, p. 2056); the 1972 value is left undefined.
  - `maternite.duree_maximale_jours`: add `70` from `1972-08-23` (art. 37 : dix semaines dont six après l'accouchement, BO n° 3121, p. 1153) and `84` from `1992-12-30` (Loi n° 2-91 : douze semaines dont six après, BO n° 4183 bis, p. 678), before `98` from `2004-11-18`.

## 0.23.0 - [#191](https://github.com/MasterSwords1/openfisca-morocco/issues/191)

* Minor release (bounded AMO reimbursement calculator — Loi n° 65-00 & Décret n° 2-05-737 / 2-05-733).
* Impacted areas: `openfisca_morocco/parameters/prestations_sociales/remboursement_amo.yaml`,
  `openfisca_morocco/variables/remboursement_amo.py`,
  `openfisca_morocco/data/parameter_vintage.json`,
  `openfisca_morocco/tests/remboursement_amo.yaml`,
  `openfisca_morocco/tests/test_remboursement_amo.py`,
  `explorer/patches/legislation-explorer.patch`,
  `docs/coverage-matrix.md`, `ROADMAP.md`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - Add `prestations_sociales/remboursement_amo.yaml` (`taux_standard: 0.70`, `taux_ald_hopital_public: 0.90`, effective `2005-08-18`) with date-keyed `metadata.reference` to Décret n° 2-05-737 (BO n° 5344 du 18 août 2005, p. 613).
  - Add `openfisca_morocco/variables/remboursement_amo.py` on `Person` (`MONTH`) implementing `eligible_remboursement_amo`, `taux_remboursement_amo`, `remboursement_amo` (bounded by TNR, Loi 65-00 art. 9 & 12), and `reste_a_charge_amo`, with AT/MP (art. 7, al. 2) and art. 8 exclusions.
  - Register all 9 new variables in `explorer/patches/legislation-explorer.patch`.
  - Add YAML and Python adversarial tests (`remboursement_amo.yaml`, `test_remboursement_amo.py`).

## 0.22.2 - [#190](https://github.com/MasterSwords1/openfisca-morocco/issues/190)

* Patch release (replace remaining secondary parameter/variable references with verified SGG BO PDFs, add `code_travail` folios, and sync `ROADMAP.md` / `README.md` / `README.fr.md`).
* Impacted areas: `openfisca_morocco/parameters/prestations_sociales/aide_sociale_directe.yaml`,
  `openfisca_morocco/parameters/prestations_sociales/allocations_familiales/cnss.yaml`,
  `openfisca_morocco/parameters/code_travail/conge_paye.yaml`,
  `openfisca_morocco/parameters/code_travail/heures_supplementaires.yaml`,
  `openfisca_morocco/variables/aide_sociale_directe.py`,
  `openfisca_morocco/variables/aide_rentree_scolaire.py`,
  `openfisca_morocco/variables/aide_speciale_enfants_places.py`,
  `openfisca_morocco/variables/prime_exceptionnelle_asd.py`,
  `openfisca_morocco/variables/allocations_familiales.py`,
  `openfisca_morocco/variables/cotisations_sociales.py`,
  `openfisca_morocco/variables/retraite.py`,
  `ROADMAP.md`, `README.md`, `README.fr.md`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - Replace the last 3 secondary URLs in `parameters/` (`aide_speciale_enfant_place.montant_mensuel`, `prime_exceptionnelle.mois_max`, `part_smig_minimale`) with verified official SGG BO PDFs (`BO_7468_Ar.pdf#page=4`, `BO_7530_Ar.pdf`, `BO_5649_ar.pdf#page=7`).
  - Replace 10 `sans folio` entries in `code_travail/conge_paye.yaml` (`p. 4040`, `BO_5167_ar.pdf#page=74`) and `code_travail/heures_supplementaires.yaml` (`p. 4032`, `BO_5167_ar.pdf#page=66`).
  - Replace secondary `anss.gov.ma`, `cnss.ma`, and `rcar.ma` `reference` URLs across 7 variable modules with verified official SGG BO PDF URLs.
  - Sync `ROADMAP.md`, `README.md`, and `README.fr.md` to reflect modeled CNSS short-term benefits (IJM, IJMat, death grant) and local indirect taxes (*taxe de séjour*, *taxe sur les débits de boissons*).

## 0.22.1 - [#188](https://github.com/MasterSwords1/openfisca-morocco/issues/188)

* Patch release (verified BO folios for CNSS short-term benefits and coverage matrix refresh).
* Impacted areas: `openfisca_morocco/parameters/prestations_sociales/prestations_court_terme.yaml`,
  `docs/coverage-matrix.md`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - Replace the last two `point à vérifier` notes in `prestations_court_terme.yaml` with visually verified official SGG BO folios:
    - **Loi n° 2-91** (Dahir n° 1-91-130 du 9 novembre 1992, BO n° 4183 bis du 30 décembre 1992, p. 678, `#page=88`): raises IJMat (art. 38) from 50 % to 100 % and unifies IJM (art. 35) at 2/3 with a 2/3 SMIG floor.
    - **Décret n° 2-91-52** du 20 février 1991 (BO n° 4088 du 6 mars 1991, p. 106, `#page=8`): fixes the `allocation au décès` minimum (Décret 2-72-541 art. 12) at 10 000 DH effective `1991-01-01`.
  - Refresh `docs/coverage-matrix.md` to reflect IS `2023+`, CNSS short-term benefits (`modeled`), and local indirect taxes (`taxe_debits_boissons`, `taxe_sejour`).

## 0.22.0 - [#184](https://github.com/MasterSwords1/openfisca-morocco/issues/184)

* Minor change (new local indirect taxes: *taxe de séjour* and *taxe sur les débits de boissons*).
* Impacted periods: 2008-01-01 onwards.
* Impacted areas: `openfisca_morocco/parameters/taxes_locales/taxe_debits_boissons.yaml`,
  `openfisca_morocco/parameters/taxes_locales/taxe_sejour.yaml`,
  `openfisca_morocco/variables/taxes_locales_indirectes.py`,
  `openfisca_morocco/tests/taxes_locales_indirectes.yaml`,
  `openfisca_morocco/tests/test_taxes_locales_indirectes.py`,
  `explorer/patches/legislation-explorer.patch`,
  `openfisca_morocco/data/parameter_vintage.json`,
  `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - Model **taxe sur les débits de boissons** (Loi n° 47-06, arts. 64–69, BO n° 5584 p. 1273) on `Company` (`YEAR`) with municipal rate clamping in the 2 %–10 % statutory band (art. 66) on gross beverage receipts excluding VAT (art. 65).
  - Model **taxe de séjour** (Loi n° 47-06, arts. 70–76, BO n° 5584 pp. 1273–1274, mod. Loi n° 07-20 BO n° 7014) on `Company` (`YEAR`) across all art. 73 accommodation brackets (`luxe` 15–30 DH, `5★`/clubs privés 10–25 DH, `4★`/villages de vacances 5–10 DH, `3★`/résidences touristiques 3–7 DH, `1–2★`/autres 2–5 DH), with art. 71 exemptions (unclassified/exempt establishments and children under 12).
  - Register all 8 new variables in the Legislation Explorer patch and record both parameter files in `parameter_vintage.json`.

## 0.21.0 - [#183](https://github.com/MasterSwords1/openfisca-morocco/issues/183)

* CNSS short-term benefits (*prestations à court terme*): IJM, IJMat, and death grant (*allocation au décès*).
* Impacted areas: `openfisca_morocco/parameters/prestations_sociales/prestations_court_terme.yaml`,
  `openfisca_morocco/variables/prestations_court_terme.py`,
  `openfisca_morocco/tests/prestations_court_terme.yaml`,
  `openfisca_morocco/tests/test_prestations_court_terme.py`,
  `explorer/patches/legislation-explorer.patch`,
  `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - **IJM (`indemnite_journaliere_maladie`):** 54-day affiliation in 6 months (waived for non-work accidents), 3-day waiting period, 364-day cap over 24 months, 2/3 of capped SJM (6,000 DH/month) with 2/3 SMIG floor, AT/MP exclusion, and employer salary-maintenance cap (Dahir 1-72-184 arts. 32–36).
  - **IJMat (`indemnite_journaliere_maternite`):** 54-day affiliation in 10 months, 14-week (98-day) duration (Loi 17-02, BO 5266), 100% of capped SJM (arts. 37–38).
  - **Allocation au décès (`allocation_deces`):** 60× capped SJM with 10,000 DH floor (12,000 DH cap) for dependents, or actual funeral expenses capped at 30× SJM for third parties without dependents (arts. 43–46).

## 0.20.3 - [#182](https://github.com/MasterSwords1/openfisca-morocco/issues/182)

* IS 2023–2026 convergence trajectory and BO page-fragment verifications.
* Impacted areas: `openfisca_morocco/parameters/impot_societes/taux.yaml`,
  `openfisca_morocco/variables/impot_societes.py`,
  `openfisca_morocco/parameters/prestations_sociales/allocations_familiales/cnss.yaml`,
  `openfisca_morocco/parameters/accises/tic.yaml`,
  `openfisca_morocco/tests/impot_societes.yaml`,
  `openfisca_morocco/tests/test_impot_societes.py`,
  `docs/coverage.md`, `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - **IS 2023–2026 convergence (`taux.yaml`, `impot_societes.py`):** Encode the
    2023–2026 transitional IS rates from LF n° 50-22 (BO n° 7154 bis, CGI
    art. 19 and art. 247-XXXVII-A) across all three normal-regime brackets
    (`<= 300 000 DH`, `300 001 – 1 000 000 DH`, `1 000 001 – < 100M DH`),
    `taux_eleve` (`>= 100M DH`), and `taux_financier`, while preserving
    backwards compatibility for 2026.
  - **Loi n° 17-02 (`cnss.yaml`, `docs/coverage.md`):** Update `plafond_enfants`
    reference and coverage note after visual verification of `bo_5266_fr.pdf`
    (`#page=7`, pp. 2057–2058): Loi n° 17-02 only amended the double-payment
    prohibition clause in art. 40; the 6-child cap predates it in Dahir
    portant loi n° 1-72-184 (BO n° 3121).
  - **TIC (`tic.yaml`):** Add verified `#page=6` to `BO_4287-bis_Fr.pdf` and
    `#page=3` to `BO_4400_Fr.pdf`.

## 0.20.2 - [#176](https://github.com/MasterSwords1/openfisca-morocco/issues/176), [#177](https://github.com/MasterSwords1/openfisca-morocco/issues/177), [#178](https://github.com/MasterSwords1/openfisca-morocco/issues/178), [#179](https://github.com/MasterSwords1/openfisca-morocco/issues/179)

* Legislation metadata and effective-date audit (Legimaroc + official BO PDF verification).
* Impacted areas: `openfisca_morocco/parameters/autres_droits/`,
  `openfisca_morocco/parameters/code_travail/`,
  `openfisca_morocco/parameters/enregistrement/`,
  `openfisca_morocco/parameters/impot_revenu/`,
  `openfisca_morocco/parameters/impot_societes/`,
  `openfisca_morocco/parameters/prestations_sociales/`,
  `openfisca_morocco/variables/autres_droits.py`,
  `pyproject.toml`, `uv.lock`, `CHANGELOG.md`
* Details:
  - **#176 (`autres_droits`):** Replace incorrect `BO_7465-bis_fr.pdf` (LF 2026)
    citations on `taxe_assurance.yaml`, `timbre.yaml` and `autres_droits.py` with
    verified enacting/amending BO PDFs (`BO_6736 bis_fr.pdf`, `BO_6838-bis_Fr.pdf#page=24`,
    `bo_5695-bis_fr.pdf`, `BO_6633-bis_fr.pdf`) and complete leaf titles.
  - **#177 (`code_travail`):** Replace all bare `BulletinOfficiel.aspx` and omnibus
    citations in `smig.yaml` (`2004-07-01`–`2023-09-01`) with individual date-keyed
    official SGG BO PDF URLs and folios (plus `p. 62` on `2025-01-01`). Move
    `heures_supplementaires.yaml` `plafond_annuel*` start date from retroactive
    `2004-07-01` to `2005-01-01` (modelling choice for Décret n° 2-04-570,
    BO n° 5280 du 6 janvier 2005, p. 28).
  - **#178 (`impot_societes`, `impot_revenu`, `enregistrement`):** Back-date
    `cotisation_minimale.yaml` rates (`2023-01-01`, LF 50-22) and `minimum_societe`
    (`2014-01-01`, LF 110-13, `BO_6217-bis_Fr.pdf#page=11` p. 2903). Replace
    anachronistic `bo_5487-bis_fr.pdf` on `revenus_fonciers.*` with LF 2019
    (`BO_6736 bis_fr.pdf#page=13`, p. 1971), align `taux_dividendes` `href` with
    `BO_7362_fr.pdf` (`p. 2989`), align `transmissions_gratuites.yaml` `href` with
    `bo_5591-bis_fr.pdf` (pp. 1757–1758), and mark `2026-01-01` snapshot anchors
    as modelling choices.
  - **#179 (`prestations_sociales`):** Replace secondary `anss.gov.ma`, `cnss.ma`,
    `rcar.ma` and bare `BulletinOfficiel.aspx` links across `aide_sociale_directe.yaml`,
    `allocations_familiales/cnss.yaml`, `cotisations/{amo,cnss,independants}.yaml`,
    `indemnite_perte_emploi.yaml` and `retraites/rcar.yaml` with verified official
    SGG BO PDF URLs (correcting `Décret n° 2-02-175` to `Décret n° 2-01-2723` in
    BO n° 4988, and citing `bo_3870-bis_fr.pdf#page=29` for TFP 1.60%,
    `bo_5266_fr.pdf#page=5` for Loi 17-02, and `BO_7321_Ar.pdf#page=4` for Décret 2-24-706).

## 0.20.1 - [#175](https://github.com/MasterSwords1/openfisca-morocco/pull/175)

* Minor change (source policy and reference allowlist).
* Impacted areas: `docs/annual-update.md`, `docs/explorer-links.md`,
  `docs/tva-source-review.md`, `ROADMAP.md`,
  `openfisca_morocco/tests/test_parameter_references.py`, `pyproject.toml`,
  `uv.lock`, `CHANGELOG.md`
* Details:
  - Accept Legimaroc (`https://sgg.gov.ma/legimaroc/`), the SGG's official
    full-text *Bulletin officiel* search, as an official source for locating
    instruments, BO issues and pages; the published BO PDF remains the
    controlling text and its OCR page text is only a finding aid.
  - Allow `sgg.gov.ma` in parameter and variable references only under the
    `/legimaroc/` path; other SGG pages must keep using `www.sgg.gov.ma`.
  - Update the annual-update runbook, explorer link policy, TVA source review
    and roadmap accordingly.

## 0.20.0 - [#171](https://github.com/MasterSwords1/openfisca-morocco/pull/171)

* Technical change (parameter metadata).
* Breaking change: `metadata.reference` of the 306 parameters that carry one is
  now a date-keyed mapping `{YYYY-MM-DD: [{title, href}, ...]}` instead of a
  list, as in other OpenFisca country packages. Web API consumers reading
  `metadata.reference` from `/parameter/{id}` must flatten the dates (the
  entries themselves are unchanged).
* Impacted areas: `openfisca_morocco/parameters/**` (36 files),
  `openfisca_morocco/tests/test_parameter_{provenance,references,schema}.py`,
  `explorer/patches/legislation-explorer.patch`, `pyproject.toml`, `uv.lock`,
  `CHANGELOG.md`
* Details:
  - Each reference is attached to the value date(s) it sources, so that
    parameter explorers (LexImpact legislation-parameters-explorer) show it on
    the row of the value instead of in a separate undated row.
  - Rules: a parameter with a single value date keeps all its references at
    that date; a node takes the earliest date of its values; with several
    dates, an amending text goes to the date it sets, while a source covering
    the whole series (Cour des comptes tables, a multi-year schedule set by one
    finance law, the list of SMIG decrees) and a permanent base article (CGI,
    Code du travail) are repeated at every date. A value of 0 marking a benefit
    not yet in force carries no reference.
  - Apart from the CNSS entries below, only the shape changes: every title and
    href is kept verbatim; a check compared the YAML before and after (values,
    units, descriptions and reference entries).
  - The tests accept the date-keyed form with a list per date and check that
    its keys are ISO dates.
  - The legacy Legislation Explorer patch flattens the dated references
    (newest first, without duplicates).
  - Rebased on 0.19.2 (#166) and 0.19.3 (#170): the CNSS family allowance
    references are keyed to the 2008-07-01, 2019-07-01 and 2023-01-01 value
    dates; Décrets 2-19-750 and 2-23-715 now cite their Bulletin officiel
    issue, article and page (BO n° 6808, p. 5929; BO n° 7453, p. 8357) and
    link to the PDFs on sgg.gov.ma instead of the cnss.ma home page. Their
    titles are shortened
    to the citation (text, article, BO issue and page), the amounts being
    already in the values, so that tables built from the parameters stay
    readable. These are the only title and href changes.

## 0.19.3 - Units and directory titles for the LexImpact parameter explorer

* Minor change.
* Impacted periods: all.
* Impacted areas: `openfisca_morocco/units.yaml`, `openfisca_morocco/parameters/**/index.yaml`, `openfisca_morocco/tests/test_parameter_vintage.py`, `openfisca_morocco/tests/test_parameter_schema.py`, `pyproject.toml`
* Details:
  - Add `openfisca_morocco/units.yaml`, the units file read by the
    [legislation-parameters-explorer](https://git.leximpact.dev/leximpact/legislation-parameters-explorer)
    viewer (`UNITS_FILE_PATH`), as used for openfisca-tunisia: the seven units
    of the parameters (`/1`, `currency-MAD`, `currency-MAD/m2`, `year`, `month`,
    `day`, `hour`), with singular and plural labels and short labels (DH, %, h).
  - Add an `index.yaml` with a French `description` to each parameter
    directory, so that the explorer's breadcrumb and table of contents show
    titles (« Impôt sur le revenu ») instead of directory names.
  - `test_parameter_vintage.py` skips these `index.yaml` files, which hold no
    value to date. New schema checks tie `units.yaml` to the units used by the
    parameters and require an `index.yaml` description in every parameter
    directory.
  - Include `units.yaml` in the installed package data.
  - No change to parameter values or computations.

## 0.19.2 - [#166](https://github.com/MasterSwords1/openfisca-morocco/issues/166)

* Tax and benefit system evolution.
* Periods concerned: from 2008-07-01.
* Impacted areas: `parameters/prestations_sociales/allocations_familiales/cnss.yaml`, `variables/allocations_familiales.py`
* Details:
  - CNSS family allowances now start on 2008-07-01 (Décret 2-08-358 of 9 July
    2008, BO n° 5649 of 21 July 2008, arts. 1 to 3, p. 2235): 200 DH per month
    for each of the first three children and 36 DH for each following child.
    The 300 DH rate of Décret 2-19-750 still applies from 2019-07-01.
  - The six-child limit is applied from 2008-07-01, where the modelled series
    starts. Dahir 1-72-184, art. 40, as worded by Loi 17-02 (dahir 1-04-127 of
    4 November 2004), is earlier; its exact effective date was not verified in
    the Bulletin officiel (point à vérifier). The regime before July 2008
    (Décret 2-79-691) is not encoded.

## 0.19.1 - [#163](https://github.com/MasterSwords1/openfisca-morocco/issues/163)

* Tax and benefit system evolution.
* Impacted periods: from 2023-12 (start of the ASD scheme).
* Impacted areas: `variables/aide_sociale_directe.py`, `variables/aide_rentree_scolaire.py`
* Details:
  - New household variable `exclu_asd_article_7`: Loi 58-23, art. 7 excludes
    from the whole ASD scheme a household in which a member with the `adults`
    role (head of household or spouse) is a declared private-sector employee,
    a public employee, a pensioner or the beneficiary of a non-contributory
    scheme. The declared wage is read from `salaire_brut` (current month);
    three Person inputs default to `false`: `agent_public`,
    `titulaire_pension`, `beneficiaire_prestation_non_contributive`.
  - `aide_sociale_directe` and `aide_rentree_scolaire` are now 0 for an
    excluded household, whatever its RSU index. Callers who set a wage for an
    adult and the ASD inputs together now get 0 instead of the full amount.
  - `conditions_administratives_asd_remplies` no longer stands for the
    article 7 exclusions.
  - The regulatory look-back period for the CNSS declaration and the article 7
    second paragraph (child scholarship) are not modelled.

## 0.19.0 - [#162](https://github.com/MasterSwords1/openfisca-morocco/issues/162)

* Calculation change and new variables.
* Breaking change: callers computing `allocations_familiales` without a
  `salaire_brut` input now receive 0, because the CNSS wage condition is
  enforced by default.
* Impacted areas: `openfisca_morocco/variables/allocations_familiales.py`, `openfisca_morocco/parameters/prestations_sociales/allocations_familiales/cnss.yaml`, tests, `docs/coverage.md`, `docs/coverage-matrix.md`, `docs/development.md`, `README.md`, `docs/microsimulation-assessment.md`, `explorer/patches/legislation-explorer.patch`
* Details:
  - Model the wage condition of Décret n° 2-08-358 art. 2: the insured person
    must earn a monthly salary at least equal to 60 % of the SMIG.
  - Add the parameter
    `prestations_sociales.allocations_familiales.cnss.part_smig_minimale`
    (0.60 from 2008-07-01) with its official references.
  - Add the Person variables `remplit_condition_salaire_af` (computed from
    `salaire_brut` and the non-agricultural monthly SMIG) and
    `remplit_condition_108_jours_af` (caller-declared 108-day affiliation
    input, true by default).
  - `allocations_familiales` is paid only when at least one `adults`-role
    member meets both conditions. The agricultural SMAG and special schemes
    remain out of scope.
  - Update the YAML, unit, adversarial and situation tests; households with no
    wage now expect 0. Document the modelled condition and remaining
    eligibility gaps.

## 0.18.48 - [#149](https://github.com/MasterSwords1/openfisca-morocco/issues/149)

* Documentation.
* Impacted areas: `ROADMAP.md`, `docs/coverage-matrix.md`, `docs/development.md`
* Details:
  - ROADMAP: current release line and a dated milestone snapshot. Only open
    issues are listed (#87, #12 and #13 under v1.0, #151 unassigned); v0.19,
    v0.20 and v0.21 are recorded as completed milestones. The
    definition-of-done table keeps only the remaining gates.
  - Coverage matrix: rows whose issue has closed now state the modelled
    variables (self-employed contributions, local taxes, TUB, inheritance and
    donation duties, stamp duties, IPE), and the microdata row links
    #146/#147 with the licence status and #151.
  - Development docs: test counts refreshed from a real run (828 OpenFisca,
    505 pytest).

## 0.18.47 - [#146](https://github.com/MasterSwords1/openfisca-morocco/issues/146) follow-up

* Technical improvement.
* Impacted areas: `scripts/encdm_prototype.py`, `docs/encdm-prototype.md`, `Makefile`, `.github/workflows/ci.yaml`
* Details:
  - Correct the household-file inventory in `docs/encdm-prototype.md`: 42
    variables outside the `DAM_G*`/`DAP_G*` blocks (15 identification and
    classification variables, 11 head characteristics, `DAM`, `DAP` and 14
    functional aggregates), and state that V numbers are IHSN dictionary
    identifiers, not SAV column positions.
  - Document the weights: `coef_ménage` for household amounts and
    `coef_indiv` for per-person amounts. This pairing reproduces the HCP 2014
    aggregates exactly (76 317 DH per household, 15 876 DH per person);
    applying `coef_ménage` to `DAP` gives an implausible 139.6 billion DH.
  - Print the weighted mean household size and the weighted `DAM`/`DAP`
    means, and replace the one-year age uncertainty with the two-year bound
    implied by the fieldwork dates (2013-07-01 to 2014-06-30) and birthday
    rounding.
  - Run the mapping self-check in CI (`make check-prototype`).

## 0.18.46 - [#147](https://github.com/MasterSwords1/openfisca-morocco/issues/147)

* Documentation.
* Impacted areas: `docs/microsimulation-assessment.md`
* Details:
  - Add ENNVM 2022/2023 to the candidate surveys as tabulations-only: no
    microdata file is listed on the HCP downloads page, so the most recent
    public microdata remain ENCDM 2014. Its aggregates (income 89 170 DH,
    Gini 40.5 %, poverty 3.9 %) are cited to the HCP note.
  - Add a calibration-sources table with the HCP national accounts
    consumption series (`data.gov.ma` `data_i4263`, ODbL, annual volume
    2014-2025) and flag that it is a volume series, not nominal amounts.
  - Re-evaluate the recommendation explicitly: unchanged, no-go for a full
    CEQ study, TVA-only incidence still feasible.

## 0.18.45 - [#146](https://github.com/MasterSwords1/openfisca-morocco/issues/146)

* Technical improvement.
* Impacted areas: `scripts/`, `docs/`
* Details:
  - Add `scripts/encdm_prototype.py`: it checks the SHA-256 of the public
    ENCDM files, inventories their variables, validates the survey-to-model
    mapping and prints weighted aggregates. `--self-check` runs without the
    data and without the optional `pyreadstat` dependency.
  - Document in `docs/encdm-prototype.md` the survey year (2013/2014,
    confirmed from the metadata distributed with the files, which carry no
    year in their SAV headers), the 16-variable individual file, the
    792-variable household file, the mapping of every model input with
    provenance, and the gaps: no income, no social contributions, no
    property income, no physical quantities, no VAT rate per item.
  - No raw survey data is committed and no data package is created; the
    files are read from a local directory and identified by URL and SHA-256.

## 0.18.44 - [#148](https://github.com/MasterSwords1/openfisca-morocco/issues/148)

* Minor change.
* Impacted areas: `openfisca_morocco/api.py`, `explorer/`, `docs/`
* Details:
  - `GET /docs` serves Swagger UI over the existing `/spec` specification,
    from a pinned CDN build: no new Python dependency and no new server logic.
  - The Explorer gains a `/simulate` page: pick an embedded situation example
    (or edit its JSON), calculate it against the Web API and read the result.
    A variable set to `null` is requested and returned with its value.
  - Extends `explorer/patches/legislation-explorer.patch` with the route, the
    API client call, the page, its English/French strings and its styles.
  - Adds `/simulate` to the Explorer accessibility audit, and updates
    `docs/api.md`, `docs/explorer.md`, `docs/explorer-accessibility.md` and
    `explorer/README.md`.

## 0.18.43 - [#140](https://github.com/MasterSwords1/openfisca-morocco/issues/140)

* Tax and benefit system evolution.
* Impacted periods: from 1996-07-31.
* Impacted areas: `openfisca_morocco/parameters/accises/tic.yaml`
* Details:
  - `produits_energetiques.gasoil`: 242.20 DH per hectolitre from 31 July
    1996, set by décret n° 2-96-629 (BO n° 4400, p. 443). The 1995 value
    (222.20) stays in force for earlier periods.
  - Supercarburant stays at 376.40 DH per hectolitre from 1995; later
    reprints dot the row out.
  - Updates `docs/accises.md` and `parameter_vintage.json`.

## 0.18.42 - [#139](https://github.com/MasterSwords1/openfisca-morocco/issues/139)

* Tax and benefit system evolution.
* Impacted periods: from 2023-04-14 and from 2025-01-01.
* Impacted areas: `openfisca_morocco/parameters/accises/compensation.yaml`
* Details:
  - Extends the compensation series with the MEF *Rapport sur la
    compensation* (2027 budget document), read through its archived copy.
  - `sucre.subvention_forfaitaire_consommation`: 3 670 DH per tonne from
    14 April 2023, the 27 % revaluation. Kept separate from the 1996-2012
    series: the 2013-2023 values are not verified and are not interpolated.
  - `butane.subvention_moyenne_bonbonne_12kg`: 53.47 DH for the January-August
    2025 average and 61.79 DH for January-August 2026 (partial year), each
    dated at the start of the year it covers.
  - Allows `web.archive.org` as a parameter reference host; the original MEF
    URL stays in the reference title.
  - Updates `docs/accises.md` and `parameter_vintage.json`.

## 0.18.41 - [#145](https://github.com/MasterSwords1/openfisca-morocco/issues/145)

* Technical improvement.
* Details:
  - `scripts/build_notebooks.py` gains a `--check` mode that regenerates the
    notebooks in memory and compares them cell by cell: cell ids and code
    formatting are ignored, markdown text, cell order and the AST of each code
    cell are not. `make check-generated` runs it, and CI calls that target.
  - Records the determinism of every script in `docs/development.md`: the two
    catalog builders are deterministic but need the private corpus, the
    benchmark measures time and memory so it changes per run, and the API
    surface snapshot is only regenerated on a breaking change.

## 0.18.40 - [#144](https://github.com/MasterSwords1/openfisca-morocco/issues/144)

* Minor change.
* Details:
  - Names the structural constants left in formula bodies:
    `RANGS_BAREME_BASE` and `DERNIER_RANG_PREMIER_BAREME` in the ASD scale,
    `MOIS_PAR_AN` in the RCAR pension and the age calculation, the CNSS age
    limits and rank boundary in family allowances, and the default birth
    year plus the `datetime64` epoch in demographics.
  - Readability only: no parameter is added and no calculation changes.

## 0.18.39 - [#143](https://github.com/MasterSwords1/openfisca-morocco/issues/143)

* Technical improvement.
* Details:
  - Groups the TVA catalog accessors into `openfisca_morocco/tva/`
    (`article15`, `article91_92`, `article99`, `article100`, `article101`);
    the JSON catalogs stay in `openfisca_morocco/data/`.
  - Updates the imports of `variables/tva.py`, the tests and the
    documentation. The API surface (variables, parameters, endpoints) is
    unchanged.

## 0.18.38 - [#142](https://github.com/MasterSwords1/openfisca-morocco/issues/142)

* Minor change.
* Details:
  - Moves the year literals of the formula guards into
    `debuts_modelisation.py` as named constants: IR, registration,
    transmission, pension, professional regimes, labour code and TVA.
    `autres_droits.py` and `indemnite_perte_emploi.py` already kept their
    start in a local named constant and are unchanged.
  - Binds each constant to its parameter in
    `tests/test_debuts_modelisation.py`. For a leaf-bound constant, moving
    the parameter date fails CI; for a group-bound constant, the check is
    against the earliest instant, so a child date move fails when it changes
    that earliest instant. A scan test also refuses a new year literal in a
    period-start comparison.
  - Declares the `numpy` dependency the variables import directly
    (`numpy>=1.25,<3`, within the range openfisca-core allows).

## 0.18.37 - [#140](https://github.com/MasterSwords1/openfisca-morocco/issues/140)

* Minor change.
* Details:
  - Anchors the gasoil (222.20 DH/hL) and supercarburant, including
    unleaded (376.40 DH/hL), TIC quotités at 1 January 1995, read from
    tableau C of the 1995 finance law (BO n° 4287 bis, p. 698, loi n° 42-94,
    article 10).
  - The issue's text layer is unusable, so the values were read from the
    printed page; they are dated historical parameters, not current rates.
  - Updates `docs/accises.md` to distinguish the 1995 anchor from the
    still-missing current quotités.

## 0.18.36 - [#74](https://github.com/MasterSwords1/openfisca-morocco/issues/74)

* Minor change.
* Details:
  - Encodes more TIC lines read in the finance laws: sweetened waters and
    lemonades (tableau A-I, BO n° 7259 bis) and recovered fuel oils
    (tableau C, BO n° 7362).
  - Adds `accises/compensation.yaml` with the dated butane, sugar and flour
    compensation values published by the Cour des comptes in its 2014 report,
    so a replaced subsidy keeps its value for past periods.
  - Extends `docs/accises.md` with the compensation perimeter, the remaining
    gaps and why household incidence needs consumption data.

## 0.18.35 - [#131](https://github.com/MasterSwords1/openfisca-morocco/issues/131)

* Minor change.
* Details:
  - The labour-code documentation records the entry into force on 8 June
    2004 (article 589 of Loi 65-99, BO n° 5167) and why the model starts in
    July 2004: the first full month, and the start of the SMIG series.

## 0.18.34 - [#131](https://github.com/MasterSwords1/openfisca-morocco/issues/131)

* Minor change.
* Details:
  - Professional-regime references now point at the finance laws that set
    them instead of the 2007 CGI issue: loi 65-20 (BO 6944 bis) for the CPU
    rate, thresholds and additional duties, loi 76-21 (BO 7049 bis) for the
    coefficients, loi 80-18 (BO 6736 bis) for the auto-entrepreneur rates and
    thresholds; the management-centre abatement keeps BO 5487 bis.
  - VAT cites BO 7259 bis with folios (art. 99 p. 2931, transitional rates
    p. 2938-2939) and the 7 % rate is on p. 2127.
  - Dividends and the article 160 bis threshold cite BO 7362 with folios
    (p. 2989 and 2986); the rental 20 % option and the 40 000 DH threshold are
    dated 1 January 2025, their legal effective date.

## 0.18.33 - [#131](https://github.com/MasterSwords1/openfisca-morocco/issues/131)

* Minor change.
* Details:
  - Point the VAT and dividend references at the Finance Act issues that
    print them (BO n° 7259 for loi 55-23, BO n° 7362 for loi 60-24) instead of
    BO n° 7253, and add the 12.5 % dividend rate that applies from 2025.
  - Correct the 7 % VAT folio (BO n° 5278 bis, p. 2127) and cite BO n° 7362
    for the 40 000 DH article 160 bis withholding threshold.
  - Reference article 184 of the Labour Code for the working time behind
    `heures_mensuelles` and document 191 as the rounding of 2 288 / 12.

## 0.18.32 - [#131](https://github.com/MasterSwords1/openfisca-morocco/issues/131)

* Minor change.
* Details:
  - Cite the primary texts of the ASD floor and flat allowance: article 2,
    second paragraph, and annex point b) of Décret 2-23-1067 (BO n° 7253), and
    raise both from 500 to 600 DH on 1 January 2027 with Décret 2-26-838
    (BO n° 7567 of 7 December 2026). The decree fixes no effective date: the
    announced date is a documented modelling choice. Add 2027 cases to the ASD
    tests.
  - Attribute the six-child cap of the school-return allowance to Loi 58-23,
    article 2, and the ANSS page; Décret 2-24-706 does not state it.
  - Complete the SMIG decree references with the verified BO numbers and
    folios, flag the four decrees whose BO number could not be verified, and
    point decree 2.24.1122 at BO n° 7367 instead of a ministry page.
  - Document the professional training tax with Décret 2-73-633 (BO n° 3213):
    the 1,60 % rate of article 3 as amended by 2-86-820, the basis (article 4),
    the employer charge (article 5) and CNSS collection (article 6).

## 0.18.31 - [#92](https://github.com/MasterSwords1/openfisca-morocco/issues/92)

* Minor change.
* Details:
  - Model the IR on pensions and life annuities (`impot_pensions.py`) from
    CGI 2026 articles 56, 57-27°, 59-III/IV, 60-I, 73-I, 74 and 156: the
    base-scheme (CNSS, RCAR) and CIMR group-contract pensions are exempt,
    other schemes are taxed after the 70 %/40 % abatement
    (`impot_revenu/pensions.yaml`) and the progressive scale.
  - Add the pension withholding and net pension, and include the net
    taxable pension in `revenu_global_imposable`.
  - Cover a pension-only household (single and married) and a mixed
    pension/salary/rental household in `impot_pensions.yaml`, and gate
    pre-2026 pension income, whose rules are not encoded.

## 0.18.30 - [#91](https://github.com/MasterSwords1/openfisca-morocco/issues/91)

* Minor change.
* Details:
  - Model the AMO and pension contributions of the self-employed
    (`amo_independant`, `retraite_independant`, `cotisations_independant`) for
    the four professional regimes. Net réel and net simplifié use 6,37 % and
    10 % of the category's forfait income (`revenu_forfaitaire_independant`, a
    caller input fixed by decree); CPU and auto-entrepreneur use the
    complementary duty of article 73-II-B-6° as AMO and 1,57 times it as
    pension (décrets 2.21.928 and 2.21.749).
  - Add `impot_liberatoire_auto_entrepreneur` (the 0,5 %/1 % tax alone) and
    `revenu_net_auto_entrepreneur` (turnover less that tax and less the two
    contributions). The existing tax variables keep their values: they still
    collect the AMO with the tax, which the documentation now states.
  - Add `parameters/prestations_sociales/cotisations/independants.yaml` with
    dated, cited rates, and a YAML test per regime.
## 0.18.29 - [#70](https://github.com/MasterSwords1/openfisca-morocco/issues/70)

* Minor change.
* Details:
  - Model CNSS invalidity, old-age and survivors' pensions
    (`prestations_sociales/retraites/cnss.yaml`) from dahir 1-72-184,
    the minimum pension decrees (loi 18-96, décrets 2-96-318 and
    2-01-2847) and the 2020 revalorisation (décret 2-22-910).
  - Model RCAR régime général pensions (`prestations_sociales/retraites/rcar.yaml`)
    from décret 2-77-551 modified by 2-20-935 and the RCAR liquidation rules:
    normal, proportional, early, disability and the 50/50 death split.
  - Document the perimeter in `docs/retraite.md` and record the decision to
    keep both schemes in the core package rather than an extension.
## 0.18.27 - [#90](https://github.com/MasterSwords1/openfisca-morocco/issues/90)

* Minor change.
* Details:
  - Model the payroll perimeter of the Code du travail: overtime in four
    article 201 bands (day/night, weekly-rest day/night) with the hourly rate
    computed on the caller-supplied article 202 base over 191 monthly hours
    (art. 238), and the annual cap of 80 hours, or 100 with the delegates'
    agreement (décret n° 2-04-570, art. 2).
  - Add `avantages_en_nature` and `indemnite_frais_professionnels` to the IR
    pipeline: benefits in kind enter the article 56 gross and are excluded
    from the article 59 forfait base; the justified expense allowance enters
    gross and is exempt (art. 57-1°).
  - Accrue paid leave (`conges_jours_acquis`, arts. 231–232) for a full year
    of service, with the under-18 rate, the five-year increase and the 30-day
    cap.
  - Document which base each pay item enters (gross, IR forfait, CNSS) in
    `docs/code-travail.md`, and test a worked payslip with overtime, an
    allowance and a benefit in kind.
## 0.18.26 - [#95](https://github.com/MasterSwords1/openfisca-morocco/issues/95)

* Minor change.
* Details:
  - Assess the agricultural IR and VAT regime and record the decision in
    `docs/agriculture.md`.
  - IR: permanent exemption below 5,000,000 DH of turnover for three
    consecutive years (art. 47-I), forfait by default, mandatory net réel
    above 2,000,000 DH (art. 48). The forfait base is hectares × a rate fixed
    annually by communal commissions (art. 49-II), and no public dataset of
    those rates exists. VAT: the farm and food products of art. 91-I-A are
    exempt without deduction.
  - Decision: exclude the agricultural tax from the package, because the
    decisive base is not publicly available and a threshold-only proxy would
    mislead. The coverage matrix records it as `excluded`.
## 0.18.25 - [#94](https://github.com/MasterSwords1/openfisca-morocco/issues/94)

* Minor change.
* Details:
  - Model the stamp duties (CGI arts. 249–253) for the document classes of
    article 252: passport 500 DH, driving licence 300 DH, hunting licence
    300 DH, national ID card 75 DH (50 DH under 12), vehicle inspection
    certificate 50 DH, vehicle registration 50 DH per fiscal horsepower,
    commercial paper 5 DH, deposit receipt 1 DH, plus 0.25 % on cash receipts
    and 5 % on screen advertising.
  - Model the tax on insurance contracts (CGI arts. 283–284) at 7 % for ship
    hulls, 10 % for temporary death insurance for lenders and 14 % for all
    other branches, with the article 283 exemptions as an input.
  - Add `autres_droits/timbre.yaml` and `autres_droits/taxe_assurance.yaml`
    with references to the 2026 CGI edition and the DGI page.
  - 12 YAML scenarios cover one document and one insurance contract per class
    family; guard tests cover the months before January 2026.
  - Explain in `docs/autres-droits.md` that these are indirect taxes and fees,
    not IR, and state the perimeter and its gaps.
## 0.18.24 - [#66](https://github.com/MasterSwords1/openfisca-morocco/issues/66)

* Minor change.
* Details:
  - Model the indemnité pour perte d'emploi (IPE) from loi n° 03-14,
    articles 46 bis to 46 quinquies (BO n° 6292): involuntary job loss, 780
    insured days over 36 months including 260 over the last 12, ANAPEC
    registration and fitness for work; holders of an invalidity or old-age
    pension are excluded and a return to employment ends the right.
  - The benefit is 70 % of the average monthly declared salary over 36
    months, capped at the non-agricultural SMIG (3 422,72 DH in 2026), served
    for six months without a waiting period or degressivity.
  - Add the parameter file `prestations_sociales/indemnite_perte_emploi.yaml`
    citing the law and the implementing decree n° 2-14-540.
  - 14 YAML scenarios cover eligibility, the cap and the end of the
    entitlement; guard tests cover the months before December 2014.
  - Document the modelled perimeter and its gaps in `docs/indemnite-perte-emploi.md`.
## 0.18.23 - [#67](https://github.com/MasterSwords1/openfisca-morocco/issues/67)

* Minor change.
* Details:
  - Model the registration duties on gratuitous transmissions. There is no
    inheritance tax in Morocco: `droits_mutation_par_deces` is always zero,
    whatever the degree of kinship. The acts of a succession are taxed:
    1 % inventory after death (gross assets), 1.5 % partition between
    co-heirs (net assets), 1 % delivery of legacies, and a 200 DH fixed duty
    for a testament.
  - Donations pay 1.5 % within the family circle (direct line, spouse,
    siblings, kafala child) and, outside it, 4/5/6/3 % by the nature of the
    asset (built property / vacant land / fonds de commerce / movables).
  - The base follows article 132: liabilities are deducted for a partition
    only, never for a donation or for the gross assets of an inventory.
  - 15 YAML scenarios cover a spouse, a child, a collateral and an unrelated
    beneficiary, the partition, the inventory, a legacy, a testament and
    family or third-party donations.

## 0.18.22 - [#93](https://github.com/MasterSwords1/openfisca-morocco/issues/93)

* Minor change.
* Details:
  - Model the taxe sur les terrains urbains non bâtis (TUB, loi n° 47-06,
    articles 39 à 49): the base in whole square metres, the 2008 tariff ranges
    (4–20 DH/m² in the zone immeuble, 2–12 DH/m² in the villa and other
    zones), the 2025 ranges by equipment level (15–30, 5–15 and 0.5–2 DH/m²)
    and the 100 → 200 DH franchise.
  - The commune tariff is an explicit input (`taux_communal_tub`), checked
    against the legal bounds (`taux_tub_legal_minimum`,
    `taux_tub_legal_maximum`, `taux_communal_tub_dans_intervalle_legal`);
    no commune rate is embedded.
  - 11 YAML scenarios cover a built and an unbuilt plot, the old and new zones,
    the franchise and an out-of-range tariff.

## 0.18.21 - [#71](https://github.com/MasterSwords1/openfisca-morocco/issues/71)

* Minor change.
* Details:
  - Model the three local taxes of loi n° 47-06 (BO n° 5584): the taxe
    d'habitation (75 % main-residence abatement, 0/10/20/30 % marginal scale,
    100 → 200 DH franchise in 2021, half-reduction in the ex-province of
    Tanger, five-year new-build exemption), the taxe de services communaux
    (10.5 % / 6.5 %) and the taxe professionnelle (10/20/30 % by class, the
    2008 and 2021 minimum tables, 100 → 200 DH franchise).
  - Add `openfisca_morocco/parameters/taxes_locales/` with dated values and
    Bulletin Officiel references, `openfisca_morocco/variables/taxes_locales.py`
    and 14 YAML scenarios covering each tax.
  - Document the commune gap in `docs/taxes-locales.md`: the valeur locative,
    the urban-perimeter classification and the activity class are caller
    inputs; no commune rate or sample valuation is embedded.

## 0.18.20 - [#62](https://github.com/MasterSwords1/openfisca-morocco/issues/62)

* Minor change.
* Details:
  - The package is published on PyPI as `openfisca-morocco` (0.18.19):
    add the PyPI badge and the `pip install` / `uv add` instructions to
    `README.md` and `README.fr.md`, and refresh the development, index and
    coverage pages that still said it was unpublished.
  - Verified the published wheel in a clean virtual environment: install
    `openfisca-morocco==0.18.19`, then the YAML scenarios, 625 OpenFisca
    checks passed.

## 0.18.19 - [#75](https://github.com/MasterSwords1/openfisca-morocco/issues/75)

* Minor change.
* Details:
  - Assess survey-based microsimulation in
    `docs/microsimulation-assessment.md`: the HCP open-data surveys (ENCDM
    2014, ENNVM 2007, ENET 2012, RGPH 2014), their access and licence terms,
    what the data support (TVA and benefit incidence) and what they cannot
    (IR and CNSS/AMO, which have no income variables in the public files).
  - Estimate a first incidence study at 23–34 person-days and recommend
    no-go for a full CEQ-style exercise; a TVA-only pilot would cost 15–20
    person-days.

## 0.18.18 - [#77](https://github.com/MasterSwords1/openfisca-morocco/issues/77)

* Minor change.
* Details:
  - Give every parameter reference the printed folio of the provision it
    cites: 144 of the 159 SGG references now carry a `p. N`, each checked
    against the page of the cited article in the linked Bulletin Officiel.
  - The 15 references still without a folio say why in one line: the BO
    landing page has no issue number (2), the linked BO n° 7253 does not
    print the cited finance-law provision (12), and article 160 bis is not
    in the 2007 CGI consolidation (1).
  - Folios are written in the title, never as a `#page=` URL fragment, and
    every href is unchanged.

## 0.18.17 - [#82](https://github.com/MasterSwords1/openfisca-morocco/issues/82)

* Minor change.
* Details:
  - Audit the Legislation Explorer against WCAG 2.1 AA with axe-core and fix
    every finding: add `lang` to `<html>`, allow pinch zoom, raise the contrast
    of the jumbotron links and of the highlighted code (strings and comments).
    The fixes live in `explorer/patches/legislation-explorer.patch`.
  - Add `explorer/a11y/` (audit script) and the `Explorer accessibility`
    workflow, which builds the Explorer, audits the home, parameter and
    variable pages, and fails on a critical or serious finding.
  - Record the audit and the Arabic/RTL decision in
    `docs/explorer-accessibility.md`: RTL is out of scope for now, with the
    cost listed.

## 0.18.16 - [#65](https://github.com/MasterSwords1/openfisca-morocco/issues/65)

* Minor change.
* Details:
  - Add public anchors in `openfisca_morocco/tests/fixtures/public_anchors.yaml`:
    six cases (IR, payslip, employer charges, TVA) whose inputs and expected
    results come from published worked examples, each with its source and date.
  - Document the fixture set in `docs/development.md` and refresh the test counts.

## 0.18.15 - [#83](https://github.com/MasterSwords1/openfisca-morocco/issues/83)

* Documentation.
* Details:
  - Record the licence decision (keep AGPL-3.0-or-later) with the alternatives
    assessed, the engine's own AGPL constraint and the adopter profiles, in
    `docs/licensing.md`.
  - State the practical consequence of the licence in both READMEs.

## 0.18.14 - [#84](https://github.com/MasterSwords1/openfisca-morocco/issues/84)

* Minor change.
* Details:
  - Add a result stamp: package version, OpenFisca Core version and a
    SHA-256 of the parameter tree (`openfisca_morocco/reproducibility.py`).
  - Serve it at `GET /stamp` through `openfisca_morocco/api.py`, used by the
    Explorer API container.
  - Test that the stamp is stable and changes when a parameter changes.

## 0.18.13 - [#80](https://github.com/MasterSwords1/openfisca-morocco/issues/80)

* Minor change.
* Details:
  - Record the verification date of every parameter file against the latest
    finance law (`openfisca_morocco/data/parameter_vintage.json`), with a test
    that fails when a file is missing or stale.
  - Add the annual-update runbook (`docs/annual-update.md`), with the record of
    its exercise on LF 2026.

## 0.18.12

* Minor change.
* Details:
  - Remove the personal demo URL from the documentation: no public demo is
    hosted at the moment.

## 0.18.11 - [#85](https://github.com/MasterSwords1/openfisca-morocco/issues/85)

* Minor change.
* Details:
  - Document the API versioning and deprecation policy (`docs/api-versioning.md`,
    published on the documentation site).
  - Record the public surface (variables, parameter paths, endpoints) in
    `openfisca_morocco/tests/api_surface.json`; a test fails when a name
    disappears without a minor version bump.

## 0.18.10 - [#81](https://github.com/MasterSwords1/openfisca-morocco/issues/81)

* Minor change.
* Details:
  - Add a MkDocs Material site (`mkdocs.yml`, `docs/index.md`, `explorer.md`,
    `api.md`, `roadmap.md`, `contributing.md`, `contributing-fr.md`).
  - The `Documentation site` workflow builds it on pull requests and deploys it
    to GitHub Pages on `main`.
  - Fix the lint errors in `scripts/benchmark.py` that #111 merged with a red
    `test` job.

## 0.18.9 - [#86](https://github.com/MasterSwords1/openfisca-morocco/issues/86)

* Minor change.
* Details:
  - Add `scripts/benchmark.py` and `make benchmark`: 10 000 households build in
    about 20 s and use 21 MB; the formulas take milliseconds.
  - Document the hosted-demo envelope (1 000 households per request, 5 MB body,
    30 s timeout) in `docs/performance.md`.
  - Add a scheduled uptime workflow reading `DEMO_EXPLORER_URL` /
    `DEMO_API_URL` from repository variables.

## 0.18.8 - [#105](https://github.com/MasterSwords1/openfisca-morocco/issues/105)

* Minor change.
* Details:
  - Regenerate the packaged TVA Article 91/92 and Article 99 catalogs from the
    current consolidated legal corpus (quotes, hashes and conditions).
  - Point the Article 99 witness files at the corpus's `data/derived/text/`
    layout.
  - Add `--refresh` to `build_article99_attribution.py`: it prints each
    changed quote or rate before adopting it, instead of refusing.

## 0.18.7 - [#73](https://github.com/MasterSwords1/openfisca-morocco/issues/73)

* Minor change.
* Details:
  - Add three runnable notebooks (simulation, reform comparison, Web API) in
    `docs/notebooks/`, generated by `scripts/build_notebooks.py`.
  - Link them from the README files and `docs/development.md`.

## 0.18.6 - [#72](https://github.com/MasterSwords1/openfisca-morocco/issues/72)

* Minor change.
* Details:
  - Add a `documentation` block to every parameter file (20 files): what the
    parameter models, the articles it comes from and the modelling limit.
  - Document the individual TVA rate parameters so the Explorer shows the text
    next to the value (the API does not expose scale documentation).

## 0.18.5 - [#68](https://github.com/MasterSwords1/openfisca-morocco/issues/68)

* Minor change.
* Details:
  - The Explorer home page now groups the 175 variables by domain (income tax,
    corporate tax, VAT, social benefits, labour code, registration duties,
    demographics) instead of listing them in one block.
  - A test keeps the Explorer category map in sync with the tax and benefit
    system: a new variable fails until it is categorised.

## 0.18.4 - [#78](https://github.com/MasterSwords1/openfisca-morocco/issues/78)

* Technical improvement.
* Details:
  - Add `SECURITY.md` with a private reporting channel and the supported versions.
  - Audit the runtime dependencies with `pip-audit` in CI; raise `gunicorn`,
    `pytest` and `werkzeug` to fixed versions with uv constraints.
  - Watch the uv lockfile, the GitHub Actions and the Docker base images with Dependabot.
  - Generate an SBOM in the release workflow.
  - Document the Explorer container posture.

## 0.18.3 - [#69](https://github.com/MasterSwords1/openfisca-morocco/issues/69), [#79](https://github.com/MasterSwords1/openfisca-morocco/issues/79), [#88](https://github.com/MasterSwords1/openfisca-morocco/issues/88)

* Minor change.
* Details:
  - Add the instrument-level coverage matrix (`docs/coverage-matrix.md`).
  - Add `CODE_OF_CONDUCT.md`, issue templates and `CITATION.cff`.
  - Add a French contributor guide (`CONTRIBUTING.fr.md`).
  - Document the release cadence and the templates in `docs/releasing.md`.

## 0.18.2 - [#64](https://github.com/MasterSwords1/openfisca-morocco/issues/64)

* Minor change.
* Technical note: add a parameter schema test (description, unit, ISO dates,
  reference shape, scale brackets) and the missing descriptions it found.

## 0.18.1 - [#63](https://github.com/MasterSwords1/openfisca-morocco/issues/63)

* Minor change.
* Technical note: bound `openfisca-core` below 47 and run the suite against the
  minimum and maximum allowed versions on Python 3.11 and 3.13.

## 0.18.0 - [#48](https://github.com/MasterSwords1/openfisca-morocco/issues/48)

* Technical deployment and documentation improvement.
* Details:
  - Add a self-hosted Docker Compose deployment for the Morocco Legislation
    Explorer and Web API.
  - Patch parameter pages to show legal references and a historical timeline
    for scalar and scale parameters.
  - Group the Explorer home page by parameter directory (income tax, corporate
    tax, VAT, labour code, social benefits, registration duties) instead of one
    flat list.
  - Document the split-horizon API URLs and public hosting setup.

## 0.17.1 - [#48](https://github.com/MasterSwords1/openfisca-morocco/issues/48)

* Minor change.
* Technical note: normalize parameter and variable references for the public
  Legislation Explorer, including the official-host allowlist, annual-law
  before consolidated-CGI ordering, printed-page citations where known, and
  removal of private corpus links from variable references.

## 0.17.0 - [#47](https://github.com/MasterSwords1/openfisca-morocco/issues/47)

* Tax and benefit system evolution.
* Impacted periods: 2004-01-01 onwards; the year-N prorata applies to year N+1.
* Impacted areas: `variables.tva`.
* Details:
  - Calculate the annual VAT deduction prorata from declared taxable,
    Article 92, Article 94, Article 91 and out-of-scope turnover under CGI
    Article 104-I.
  - Add annual Company turnover inputs (`chiffre_affaires_exonere_avec_deduction`,
    `chiffre_affaires_exonere_sans_deduction`, `chiffre_affaires_suspension`,
    `chiffre_affaires_hors_champ`, `chiffre_affaires_taxable_autres`) and the
    annual totals `chiffre_affaires_taxable_annuel`,
    `chiffre_affaires_total_declare` and `prorata_deduction_calcule`.
  - Apply the previous year's calculated prorata to monthly deductions, with
    the manual monthly `prorata_deduction` as fallback when the previous year
    has no positive declared turnover total.
  - Document the formula, inputs, timing and limits in `docs/tva-prorata.md`.

## 0.16.0 - [#45](https://github.com/MasterSwords1/openfisca-morocco/issues/45)

* Tax and benefit system evolution.
* Impacted periods: 2004-07-01 onwards.
* Impacted areas: `variables.code_travail`, `parameters.code_travail`, `variables.impot_revenu` (`salaire_brut_global`).
* Details:
  - Add `salaire_de_base`, `anciennete_annees`, `prime_anciennete_legale`,
    `licenciement_sans_faute`, `indemnite_licenciement_legale` and
    `salaire_conforme_smig`.
  - Encode the article 350 seniority bonus at 5/10/15/20/25 % after
    2/5/12/20/25 years, applied to the caller's article 353 base.
    `salaire_brut_global` now includes the bonus unless supplied directly.
  - Encode the article 53 severance after six months: 96, 144, 192 and
    240 hours of salary per year or fraction, with the reference salary
    floored at the SMIG.
  - Add the non-agricultural SMIG hourly and monthly series from July 2004
    to 2026 (191 hours per month), including 17.10/3 266.10 DH in 2025 and
    17.92/3 422.72 DH in 2026.

## 0.15.0 - [#44](https://github.com/MasterSwords1/openfisca-morocco/issues/44)

* Tax and benefit system evolution.
* Impacted periods: 2016-01-01 onwards.
* Impacted areas: `variables.impot_revenu`, `parameters.impot_revenu.bareme_mensuel`.
* Details:
  - Add the monthly payroll withholding (*retenue à la source*):
    `salaire_brut_imposable_mensuel`, `frais_professionnels_mensuel`,
    `salaire_net_imposable_mensuel`, `ir_brut_mensuel`,
    `deduction_charges_famille_mensuelle`, `ir_prelevement_source_mensuel`
    and `salaire_net_a_payer`.
  - The monthly scale is the annual art. 73-I scale divided by twelve; the
    professional-expense ceiling and the 78 000 DH switch are prorated, and
    the family deduction is the annual amount divided by twelve.
  - Withholding starts in 2016, when the AMO parameters start (the CNSS rates go back to 2002).
    The annual `impot_sur_le_revenu` remains the reference and no annual
    regularisation is modelled.

## Unreleased - openfisca-core 46

* Technical improvement.
* Details:
  - Require Python 3.11+ and `openfisca-core[web-api] >= 46.1.0` (previously
    Python 3.9+ and `openfisca-core >= 44.1.0`).
  - The tax and benefit calculations are unchanged. The full suite passes on
    Python 3.12, 3.13 and 3.14 with `openfisca-core` 46.1.0, including the
    Web API.

## 0.14.0 - [#43](https://github.com/MasterSwords1/openfisca-morocco/issues/43)

* Tax and benefit system evolution.
* Impacted periods: 2026-01-01 onwards.
* Impacted areas: `variables.impot_societes`, `parameters.impot_societes`.
* Details:
  - Add the corporate income tax on `Company`: 20 % normal (subject to the
    three-consecutive-years condition), 35 % at a net profit of 100,000,000 DH
    or more with the art. 19-I-B exclusions, and 40 % for credit institutions,
    Bank Al-Maghrib, CDG and insurers/reinsurers.
  - Add the cotisation minimale: 0.25 % on turnover and other operating,
    financial and subsidy products, 0.15 % on the listed products, with a
    3,000 DH floor; `exonere_cotisation_minimale` carries the start-up
    exemption.
  - Liquidate `is_du_brut = max(is_theorique, cotisation_minimale)` and
    `is_net_a_payer = max(0, is_du_brut - max(credit_impot, 0))`.
  - Add `benefice_atteint_100m` so the float32 storage at 100M can be
    overridden by the caller.
  - `benefice_fiscal` is an input; the fiscal profit is not reconstructed. The
    three-year condition, the 35 % exclusions, the CM exemption dates and the
    microfinance exclusion are caller assertions. The 4 % CM rate for IR
    professions is outside the `Company` scope.
  - Tests cover a standard PME, a 35 % large firm, a loss-making company at
    the 3,000 DH floor, a 40 % financial institution, reduced-rate products,
    the three-year crossing, the 35 % exclusion, credits, exemption and other
    products.

## 0.13.0 - Challenger review fixes

* Tax and benefit system evolution.
* Impacted periods: 2009-01-01 (employer family-allowance rate), 2010-01-01 (IR gating), 2016-01-01 (CNSS/AMO), 2019-07-01 (CNSS allocations), 2023-01-01 (4th–6th child amount), 2026-01-01 (registration duties), 2026-07-01 (2 % registration surcharge).
* Impacted areas: `variables.allocations_familiales`, `variables.impot_revenu`, `variables.ir_patrimoine`, `variables.ir_deductions_globales`, `variables.ir_regimes_professionnels`, `variables.enregistrement`.
* Details:
  - `nombre_enfants` now counts only `children`-role members who meet the
    statutory age and situation conditions: under 12; 12–20 and in studies
    (schooled or higher education); 12–17 and apprenticed; or disabled and
    without income, where the caller asserts that the disability dates from
    before the applicable age limit.
  - Add Person inputs `enfant_scolarise_cnss`, `enfant_apprenti_cnss`,
    `enfant_etudes_superieures_cnss`, `enfant_handicape_cnss` and
    `enfant_handicape_sans_revenu_cnss`.
  - Split the age bands per Décret n° 2-72-541, art. 6: apprenticeship ends
    before 18, studies before 21; the under-12 band remains unconditional.
  - Raise the 4th–6th child amount from 36 DH to 100 DH from 2023-01-01,
    following the retroactive effect of Décret n° 2-23-715 (BO n° 7453). The
    maximum for six children becomes 1,200 DH/month.
  - A child without a birth date defaults to 1970-01-01 and is excluded from
    the age-based bands; the disability branch can still apply. Supply a birth
    date for dependent children.
  - A child born during a month is counted for that month.
  - The 108-day affiliation condition, Moroccan residence, the under-12
    “charge exclusive et effective” condition, the 60 % SMIG/SMAG salary
    condition, the father-income condition of loi n° 07-92 art. 21 for a
    disabled child, proof of schooling or disability and the art. 6(e) case
    remain unmodelled.
  - Add `revenu_etranger_imposable`: foreign income now raises before 2026
    instead of being silently included in the global IR base. Foreign income
    is taken at its gross positive amount and remains outside the capital
    rates.
  - `impot_plus_values` now raises before 2026 for a nonzero amount on
    listed or unlisted securities, instead of silently returning zero.
  - `impot_capitaux_mobiliers` now sums the gated leaves, so offsetting
    capital gains and losses cannot net to zero and bypass the pre-2026 gate.
    The same per-input check now covers foreign capital income, property gains
    and article 28 deductions.
  - The registration-duty pre-2026 guards now check the acquisition type, the
    payment-traceability flag, the certificate request and both capital-apport
    inputs, so an auxiliary input alone raises instead of returning zero.
  - The 2 % registration surcharge now applies only to acts from 2026-07-01,
    through the new `date_acte_enregistrement` / `_societe` inputs, and a
    *fonds de commerce* is no longer subject to the 300,000 DH threshold.
  - Fix the company-formation threshold: the 1,000 DH fixed duty applies when
    total subscribed capital (cash + non-exempt) is ≤ 500,000 DH and a
    non-exempt apport is present; above that, 0.5 % applies to the non-exempt
    apport with a 1,000 DH minimum. A cash-only formation remains exempt.
  - The CPU and auto-entrepreneur liberatory leaves now raise before 2026 when
    a non-net-réel regime is selected, even with zero turnover, instead of
    returning a silent zero.
  - Disclose the registration 2 % first trigger, the bank-credit / article 193
    carve-outs and the unmodelled share premium.
  - Backdate the 6,40 % employer family-allowance contribution to 2009-01-01
    (Décret 2-01-2723 art. 1, as amended by Décret 2-08-359); the 2019-07 date
    belongs to the benefit amounts, not the rate. The employer CNSS/AMO chain
    is therefore usable from 2016-01, like the employee chain.

## 0.12.0 - [#46](https://github.com/MasterSwords1/openfisca-morocco/issues/46)

* Tax and benefit system evolution.
* Impacted periods: 2010-01-01 onwards.
* Impacted areas: `parameters.impot_revenu`, `variables.impot_revenu`.
* Details:
  - Backdate the progressive IR scale to 2010: 0 / 30 000 / 50 000 / 60 000 /
    80 000 / 180 000 DH with 0 / 10 / 20 / 30 / 34 / 38 % for 2010–2024
    (Loi de finances n° 48-09), keeping the 2025 scale from 2025-01-01.
  - Encode the historical professional-expense deduction: a uniform 20 %
    capped at 30 000 DH from 2010 to 2022, then 35 % up to 78 000 DH and 25 %
    above, capped at 35 000 DH, from 2023 (Loi de finances n° 50-22).
  - **Correct the professional-expense base:** the forfait is computed on gross
    taxable pay before social contributions (art. 59-I); contributions remain a
    separate deduction (art. 59-II). This changes 2025 and 2026 IR when the
    forfait is below its cap, for example 120 000 DH of pay with 5 937.60 DH of
    contributions: the tax falls from 7 664.04 to 7 218.72 DH.
  - Replace the pre-2023 zero-threshold encoding with an explicit `taux_2010_2022`
    parameter; the two-rate regime and its 78 000 DH threshold start in 2023.
  - Encode the historical family-charge deduction: 360 DH per dependent
    (2 160 DH maximum) from 2010 to 2024, 500 DH in 2025 and 600 DH from 2026.
  - Tests at 2010, 2018, 2022, 2023 and 2024 cover the scale, the expense cap,
    the 78 000/78 001 DH switch, the 2 160/3 000 DH family caps and the
    contribution-free base.
  - Add a `ValueError` for IR before 2010; the default CNSS/AMO chain starts in
    2016, so 2010–2015 simulations must supply contributions explicitly.
  - Historical IR remains limited to salarial income plus supplied net-réel
    professional income; rental, capital, property and foreign income are
    still 2026-only.

## 0.11.0 - [#42](https://github.com/MasterSwords1/openfisca-morocco/issues/42)

* Tax and benefit system evolution.
* Impacted periods: 2026-01-01 onwards.
* Impacted areas: `variables.enregistrement`, `parameters.enregistrement`.
* Details:
  - Add registration duties on real-estate acquisitions: 4 % for built premises
    (art. 133-I-F-1°), 5 % for vacant land or buildings to be demolished
    (art. 133-I-G-1°), 6 % for a fonds de commerce (art. 133-I-A-1°), with a
    100 DH minimum (art. 133-II) and a 2 % surcharge for untraceable payment
    above 300,000 DH (art. 133-III).
  - Company capital: cash contributions are exempt (art. 129-IV-23°); other
    contributions pay a 1,000 DH fixed duty up to 500,000 DH and 0.5 % above
    (art. 135-I-1° / 133-I-H).
  - Add conservation fees under Décret 2-16-375: 1.5 % ad valorem + 100 DH
    fixed, with a 500 DH minimum; the 100 DH certificate is a separate
    optional formality.
  - Expose the household amounts (`droits_enregistrement`,
    `frais_conservation_fonciere`, `frais_acquisition_immobiliere_totaux`) and
    the company equivalents, plus the capital-contribution duty.
  - Correct the issue's rates: built commercial premises are 4 %, not 6 %;
    vacant land is 5 %; company formation is not a flat 0.5 %.
  - No parameter value changed for existing taxes.

## 0.10.2

* Documentation.
* Impacted areas: `openfisca_morocco/parameters/` metadata.
* Details:
  - Point the parameter references at official government sources instead of a
    private consolidator: SGG Bulletin Officiel PDFs (BO 5487-bis for the CGI,
    BO 7362 for the 2025 finance law, BO 7253 for the 2024 finance law) and the
    ANSS/CNSS official pages.
  - Ship the legislation parameters, situation examples and YAML scenarios in
    the wheel, and verify the installed wheel outside the checkout in CI.
  - No parameter value changed.

## 0.10.1

* Documentation.
* Impacted areas: `openfisca_morocco/parameters/` metadata.
* Details:
  - Replace the private-corpus and DGI-homepage references with public,
    article-level sources: Ma Loi for the CGI, CNSS for social contributions and
    family allowances, ANSS for direct social support, and Ma Loi for the AMO
    code.
  - The parameter explorer deployed from this package can now render usable
    "Références législatives" links; no parameter value changed.

## 0.10.0 - [#10](https://github.com/MasterSwords1/openfisca-morocco/issues/10) [#11](https://github.com/MasterSwords1/openfisca-morocco/issues/11)

* Tax and benefit system evolution.
* Impacted periods: all; the examples use 2025 and 2026.
* Impacted areas: `situation_examples/`, `reforms/`, `tests/situations/`,
  `tests/reforms/`.
* Details:
  - Add five situation examples alongside `salarie.json`: below and above the
    IR exemption, a couple with two children, a high earner, an employer-cost
    case and an ASD household. Each requests its outputs and is simulated and
    asserted.
  - Add `ReformeBaremeIR`, restoring the pre-2025 IR scale (30,000 DH exemption,
    38 % top rate) for distributional analysis, and `ReformeTVA`, setting the
    normal VAT rate to 18 % from 2025 while preserving the 2004-2024 history.
  - Add YAML situation tests for the IR, CNSS and benefit families, mirroring the
    JSON examples, and pytest coverage for the examples and both reforms.
  - No template demo situations or reforms remained to remove.

## 0.9.0 - [#33](https://github.com/MasterSwords1/openfisca-morocco/issues/33) [#34](https://github.com/MasterSwords1/openfisca-morocco/issues/34) [#35](https://github.com/MasterSwords1/openfisca-morocco/issues/35)

* Tax and benefit system evolution.
* Impacted periods: 2026-01-01 onwards for the new rules; professional net income
  and the salarial pipeline remain supported from 2025-01-01.
* Impacted areas: `variables.impot_revenu`, `variables.ir_regimes_professionnels`,
  `variables.ir_deductions_globales`, `variables.ir_patrimoine`, and their
  parameter files.
* Details:
  - Add the professional regimes (art. 32–44): net simplifié with the 15 %
    centres-de-gestion abatement, *contribution professionnelle unique* with the
    art. 40-I coefficients and the art. 73-II-B-6° complementary-duty table, and
    the auto-entrepreneur rates and ceilings. CPU and auto-entrepreneur taxes are
    liberatory and are added to the household total.
  - Add professional loss carry-forward through
    `deficit_professionnel_reportable`, with the four-year limit of article 12
    documented and left to the caller.
  - Add the article 28 deductions: donations, housing-loan interest capped at
    10 % of global income, and retirement premiums capped at 10 % (or 50 % of net
    salary for salary-only taxpayers).
  - Add the 20 % liberatory option on gross rents (arts. 64-IV, 73-II-F-12°),
    removing rents from the barème and from the withholding credit.
  - Add property capital gains (arts. 61-II, 63, 65) with the 15 % acquisition
    forfait, the main-residence and 140,000 DH exemptions and the 20 % rate, and
    foreign-source income with the 15 % / 20 % capital rates.
  - Gate the new rules from 2026 and raise on earlier inputs; document the
    unmodelled revaluation coefficient, treaty relief and foreign tax credits.
  - 40 new YAML cases, 4 gating tests, 2 table-guard tests for the art. 40-I
    coefficients and the art. 73-II-B-6° duty table, and 3 unit tests for the
    art. 28-III-A retirement-premium election.

## 0.8.0 - [#15](https://github.com/MasterSwords1/openfisca-morocco/issues/15)

* Tax and benefit system evolution.
* Impacted periods: professional income from 2025-01-01; rental and capital
  categories from 2026-01-01; salarial IR from 2025-01-01.
* Impacted areas: `variables.impot_revenu`,
  `parameters.impot_revenu.revenus_categories`,
  `parameters.impot_revenu.deduction_charges_famille`.
* Details:
  - Add professional, rental and capital income to the global IR base. The
    professional net profit is an input; rental income applies the 40 %
    abatement of article 64-II and the 10 % / 15 % withholding of article
    73-II, imputed against the tax due without restitution.
  - Encode the liberatory capital rates of article 73-II: dividends 11,25 % in 2026
    (10 % from 2027), fixed-income interest 30 %, listed gains 15 %, unlisted 20 %.
  - Apply the barème to `revenu_global_imposable` and add
    `impot_sur_le_revenu_menage`, the sum of individual liabilities, since IR is
    assessed per taxpayer.
  - Raise the 2026 family deduction to 600 DH per dependent (Loi de finances
    n° 50-25, article 7), retaining the 2025 value.
  - Rental and capital rules are gated from 2026 and raise on earlier inputs;
    professional income applies from 2025.
  - Document the article coverage and the unmodelled regimes in
    `docs/impot-revenu-categories.md`.


## 0.7.0 - [#24](https://github.com/MasterSwords1/openfisca-morocco/pull/24)

* Tax and benefit system evolution.
* Impacted periods: Salary input conventions for all periods; IR calculations
  remain supported from 2025-01-01 onwards.
* Impacted areas: `variables.impot_revenu`, `variables.cotisations_sociales`.
* Details:
  - Enter `salaire_brut_global` and `elements_exoneres` as monthly amounts.
    The IR pipeline sums these amounts before applying annual expense
    deductions, caps, tax brackets and family deductions.
  - Annual totals remain accepted for both inputs and for the monthly CNSS/AMO
    salary base `salaire_brut`, using `set_input_divide_by_period`. Existing
    annual YAML scenarios and the bundled API example retain their results.
  - To read an annual gross-pay or exempt-remuneration total in Python, replace
    `calculate(variable, "2025")` with `calculate_add(variable, "2025")`.
    Annual IR outputs and annual contribution overrides are unchanged.
  - Document every variable family's period, the distinct IR and CNSS/AMO
    salary bases, missing-month defaults and the limits of evenly distributing
    contribution salaries. Monthly withholding is still not modelled.

## 0.6.0 - [#6](https://github.com/MasterSwords1/openfisca-morocco/issues/6)

* Tax and benefit system evolution.
* Impacted periods: 2007-01-01 onwards (Article 99 effective dates).
* Impacted areas:
  - `tva_article99` (dated segments, effective-date API, date-scoped aggregation, nested `Article99SubItem` rows).
  - `data.tva_article99_catalog` (schema version 2, hoisted instruments, per-row `effective_attribution`, `subitems`).
  - `tva_article91_92` (two-level itemization, `abrogated` status, cross-article handoff test for the 2021 solar water heater move).
  - `data.tva_article91_92_catalog` (schema version 2, verbatim projection: 606 items plus 603 sub-items).
  - `scripts.build_article99_attribution` and `scripts.build_tva_article91_92_catalog` (generators, both `--check`-able).
  - `tests` (Article 99 acceptance tests and evidence guards, Article 91/92 itemization tests, and four provenance regressions).
* Details:
  - Give every Article 99 row an `effective_attribution`: the dated rate segment it belongs to, with a start and an end that are dated **independently**. A boundary is `proven` only when a primary source names the instrument; it then carries the instrument, the witness artifact, a SHA-256 labelled by artifact kind (`pdf_sha256` vs `text_sha256`) and a verbatim quote. Otherwise it is `bracketed`, carries a machine-readable `reason` and a `validity_bracket`, and carries **no date at all**.
  - Attribution is per boundary, not per row. A renumber creates no boundary, a rate move is `superseded` rather than `repealed`, and a removal that lands in another article is `exempted` with a `successor_article`.
  - Derive the dates mechanically in `scripts/build_article99_attribution.py`: the baseline is the original enactment (Loi 43-06 art. 5); a later boundary is dated from the row's own consolidated endnote when exactly one in-interval instrument is named; an *introduction* may be dated from a verbatim reproduction in exactly one in-interval finance-law transcription. These routes prove 299 of 420 rows (71,2 %); the 121 others stay bracketed with `repeal_not_witnessed` (109), `ambiguous_instruments` (7) or `introduction_not_witnessed` (6). No date is guessed from the abolition of a rate class.
  - Replace the earlier all-or-nothing row guard: the loader now rejects `valid_from` / `valid_to` on the snapshot row itself (dates belong only inside `effective_attribution`), validates each boundary, and requires `valid_from` / `valid_to` to equal the named instrument's own effective date.
  - Add the `on_date` keyword to `aggregate_article_99_turnover`. When supplied, every item must be proven to cover that date, and `valid_to` is treated as exclusive (the first day the successor text applied). A bracketed row raises `Article99UndatedItemError` instead of being priced.
  - Record the solar water heater handoff explicitly: Loi 65-20 art. 6 removed *les chauffe-eaux solaires* from Article 99 and added them as item 8° of Article 91, so the Article 99 end is `exempted` with `successor_article = 91`, and a test pins the Article 91 end of the link. The item returned to Article 99 at 10 % from 2022-01-01 by Loi 76-21.
  - Repoint the 2007 `source_pdf`: the packaged entry named an SGG index volume (`BO_5487_2007_SGG_index.pdf`) that contains no Article 99. The volume is now `BO_5487-bis_fr.pdf`; every published hash was re-computed from its artifact, and a test does so on every run.
  - Itemize the nested sub-items of all three exemption catalogs (issue #6 box 6). Article 99's corpus splits a multi-product clause into `billable_leaf` rows; all 134 are now exposed as `Article99SubItem` rows with an explicit `parent_item_id` instead of being flattened into the clause quote. A sub-item has no independent effective date, so `effective_attribution` returns the parent's object by identity and the packaged artifact stores no copy.
  - Replace the Article 91/92 packaging with a verbatim projection. `scripts/build_tva_article91_92_catalog.py` copies each corpus row unchanged into `items` (article-level context and numbered clauses, addressed by corpus ID) and `subitems` (nested bullets and letters, addressed by `<parent>-sub-<n>` with the corpus ID kept as `source_item_id`). The projection is 606 + 603 rows, has no aliasing, and `--check` re-runs it and recomputes every quote. Three defects in the previous packaging are now impossible by construction:
    - two clauses were merged into their neighbours and the remaining IDs renumbered, so 24 packaged IDs named a different clause than the corpus row they claimed (2007 Article 92 `17°` *Fondation Cheikh Zaïd* and `31°` *Sala Al-Jadida*);
    - 45 clauses printed `(abrogé)` were published as `in_force_in_snapshot`;
    - 605 corpus rows were silently dropped (603 nested plus the two merged ones).
  - Keep `abrogated` rows and label them: `TVAExemptionItem.is_abrogated` reports the status the consolidated text prints, so a repeal stub is visible rather than dropped or mislabelled as in force.
  - Re-project each Article 99 item's `conditions` from its corpus row. Six clauses had lost their `exclusion` qualifier when first packaged, which silently widened the exemption; quote and rate are now asserted identical to the corpus at the same time.

## 0.5.0 - [#7](https://github.com/MasterSwords1/openfisca-morocco/issues/7)

* Tax and benefit system evolution.
* Impacted periods: 2019-07-01 onwards.
* Impacted areas:
  - `parameters.prestations_sociales.allocations_familiales` (new CNSS family allowances grid).
  - `variables.allocations_familiales` (new variables `nombre_enfants` and `allocations_familiales` on `Household`).
  - `tests` (new YAML and Python tests for CNSS family allowances).
* Details:
  - Model contributory CNSS family allowances (*allocations familiales*) on `Household` with monthly periodicity (`MONTH`), grounded in primary legal instruments:
    - Dahir portant loi n° 1-72-184 du 27 juillet 1972 (articles 38 à 41).
    - Décret n° 2-19-461 du 19 juillet 2019 fixant les montants mensuels par enfant.
  - Implement statutory parameter grid:
    - `plafond_enfants`: statutory maximum of 6 eligible children per insured.
    - `montant_enfants_1_a_3`: 300 MAD / month per child for ranks 1 to 3.
    - `montant_enfants_4_a_6`: 36 MAD / month per child for ranks 4 to 6.
  - Implement variables:
    - `nombre_enfants`: computed from `household.nb_persons(Household.CHILD)` by default, or accept direct input overrides.
    - `allocations_familiales`: computed for `Household` over `MONTH` using the statutory tiered scale and legal 6-child cap.
  - Tested across 0, 1, 2, 3, 4, 6, 8, and 10 children scenarios in YAML (`allocations_familiales.yaml`) and pytest (`test_allocations_familiales.py`), including salary-independence and input override validation.

## 0.4.0 - [#5](https://github.com/MasterSwords1/openfisca-morocco/issues/5)

* Tax and benefit system evolution.
* Impacted periods: all.
* Impacted areas:
  - `parameters.prestations_sociales.cotisations` (new CNSS and AMO parameters).
  - `variables.cotisations_sociales` (new mandatory social contributions and employer charges).
  - `variables.impot_revenu` (formula for `cotisations_sociales_obligatoires`).
  - `tests` (new YAML and Python tests for social contributions).
* Details:
  - Model mandatory Moroccan social security contributions (CNSS) and mandatory health insurance (AMO) on `Person` with monthly periodicity (`MONTH`), grounded in primary statutes:
    - Dahir portant loi n° 1-72-184 (sécurité sociale) et Décret n° 2-02-175 fixant le plafond des rémunérations soumises à cotisation CNSS à 6 000 MAD par mois.
    - Loi n° 03-14 et Décret n° 2-14-540 instituant l'indemnité pour perte d'emploi (IPE).
    - Loi n° 65-00 portant Code de la Couverture Médicale de Base et Décret n° 2-05-734 modifié par Décret n° 2-14-707 (AMO).
    - Prestations familiales (6,40 % patronale, Décret n° 2-19-461) et taxe de formation professionnelle (1,60 % patronale, Loi n° 30-97).
  - Add monthly variables: `salaire_brut`, `cotisation_cnss_salarie`, `cotisation_amo_salarie`, `cotisations_sociales_salarie`, `cotisation_cnss_employeur`, `cotisation_amo_employeur`, `cotisations_sociales_employeur`, and `cout_employeur`.
  - Provide a formula for `cotisations_sociales_obligatoires` on `YEAR` in the IR pipeline that aggregates monthly employee social contributions (CNSS + AMO), allowing gross-to-net salary and income tax simulations without requiring hand-entered social contributions.
  - Verified across monthly income levels below, at, and above the 6 000 MAD ceiling in `tests/cotisations_sociales.yaml` and `tests/test_cotisations_sociales.py`.

## 0.3.0 - [#6](https://github.com/MasterSwords1/openfisca-morocco/issues/6)

* Tax and benefit system evolution.
* Impacted periods: 2004-01-01 onwards.
* Impacted areas:
  - `entities` (new `Company` entity).
  - `parameters.tva` (new).
  - `variables.tva` (new).
  - `tva_article99` (snapshot-scoped Article 99 catalog listing and lookup).
  - `tva_article91_92` (snapshot-scoped exemption catalog listing and lookup).
  - `tva_article100` (date-scoped specific-rate history and tax calculation).
  - `tva_article15` (separate pre-CGI historical snapshot lookup).
  - `data` (Article 91/92 and 99 snapshots, Article 100 effective periods, and quote provenance).
  - `tests` (new YAML and Python tests).
* Details:
  - Add the `Company` entity and the monthly TVA declaration of CGI articles 98, 99, 101, 104 and 247-XXXXI: collectée per rate, deductible after prorata, net payable and carry-forward credit, plus `chiffre_affaires_taux_abroge` which isolates revenue declared on an abrogated rate.
  - Encode dated rates 2004-2026 from the verified finance-law dataset: 20 / 14 / 10 / 7 % until 31 December 2023, then 20 / 10 % only. The 14 % and 7 % brackets stay declared for historical simulation but carry `en_vigueur = 0` from 2024-01-01, so they can never be applied silently.
  - Encode the seven transitional schedules of article 247-XXXXI (electricity 16/18/20, electricity meter 11/15/20, renewable electricity 12/10, sugar 8/9/10, transport excluding urban and road haulage 16/18/20, urban and road transport 13/12/10, insurance brokers 12/10), selected by the `tva_operation_transitoire` input. No transitional rate is declared before 2024: before that date the operations fell under the general rates.
  - Give `Company` a single `membres` role, because OpenFisca cannot instantiate a group entity without one; no formula reads it.
  - The rate figures are checked against the corpus by `tests/test_tva_taux.py`, and the declaration arithmetic reproduces the validated Catala test of the corpus (257 000 / 150 000 / 107 000) in `tests/tva.yaml` and `tests/test_tva_simulation.py`.
  - Add source-ordered Article 99 item listing and exact item lookup for consolidated snapshots 2007, 2010, 2014, 2018, 2021, 2024 and 2026. Each result retains its edition, item ID, rate, verbatim quote, corpus source path, parent context and available quote-backed citations to finance laws. The packaged quotes now exclude unrelated page-footer notes; a footer note is not assigned to a nearby item by position alone. Product descriptions are not classified, snapshot labels do not assert continuous validity, and the missing 2004 CGI Article 99 edition and broader history gaps remain open for issue #6.
  - Add an explicit Article 99 item-ID turnover aggregator for callers that have selected a legal category. It sums bases by the rate documented in one snapshot and rejects items that cite Article 247 transitional schedules.
  - Add a separately named, fixed-snapshot API for the complete 2006 LAR Article 101 list. It retains all 38 quotes, rates, conditions, deduction treatment, source URLs and hashes, and the LAR Articles 212/213 date and repeal citations. This is not CGI Article 99 and does not fill the missing 2004–2005 Article 15 lists or claim continuous validity. The snapshot also names the enacting Bulletin officiel n° 5382 bis as a verified live primary source (fetched 2026-11-14, byte-identical SHA-256) and records that the 2006 text numbers the rate articles 99/100/101/102 where the 2007 and later editions number them 97/98/99/100, so a 2006 Article 100 is not the article exposed by `tva_article100`.
  - Add a separate API and packaged catalog for Loi n° 30-85 Article 15 lists as of 1 January 2004 (40 items) and 1 January 2005 (41 items), retaining source quotes, rates, deduction treatment, conditions, item IDs, available DGI endnotes, Gazette amendment citations and reviewed source-chain evidence. This pre-CGI data is independent of Article 99 and LAR Article 101 and makes no continuous-validity or product-classification claim. The available-source review found no additional non-finance Article 15 amendment, but the 2002 DGI baseline PDF is not pinned and the incomplete Gazette run prevents an exhaustive negative.
  - Add exact Article 91 and 92 exemption lookups for consolidated snapshots 2007, 2010, 2014, 2018, 2021, 2024 and 2026. Preserve quoted clauses and deduction rights while removing snapshot-date markers that could be mistaken for continuous validity.
  - Add CGI Article 100 per-unit rates for 2007–2019, including the 2011 metal-rate change and the 2020 repeal. Calculate monthly output TVA from explicitly supplied hectolitres/grams, include it in the company declaration total, and flag non-zero quantities outside the verified period.

## 0.2.2 - [#4](https://github.com/MasterSwords1/openfisca-morocco/issues/4)

* Tax and benefit system evolution.
* Impacted periods: all.
* Impacted areas:
  - `parameters` (provenance gate).
* Details:
  - Make the provenance gate match OpenFisca's semantics: `metadata` is not inherited, so a reference declared on a parent node is invisible on its children at runtime. Each leaf parameter must now carry its own `metadata.reference`, or attach one to each dated value (`values: {2025-01-01: {value: ..., metadata: {reference: ...}}}`).
  - A scale stays one legal object: a reference on the scale covers its brackets, and only an unsourced scale falls back to per-bracket checks.
  - Move the article 59 and article 74 references from the file roots to the four and two leaf parameters that actually carry the figures, so `parameters(...).impot_revenu.frais_professionnels.plafond.metadata` now names its article.
  - Accept the date-keyed reference form used when a figure's source changes over time.

## 0.2.1 - [#4](https://github.com/MasterSwords1/openfisca-morocco/issues/4)

* Tax and benefit system evolution.
* Impacted periods: all.
* Impacted areas:
  - `parameters` (provenance gate).
* Details:
  - Add `tests/test_parameter_provenance.py`: every parameter value must resolve a `metadata.reference` (title + href), declared on the value or on its closest ancestor. A parameter file with an untraceable number now fails `make test` and therefore CI.
  - The gate loads each file with the OpenFisca parameter loader, so a malformed parameter file fails here as well.

## 0.2.0 - [#16](https://github.com/MasterSwords1/openfisca-morocco/pull/16)

* Tax and benefit system evolution.
* Impacted periods: all.
* Impacted areas:
  - `benefits` (removed).
  - `housing` (removed).
  - `income` (removed).
  - `stats` (removed).
  - `taxes` (removed).
* Details:
  - Remove the country-template demo legislation, none of which modelled Moroccan law: `basic_income`, `housing_allowance`, `parenting_allowance`, `meal_price`, `swimming_pool_access`, `pension`, `housing_tax`, `income_tax`, `social_security_contribution`, `disposable_income`, `total_benefits`, `total_taxes`, the demo housing and income inputs (`rent`, `accommodation_size`, `housing_occupancy_status`, `postal_code`, `salary`, `capital_returns`) and the demo parameters under `benefits`, `taxes` and `general`.
  - The package now only models Moroccan legislation: the impôt sur le revenu of CGI articles 56 to 74, as reformed by the Loi de Finances 2025.
  - Remove the demo reforms and their tests; real Moroccan reform examples are tracked separately.
  - Replace the demo situation examples with a single Moroccan salaried example, used by the OpenFisca Web API specification.
  - Keep `birth` and `age` as factual demographics (no legal reference), since Moroccan age-based provisions will need them.

## 0.1.0 - [#1](https://github.com/MasterSwords1/openfisca-morocco/pull/1)

* Tax and benefit system evolution.
* Impacted periods: from 2025-01-01.
* Impacted areas:
  - `taxes` (impôt sur le revenu).
* Details:
  - Add the progressive annual IR barème of CGI article 73-I, as reformed by the Loi de Finances 2025 (0 / 10 / 20 / 30 / 34 / 37 %).
  - Add the article 59 professional-expense deduction (35 % up to 78 000 DH of gross pay, 25 % above, capped at 35 000 DH).
  - Add the article 74 family-charge deduction (500 DH per dependent, maximum 6).
  - Derive `salaire_net_imposable` and the net `impot_sur_le_revenu` from those inputs.

## 0.0.1 - [#0](https://github.com/openfisca/country-template/pull/0)

* Tax and benefit system evolution.
* Impacted periods: all.
* Impacted areas:
  - `benefits`.
  - `demographics`.
  - `housing`.
  - `income`.
  - `stats`.
  - `taxes`.
* Details:
  - Import model from template
