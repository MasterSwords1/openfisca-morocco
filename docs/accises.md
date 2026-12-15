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
| Beer | DH per hectolitre | 1 550 from 2024 |
| Wine | DH per hectolitre | 1 150 from 2024 |
| Ethyl alcohol for spirits | DH per hectolitre of pure alcohol | 25 500 from 2024 |
| Heavy fuel oil | DH per 100 kg | 24.24 from 2025 |
| Coal | DH per 100 kg | 12.48 from 2025 |
| Bitumen | DH per 100 kg | 51 from 2025 |
| Lubricating oils | DH per 100 kg | 234 from 2025 |

The cigarette schedule is the only entry with a full five-year history: the
2022 finance law (BO n° 7049 bis, p. 2617) sets the 2022 rate and prints the
years 2023 to 2026 in the same table. The drinks rates come from the 2024
finance law (BO n° 7259 bis, p. 2926) and the energy rates from the 2025
finance law (BO n° 7362, p. 2976).

A simulation before the first encoded date of an entry raises
`ParameterNotFoundError` instead of applying an unverified rate.

## What is not modelled

**The consolidated TIC table does not exist in an accessible official
document.** The customs administration (`douane.gov.ma`) rejects requests and
the compensation report on `finances.gov.ma` times out. The finance laws
reprint only the lines they change, dotted lines standing for unchanged text,
so rebuilding the whole article 9 from 1977 would require reading every
modifying law. The package therefore encodes only lines read in a law, and
leaves the rest out:

- tobacco classes other than cigarettes (cigars, rolling tobacco, pipe
  tobacco, heated tobacco, e-liquids);
- most drinks rows (sugared water and sodas, cider, denatured alcohol) and the
  sugar-content table (tableau L), whose 2024 columns are hard to read line by
  line;
- most energy products, in particular gasoil and supercarburant, whose current
  quotités are not printed in the finance laws read;
- electrical appliances, tyres and the other product tables.

## Price compensation

Price compensation for butane, sugar and flour is a State transfer to
distributors and producers, not a tax rate. The subsidy amount is published in
the Caisse de Compensation report, which is not reachable from this
environment; the Journal Officiel indexes the butane price orders (arrêté
n° 1242-16 and its amendments), but those fix distribution margins, not the
subsidy. No compensation parameter is therefore encoded: inventing one would
be worse than the gap. When the report becomes reachable, the parameters
should be dated with `effective_to` semantics so that a scheme that ends keeps
its last value for past periods instead of disappearing.

## Household incidence

Computing how much TIC a household pays requires, for each product, the
quantity consumed. The package models tax bases (income, payroll, property,
turnover), not household consumption: a household simulation cannot say how
many hectolitres of beer or packs of cigarettes it bought. Incidence would
need a consumption survey (for example the HCP household consumption survey)
with product quantities, plus assumptions on pass-through. The rates encoded
here are the tax side; the quantity side is out of scope, which is why this
topic is `partial` in the coverage matrix.
