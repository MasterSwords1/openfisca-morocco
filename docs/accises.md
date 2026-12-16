# Excise duties (TIC) and price compensation

This page describes what the `accises.tic` parameters model, what they do
not, and why household incidence of these taxes cannot be computed from the
package alone.

## What is modelled

The `accises.tic` parameter tree encodes quotités of the *taxe intérieure de
consommation* (TIC, dahir portant loi n° 1-77-340 of 9 October 1977, article 9)
read in an official finance law. Every entry carries its unit of perception,
its effective date, and the Bulletin Officiel reference that prints it.

| Entry | Unit | Values |
| --- | --- | --- |
| Cigarettes, specific | DH per 1000 cigarettes | 100 (2022), 175 (2023), 275 (2024), 400 (2025), 550 (2026) |
| Cigarettes, ad valorem | share of the public price excl. VAT and specific TIC | 67 % (2022), 66 % (2023), 64 % (2024), 61 % (2025), 56.5 % (2026) |
| Cigarettes, minimum | DH per 1000 cigarettes | 710.2 (2022), 782.1 (2023), 826.7 (2024), 900.9 (2025), 953 (2026) |
| Water and lemonade, up to 5 g sugar/100 ml | DH per hectolitre | 30 from 2024 |
| Water and lemonade, 5 to 10 g sugar/100 ml | DH per hectolitre | 40 from 2024 |
| Water and lemonade, 10 g sugar/100 ml or more | DH per hectolitre | 45 from 2024 |
| Water and lemonade, other | DH per hectolitre | 20 from 2024 |
| Beer | DH per hectolitre | 1 550 from 2024 |
| Wine | DH per hectolitre | 1 150 from 2024 |
| Ethyl alcohol for spirits | DH per hectolitre of pure alcohol | 25 500 from 2024 |
| Heavy fuel oil | DH per 100 kg | 24.24 from 2025 |
| Recovered fuel oils | DH per 100 kg | 24.24 from 2025 |
| Coal | DH per 100 kg | 12.48 from 2025 |
| Bitumen | DH per 100 kg | 51 from 2025 |
| Lubricating oils | DH per 100 kg | 234 from 2025 |
| Gasoil | DH per hectolitre | 222.20 from 1995; 242.20 from 31 July 1996 |
| Supercarburant, including unleaded | DH per hectolitre | 376.40 from 1995 (no later value encoded) |

The cigarette schedule is the only entry with a full five-year history: the
2022 finance law (BO n° 7049 bis, p. 2617) sets the 2022 rate and prints the
years 2023 to 2026 in the same table. The drinks rates come from the 2024
finance law (BO n° 7259 bis, p. 2926) and the energy rates from the 2025
finance law (BO n° 7362, p. 2976). The gasoil and supercarburant quotités are
the tableau C values set by the 1995 finance law (BO n° 4287 bis,
p. 698), read from the page image because that issue's text layer is unusable.
Gasoil was then raised from 222.20 to 242.20 DH/hL by décret n° 2-96-629 of
31 July 1996 (BO n° 4400, p. 443), whose annex reprints tableau C with dotted
rows for unchanged lines; the supercarburant row is dotted out there. The
consolidated dahir published by MCINET (modifications through the 2005 finance
law) prints the same two values, and the 2025 finance law reprint dots both
rows out. No source read records a later change, but a dotted row only proves
that law did not change the line, so they apply to later periods as the latest
known values. The MEF working paper n° 73 (February 2002) gives 220.20 for 1995
(2 DH below the BO figure) and a 254.20 interim gasoil value for July 1996;
the latter could not be read in the BO and is not encoded.

A simulation before the first encoded date of an entry raises
`ParameterNotFoundError` instead of applying an unverified rate.

## What is not modelled

**No up-to-date consolidated TIC table is available in an accessible
official document.** The customs administration (`douane.gov.ma`) rejects
requests and the compensation report on `finances.gov.ma` times out; the
MCINET consolidation of the dahir stops at the 2005 finance law. The finance
laws reprint only the lines they change, dotted lines standing for unchanged
text, so rebuilding the whole article 9 from 1977 would require reading every
modifying law. The package therefore encodes only lines read in a law or a
decree, and leaves the rest out:

- tobacco classes other than cigarettes (cigars, rolling tobacco, pipe
  tobacco, heated tobacco, e-liquids);
- other drinks rows (cider, denatured alcohol) and the sugar-content table
  (tableau L), whose 2024 columns are hard to read line by line;
- most energy products: only gasoil, supercarburant and the five rows
  reprinted by the 2025 finance law are encoded; the rest of tableau C
  (other fuel grades, gases, special products) is not;
- electrical appliances, tyres and the other product tables.

## Price compensation

Price compensation for butane, sugar and flour is a State transfer to
distributors and producers, not a tax rate. The `accises.compensation` tree
encodes the values published by the Cour des comptes in its 2014 thematic
report *Le système de compensation au Maroc* (which cites the Caisse de
compensation for the underlying figures):

| Product | Entry | Denominator | Values |
| --- | --- | --- | --- |
| Butane | Subsidy as a share of the public price | share of price | 157 % (2008), 91 % (2009), 161 % (2010), 210 % (2011), 224 % (2012), 201 % (2013) |
| Butane | Compensation charge | DH per year | 9.36 bn (2008) to 15.2 bn (2013) |
| Sugar | Unit subsidy | DH per kg | 2.0 (2000), 2.3 (2006), 2.1 (2008), 2.3 (2009), 2.8 (2010), 4.1 (2011), 4.1 (2012), 2.9 (2013) |
| Sugar | Compensation charge | DH per year | 1.902 bn (2000) to 3.59 bn (2013) |
| Sugar | Flat-rate subsidy | DH per tonne | 2 000 (30 Aug 1996), 2 140 (27 Oct 2011), 2 366 (27 Nov 2011), 2 661 (31 Dec 2012) |
| Flour | Unit subsidy, FNBT outside the southern provinces | DH per quintal | 143.375 (2014 report) |
| Flour | Unit subsidy, FNBT in the southern provinces | DH per quintal | 238.375 (2014 report) |
| Flour | Unit subsidy, FSBT in the southern provinces | DH per quintal | 255.432 (2014 report) |
| Flour | FNBT compensation charge | DH per year | 1.519 bn (2001) to 1.377 bn (2012) |
| Butane | Average subsidy per 12 kg bottle | DH per bottle | 53.47 (Jan-Aug 2025 average), 61.79 (Jan-Aug 2026 average) |
| Sugar | Flat-rate consumption subsidy since the 2023 revaluation | DH per tonne | 3 670 from 14 Apr 2023 |

Annual series are dated on 1 January of the year they cover. The flour unit
amounts carry no legal effective date in the report, so they are dated
2014-01-01, the report's publication year, and should be read as a snapshot.
Each dated value remains in force until the next one: a replaced subsidy keeps
its last value for past periods instead of disappearing. None of the three
schemes had ended at the report date, so no line carries an end marker yet; if
a later official source ends one, set an `en_vigueur` indicator to 0 (as the
VAT parameters do) rather than deleting the line.

The butane and sugar lines after 2013 come from the MEF *Rapport sur la
compensation* (2027 budget document), read through its archived copy because
`finances.gov.ma` is not reachable. The butane figures are averages over
January-August, dated at the start of the year they cover; the 2026 value
covers January-August only. The sugar series is kept separate
(`subvention_forfaitaire_consommation`): the 2013-2023 values are not verified,
so nothing is interpolated between the 2 661 DH/t of 2012 and the 3 670 DH/t of
14 April 2023.

Gaps remain. The 2014 report gives the butane subsidy only as a share of the
price, not in DH per kg or per bottle. The 2027 report charts per-bottle
amounts for 2015-2025 and quotes 61 DH (2024) and 51 DH (2025) in prose, but
those values are not encoded: only the January-August averages of 2025 and
2026 are. The Caisse de compensation site is not reachable and the customs
site rejects requests, so the series cannot be extended from the primary
publisher here.

## Household incidence

Computing how much TIC a household pays requires, for each product, the
quantity consumed. The package models tax bases (income, payroll, property,
turnover), not household consumption: a household simulation cannot say how
many hectolitres of beer or packs of cigarettes it bought. Incidence would
need a consumption survey (for example the HCP household consumption survey)
with product quantities, plus assumptions on pass-through. The rates encoded
here are the tax side; the quantity side is out of scope, which is why this
topic is `partial` in the coverage matrix.
