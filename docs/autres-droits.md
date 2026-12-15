# Other taxes: stamp duties and insurance contract tax

This page documents two indirect charges that are not income tax:

- **stamp duties** (*droits de timbre*, CGI arts. 249–253), on the `Household`
  entity for **monthly** periods from **January 2026**;
- the **tax on insurance contracts** (*taxe sur les contrats d'assurances*,
  CGI arts. 283–284), on the same entity and periods.

Both are indirect taxes: the stamp duty is a fee attached to a document, the
insurance tax is collected by the insurer on the premium. Neither enters the IR
pipeline.

## Stamp duties

`droit_timbre` is selected by `type_document_timbre`:

| Document | Duty |
|---|---|
| Passport and extensions | 500 DH |
| Driving licence | 300 DH |
| Hunting licence, per year | 300 DH |
| Electronic national ID card | 75 DH |
| Electronic national ID card, child under 12 | 50 DH |
| Periodic vehicle inspection certificate | 50 DH |
| Vehicle registration receipt (`carte grise`) | 50 DH per fiscal horsepower |
| Negotiable commercial paper | 5 DH |
| Receipt for a cash deposit | 1 DH |
| Receipt settled in cash | 0.25 % of `valeur_document_timbre` |
| Screen advertising | 5 % of `valeur_document_timbre` |

The vehicle-registration figure uses `puissance_fiscale_vehicule`. A document
left at `non_renseigne` gives zero.

## Insurance contract tax

`taxe_assurance` is the rate of `branche_assurance` applied to
`prime_assurance`:

| Branch | Rate |
|---|---|
| Ship hulls, river and sea craft liability | 7 % |
| Temporary death insurance for a lender or participatory bank | 10 % |
| All other insurance and reinsurance operations | 14 % |

`assurance_exoneree` removes the tax for the article 283 exemptions (work
accidents, war risks, sickness-maternity cover of self-employed workers,
nuptiality-natality insurance). A branch left at `non_renseigne` gives zero.

## Example

```python
from openfisca_core.simulations import SimulationBuilder
from openfisca_morocco import CountryTaxBenefitSystem

tbs = CountryTaxBenefitSystem()
simulation = SimulationBuilder().build_from_dict(
    tbs,
    {
        "persons": {"Parent": {}},
        "households": {
            "Menage": {
                "adults": ["Parent"],
                "type_document_timbre": {"2026-01": "passeport"},
                "branche_assurance": {"2026-01": "autres"},
                "prime_assurance": {"2026-01": 3000},
            }
        },
    },
)

print(simulation.calculate("droit_timbre", "2026-01"))  # [500.]
print(simulation.calculate("taxe_assurance", "2026-01"))  # [420.]
```

## Limitations

- **Only the 2026 CGI edition is encoded.** Earlier tariffs are not
  reconstructed; a pre-2026 period that supplies an input raises an error
  instead of returning a silent zero.
- **The proportional classes need a declared base.** `valeur_document_timbre`
  is the receipt or advertising amount; the package does not value it.
- **Some article 252 classes are not modelled.** Motor-vehicle first
  registration proportional bands and fixed duties by horsepower, hunting and
  driving permit extensions, deposit receipts and transport documents beyond
  those listed in the table are absent; unknown classes cannot be entered.
- **Insurance exemptions are a boolean.** The conditions of article 283 are
  not derived from the contract data; the caller asserts the exemption.
- **The insurer's declaration and payment mechanics** (monthly electronic
  filing, recovery from the insured) are not modelled.
