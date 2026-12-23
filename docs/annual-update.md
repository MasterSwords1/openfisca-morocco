# Keeping the model current with the finance law

The income tax, corporate tax, VAT, registration duties and the social
parameters change with the annual finance law (*loi de finances*, LF) and its
implementing decrees. This page is the procedure to bring the model up to date,
and the record that it was followed.

## Where the vintage is recorded

`openfisca_morocco/data/parameter_vintage.json`:

```json
{
 "latest_finance_law": "2026-01-01",
 "latest_finance_law_source": "Loi de finances n° 50-25 pour 2026, BO n° 7465 bis, en vigueur le 1er janvier 2026",
 "verified": {"impot_revenu/bareme.yaml": "2026-12-13", "...": "..."}
}
```

`test_parameter_vintage.py` fails when a parameter file is missing from the
manifest, or when its verification date is older than `latest_finance_law`.

## Sources to watch

| Source | What it publishes | Where |
|---|---|---|
| Bulletin Officiel (SGG) | the finance law, the decrees, the *bis* editions | <https://www.sgg.gov.ma/BulletinOfficiel.aspx> |
| Legimaroc (SGG full-text search) | official BO summaries and OCR search across the BO editions, with links to the official PDFs | <https://sgg.gov.ma/legimaroc/> |
| Direction Générale des Impôts | the consolidated CGI and the practical notes | <https://www.tax.gov.ma> |
| CNSS | contribution rates, ceilings, benefit amounts | <https://www.cnss.ma> |
| ANSS | direct social assistance amounts and eligibility | <https://www.anss.gov.ma> |
| Ministère de l'Économie et des Finances | the finance law texts and explanatory notes | <https://www.finances.gov.ma> |
| Emploi | SMIG decrees | <https://www.emploi.gov.ma> |

## Procedure when a new finance law is published

1. **Read the main tax provisions** of the LF (DGI note de synthèse + the BO
   text) and list every article that touches a modelled parameter: IR scale,
   family deduction, professional expenses, IS rates, VAT rates and lists,
   registration duties, CNSS/AMO rates and ceilings, social assistance
   amounts, SMIG. Legimaroc can locate the issue, article and page; its OCR
   page text is only a finding aid and the published BO PDF controls, so verify
   each value on the official PDF page and record the reading mode when it is
   ambiguous.
2. **Update the parameters** file by file. Each value keeps its effective date
   and cites the LF article and the BO page (prefer the direct official PDF
   URL); never overwrite the history.
3. **Add or update a YAML test** in `openfisca_morocco/tests/` for each
   changed amount, with a situation that reaches the branch.
4. **Run the suites** (`make test`, `pytest -q`) and the Explorer build if a
   parameter tree changed shape.
5. **Set `latest_finance_law`** to the LF's effective date (1 January) with its
   source, and set every reviewed file's date to today in
   `parameter_vintage.json`.
6. **Update the CHANGELOG** with the impacted periods and areas, and bump the
   version (see `docs/releasing.md`).
7. Files you could not check keep their old date: the test will list them as
   stale until someone reviews them.

## Record of the exercise

The runbook was followed on 2026-12-13 against LF 2026 (BO n° 7465 bis), the
latest finance law modelled:

- Each of the 20 parameter files was read against its recorded references; the
  values are dated and every file cites at least one official source.
- What the review surfaced, and its state:
  - 158 of 159 SGG references had no printed *Bulletin Officiel* folio in
    their title (#77, resolved: 144 now carry a checked folio, the 15 others
    state why in one line). The links were correct; the printed page was
    missing from the title.
  - The packaged TVA catalogs had drifted from the corpus (#105, fixed).
  - Several references pointed at the generic `BulletinOfficiel.aspx`
    index rather than a specific issue (#177, #179, resolved in #180 via
    Legimaroc: all parameter references now point to direct SGG BO PDFs).
- OpenFisca and pytest suites pass with the corpus (see the CI matrix).
