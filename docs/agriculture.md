# Agricultural income and the agricultural exemption: decision note

Issue: [#95](https://github.com/MasterSwords1/openfisca-morocco/issues/95).
Outcome: **excluded** from the package, with the reasons and sources below.

## What the law says

The CGI 2026 (consolidated DGI edition, BO n° 7465 bis) gives agricultural
income a regime of its own:

- **Definition (art. 46).** Agricultural income is the profit of a farmer or
  breeder from a plant or animal production cycle, from processing activities
  that are not industrial, and from aggregation projects under loi n° 04-12.
- **Permanent IR exemption (art. 47-I).** Taxpayers with agricultural income
  whose annual turnover is **below 5,000,000 DH** are permanently exempt. If a
  given year falls below the threshold, the exemption only applies when
  turnover stayed below it for **three consecutive years**.
- **Regimes (art. 48).** The **forfait** regime applies by default. Taxpayers
  may opt for the **net réel** regime; it is mandatory for individual farmers
  and joint owners whose agricultural turnover exceeds **2,000,000 DH**, and
  for companies outside the IS.
- **Forfait base (arts. 49–51).** The annual profit is hectares × a per-hectare
  rate (or trees × a rate per essence and per foot), fixed **annually in each
  prefecture or province by a local commission**, on the tax administration's
  proposal, and separately by commune and by land category (irrigated,
  non-irrigated, rice, regular plantations, irregular fruit and forest trees).
- **VAT (art. 91-I-A).** Sales of many farm and food products (bread, flour,
  milk, sugar, dates, fresh fish, and the other listed items) are exempt
  **without a right to deduction**. The treatment of processed agricultural
  products has specific regimes (for example the non-apparent tax recovery on
  agro-food production).

## Data availability

- **Forfait rates:** they are set by communal commissions. No open dataset of
  the per-hectare and per-tree rates was found, and they change every year.
- **Farm structure:** the agricultural census published by the Ministry of
  Agriculture (and the HCP surveys) describe areas, crops and livestock, but
  not tax turnover or tax bases.
- **Net réel:** it needs farm bookkeeping, which the public statistics do not
  provide at the individual level.

## Options and cost

| Option | Cost | Legal risk |
|---|---|---|
| Full forfait model | 5–8 person-days, plus the communal rates as data | **High**: without the official rates the base would be invented |
| Turnover-threshold proxy only (art. 47-I) | 1–2 person-days | Low, but it only says "exempt" and never computes the tax |
| Net réel for large farms | 3 person-days, reusing the professional-regime machinery | Medium: needs declared farm accounts |
| Exclude | none | none |

## Decision

**Exclude the agricultural tax from the package.** The decisive base of the
forfait is fixed by local commissions and is not publicly available, and the
net réel needs farm accounting data that no public source carries. A
threshold-only proxy would return "exempt" for nearly every farm and would
mislead more than it informs. The exclusion covers both the IR regime and the
VAT exemption lines, which the package does not model either.

Revisit if the DGI publishes the communal forfait scale, or if a user supplies
verified farm accounts for the net réel. The coverage matrix records the
decision as `excluded`.
