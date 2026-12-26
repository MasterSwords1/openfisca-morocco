# Candidate legislation domains evaluation

This note evaluates three candidate domains raised during the Milestone v0.25
scope review (issue `#215`) against Moroccan primary law and OpenFisca
modelling criteria (public statutory parameters, vectorized household/company
relevance, and non-duplication of existing modules).

## 1. Work accidents & occupational diseases (AT/MP — Loi n° 18-12)

- **Statutory basis:** Loi n° 18-12 relative à la réparation des accidents du
  travail (Dahir n° 1-14-190 du 29 décembre 2014, *BO n° 6328* du 22 janvier
  2015).
- **Structure:** Unlike CNSS social security branches, Moroccan AT/MP coverage
  is **mandatory private insurance** underwritten by private insurance
  companies regulated by ACAPS, not a statutory flat-rate payroll tax.
  Employer premiums vary by sector risk class and insurer tariff rather than a
  single *Bulletin officiel* rate.
- **Statutory benefits:** Daily temporary incapacity allowances (*indemnité
  journalière*, two-thirds of daily wage) and permanent incapacity annuities
  (*rente d'IPP* based on useful annual wage and disability rate *taux d'IPP*,
  plus survivor annuities).
- **Recommendation:** **Defer to a dedicated future milestone.** Employer
  premiums cannot be modelled from statutory BO rates alone without
  non-statutory insurance tariff assumptions. Statutory IPP/daily indemnity
  formulas could be added later if disability-income microsimulation requires
  them.

## 2. Stock-exchange / securities transaction tax

- **Statutory basis:** Code Général des Impôts (CGI).
- **Finding:** Morocco does **not** levy a general financial-transaction tax or
  registration duty on Casablanca Stock Exchange equity trades (CGI art. 129
  exempts listed-share transfers). Equity capital gains (*profits de capitaux
  mobiliers*) are already modelled in `impot_revenu.py` (`impot_plus_values`:
  15 % for listed shares under CGI art. 73-II-C-1°, 20 % for unlisted shares
  under art. 73-II-F-2°), and dividends are modelled via `impot_dividendes`
  (arts. 73-II-B-7° and 247-XXXVII-C). Stock-exchange brokerage and AMMC fees
  are contractual/regulatory market commissions rather than taxes.
- **Recommendation:** **Out of scope (already covered by capital-gains IR).**
  No separate stock-exchange transaction tax module is warranted.

## 3. Expanded *Caisse de compensation* subsidies

- **Current coverage:** `accises.py` and `parameters/accises/compensation.yaml`
  already model butane gas (12 kg and 3 kg cylinders, including the May 2024
  10 DH/12 kg subsidy reduction) and sugar subsidies historically.
- **Remaining product:** National soft-wheat flour (*farine nationale de blé
  tendre*, FNBT) is administered through ONICL tenders, quotas, and variable
  import price differentials rather than a fixed statutory per-unit dirham
  subsidy published in the *Bulletin officiel*.
- **Recommendation:** **Keep current butane + sugar scope** until an official
  archived ONICL/Caisse de compensation unit-subsidy time series is available
  for FNBT.
