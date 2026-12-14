# Survey-based microsimulation (CEQ-style): assessment

Decision note for
[#75](https://github.com/MasterSwords1/openfisca-morocco/issues/75),
checked on 2026-12-14.

**Recommendation: no-go for a full CEQ-style microsimulation at this time.**
A narrower TVA-only incidence exercise is feasible; its cost and the
conditions under which it would be worth doing are set out below.

## What a CEQ-style study needs

A Commitment to Equity (CEQ) fiscal-incidence study starts from
representative household microdata and compares income before and after
taxes, social contributions and transfers, to measure how each instrument
changes inequality and poverty. It needs:

- household microdata with **income and consumption**;
- a way to **assign each instrument** to households: direct taxes and
  contributions from reported earnings, indirect taxes from consumption by
  product;
- **calibration** to national accounts and to actual tax receipts;
- explicit assumptions about informality, evasion and tax shifting.

The direct-tax side needs reported gross income. The indirect side needs
detailed consumption. The HCP public files provide the second, not the
first.

## Candidate surveys

The HCP open-data catalogue
([hcp.ma](https://www.hcp.ma/Micro-donnees-Open-data_r632.html)) lists four
surveys. What each file actually contains was checked by reading the
distributed file metadata, not the catalogue description alone.

| Survey | Reference year | Size | Contents | Weights | Fit |
|---|---|---|---|---|---|
| [ENCDM 2014](https://www.hcp.ma/Enquete-Nationale-sur-la-Consommation-et-les-Depenses-des-Menages-ENCDM-2014_a2946.html) | 2013/2014 | 15 970 households, 75 691 persons | Household file (792 variables): detailed consumption by group and sub-group. Individual file (16 variables): demographics, education, activity, profession, sector. | `coef_ménage`, `coef_indiv` | Best available: consumption side yes, income side no |
| [ENNVM 2007](https://www.hcp.ma/Enquete-Nationale-sur-les-niveaux-de-vie-des-Menages-ENNVM-2007_a2948.html) | 2006/2007 | 7 062 households, 36 333 persons | Household file (174 variables) and individual file (14 variables), same structure as ENCDM, SAV and TXT | `coef_ménage`, `coef_individu` | Superseded by ENCDM 2014 |
| [ENET 2012](https://www.hcp.ma/Enquete-Nationale-sur-l-Emploi-du-Temps-ENET-2012_a2947.html) | 2012 | 8 990 households, 16 395 adults (15+), 2 817 children (7–14) | Time use: household file, adult diary, child diary | included | Not a candidate: no income or expenditure |
| [RGPH 2014](https://www.hcp.ma/Recensement-General-de-la-Population-et-de-l-Habitat-RGPH-2014_a2945.html) | 2014 | census | Demographics, education, activity, housing, STATA/TXT/SPSS | included | Population calibration only |

No post-2014 survey is listed in the open-data catalogue as of
2026-12-14. The most recent public microdata are therefore twelve years old.

## Access constraints and licence

- **Access:** free download from `hcp.ma`, no registration. The files are
  anonymised broad-diffusion microdata (*fichier de microdonnées à grande
  diffusion*): the metadata notes state that some information was aggregated
  or removed, under statistical secrecy legislation.
- **Licence:** the HCP [Terms of Use v1.0](https://www.hcp.ma/Conditions-generales-d-utilisation-Version-1-0_a2194.html)
  allow the "indicateurs" of `hcp.ma` and `bds.hcp.ma` to be downloaded and
  reused, including commercially, under **CC BY 4.0** "sauf spécification
  contraire", with attribution and a note of any modification. No
  microdata-specific licence was found on the survey pages. Whether CC BY
  4.0 covers the downloadable microdata files should be confirmed with the
  HCP in writing before any redistribution.
- **Practical constraints:** French documentation, large files, no income
  variables. The metadata note asks users to cite the HCP.

The package should not redistribute the raw survey files. A data package
would document the download URLs, checksums and the HCP citation instead.

## What the data supports, and what it does not

Supported:

- **TVA incidence** by consumption group: the model has the 2014 Article 99
  catalog snapshot (alongside 2007, 2010, 2018, 2021, 2024 and 2026) and the
  2014 Article 91/92 exemption lists, so each consumption sub-group can be
  mapped to an exact item ID and rate.
- **Benefit incidence** for family allowances and ASD at eligibility level,
  from the individual roster (age, relationship, activity), with the caveats
  of the corresponding model pages.
- **Distributional tables** by consumption quintile: the survey ships its own
  quintiles and extrapolation weights.

Not supported without imputation:

- **IR and CNSS/AMO incidence.** The public files contain no salary, no
  contributions and no IR liability. The individual file describes activity,
  profession and sector but carries no earnings. The household file's
  `DAM_G911` "Paiements fiscaux" is an expenditure category, not a reported
  income-tax bill.
- **Excise incidence for tobacco:** the model does not cover tobacco duties
  ([#74](https://github.com/MasterSwords1/openfisca-morocco/issues/74)).
  Alcohol and tobacco are recorded only as expenditure, not as the physical
  quantities Article 100 needs.
- **Any post-2014 analysis.**

There is also a year mismatch: the survey year 2014 predates the encoded
CNSS/AMO parameters (2016), so even salaried IR cannot be computed from the
survey without supplying contributions explicitly, and it predates the 2024
TVA and 2025 IR reforms. Only the TVA side lines up with a modelled year.

## Mapping onto the model

| Model instrument | Survey input | Gap |
|---|---|---|
| TVA, monthly `Company` | `DAM_G*` consumption sub-groups | Manual mapping of roughly 600 sub-groups to Article 99 item IDs; the catalogs deliberately do not classify descriptions |
| Article 100 specific taxes | Alcohol/tobacco expenditure | No physical quantities (hectolitres, grams) |
| IR, annual `Person` | none | No gross salary or contributions; `salaire_brut_global` and `cotisations_sociales_obligatoires` are required inputs |
| CNSS/AMO employee and employer | none | No earnings; parameters start in 2016 |
| Family allowances | individual roster | Ages and relationship exist; the 60 % SMIG salary condition and affiliation cannot be checked |
| ASD | individual roster | No RSU index; only the administrative conditions could be taken as inputs |

## Minimal data package

If a scoped study were done, the package would contain:

1. a loader from the HCP SAV files to `Household`/`Person` situations,
   preserving the extrapolation weights;
2. a variable dictionary with provenance (URL, SHA-256, HCP citation);
3. a versioned **consumption-to-instrument mapping table**, each row citing
   its legal item;
4. **calibration targets**: household final consumption by product from the
   HCP national accounts, TVA receipts from the tax administration, and
   population totals;
5. an incidence engine and standard tables (pre/post fiscal income, shares by
   quintile, poverty headcount under alternative assumptions);
6. validation fixtures reproducing two or three published aggregates within a
   stated tolerance;
7. documentation of assumptions and limits.

Raw survey files stay out of the repository.

## Cost estimate

Person-days for a first study. These are estimates, not measurements;
assumption: one experienced developer-researcher who knows the model, reusing
the existing TVA catalogs.

| Component | Person-days |
|---|---|
| Data load, variable dictionary | 2–3 |
| Cleaning, household/individual merge, weights | 2–3 |
| Consumption-to-TVA mapping with legal citations | 8–12 |
| Calibration to national accounts and receipts | 3–4 |
| Incidence engine and standard tables | 4–6 |
| Validation and documentation | 4–6 |
| **Total, TVA and benefits** | **23–34 (about 5–7 weeks)** |
| Optional income imputation for IR/CNSS | +10–15, research-grade results |

**Maintenance:** 1–2 days a year for rate changes; 10–15 days when a new
survey is published (re-mapping, re-calibration), plus a review of each
fiscal reform. Cheap while nothing moves, but the study ages: the newest
public file is from 2014.

## Verdict

**No-go for a full CEQ-style microsimulation now.**

1. The public microdata carry no income or contribution variables, so IR and
   CNSS/AMO, the direct side of CEQ, can only be imputed, and the imputation
   would dominate the result.
2. The most recent public survey is ENCDM 2014 (checked 2026-12-14), so the
   conclusions would describe 2014, before the encoded contribution layer and
   the 2024–2026 reforms.
3. Five to seven person-weeks for a consumption-only exercise is not
   justified while there is no evidence that such studies would be used.

A **TVA-only incidence exercise** on ENCDM 2014 (roughly 15–20 person-days,
the mapping still the dominant cost) is feasible if a maintainer or partner
wants a demonstration. It should be labelled "2014 consumption-tax
incidence", not CEQ.

What would change the decision: a post-2020 HCP survey with income variables,
or funding for the scoped exercise. Until then, no implementation issue should
be opened, and the package keeps stating that it ships no microdata (see
[coverage](coverage.md)).
