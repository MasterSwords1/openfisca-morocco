# Roadmap

**Current release:** 0.20.1 on [PyPI](https://pypi.org/project/openfisca-morocco/)
(checked 2026-12-23); `main` is ahead, with its version in
[`pyproject.toml`](pyproject.toml). The package models IR, IS, TVA, CNSS/AMO
contributions, family allowances, direct social assistance, unemployment
benefit, the Code du travail, registration duties, local taxes and pensions,
and ships two reforms, per-domain documentation and a self-hosted Legislation
Explorer.

The roadmap is tracked with **GitHub milestones**. Each phase is a milestone;
each unit of work is an issue with acceptance criteria. A phase closes when its
issues are closed, not when a date passes.

## Principles

- **Official sources only.** Every parameter cites an official publisher
  (SGG gazette, including the Legimaroc full-text BO search for finding issues
  and pages, ANSS, CNSS, emploi, DGI); no private corpus link reaches the
  public package or the API.
- **Date every value.** A rate without an effective date is not a model.
- **Tests are the contract.** A behaviour without a test is a claim, not a
  feature.
- **Small, reviewable changes.** One behaviour per pull request.

## Milestones

Snapshot of 2026-12-23, reconciled with the tracker (originally in
[#149](https://github.com/MasterSwords1/openfisca-morocco/issues/149), refreshed
after [#180](https://github.com/MasterSwords1/openfisca-morocco/pull/180)). The live
view is the
[milestone page](https://github.com/MasterSwords1/openfisca-morocco/milestones);
only open work is listed here.

### v1.0 — Complete & usable (open)

| Issue | Work | State |
|---|---|---|
| #87 | Commission an independent legal validation report | Blocked: needs an external tax lawyer or chartered accountant |
| #12 | Release v1.0.0: public repo, PyPI, tag | On hold |
| #13 | List the package in OpenFisca community channels | Blocked on the release |

### Unassigned

| Issue | Work |
|---|---|
| #151 | Create `openfisca-morocco-data` when survey fixtures or calibration targets exist |
| #173 | Review Arabic labels (`label_ar`) for the parameter explorer (human review, alongside PR #172) |
| #174 | Standardize parameter and variable directory tree (`prélèvements / prestations / revenus / marché du travail`), blocked only on PR #172 |

### Completed milestones

v0.19 (Release & hardening), v0.20 (Benefits & Explorer) and v0.21 (Pension &
local taxes) have no open issue left: every issue in their tables is closed and
merged. The earlier tables of this page (#62–#95) are retired; the
[milestone page](https://github.com/MasterSwords1/openfisca-morocco/milestones)
keeps the record.

## Definition of done (v1.0)

Feature coverage is only one axis. `v1.0` is done when all four are satisfied.

| Axis | Criteria | Remaining |
|---|---|---|
| **Coverage and currency** | Instrument-level matrix published; every major tax/benefit modeled or excluded with a reason; annual LF runbook exercised; staleness check in CI; the main citizen personas (salaried, self-employed, retiree, unemployed) produce a net-income answer or an explicit "not modeled" | no open issue |
| **Trust** | Independent legal validation report published and triaged; results reproducible from their stamp; public fixtures | #87 |
| **Engineering and operations** | Documentation site; versioned API with deprecation policy; security baseline and SBOM; AA accessibility; performance envelope | no open issue |
| **Governance** | Code of conduct, templates, release cadence, citation with DOI, licence decision | #12, #13 |

The community listing (#13) remains a release quality gate, not optional
polish.

## Candidate domains from peer packages

Not committed to a milestone. Each row names the peer evidence and the decision
needed before it becomes an issue; the
[coverage matrix](https://github.com/MasterSwords1/openfisca-morocco/blob/main/docs/coverage-matrix.md)
is where a candidate becomes planned or excluded.

| Domain | Peer evidence | What a Morocco model would cover | Verdict |
|---|---|---|---|
| **AMO reimbursement, bounded** | No peer models full reimbursement: Tunisia's `sante` is a hospital-tariff stub with no reimbursement logic; France models only targeted health aids | user-supplied cost of a few acts, reimbursement rate, annual ceiling, reste à charge | Candidate: a bounded calculator, not a care basket |
| **CNSS short-term benefits** | Contributions are modeled here, benefits are not; France models daily allowances | sickness and maternity daily allowances, death grant, conditions and ceilings | Candidate: feasible once the data is sourced |
| **Work accidents (AT/MP)** | Tunisia models the contribution (`cotisations_forfaitaires_accidents_travail`); the Moroccan payroll model has no AT/MP line | employer contribution by risk class, then benefit rules | Candidate: contribution first |
| **Subsidized products and administered prices** | Tunisia models `energie` and `produits_subventionnes` (bread, flour, sugar, oil, milk) | butane, sugar, flour, fuel; the excise model already covers the compensation amounts | Candidate: expand the excise scope rather than open a new domain |
| **Stock exchange tax and small indirect taxes** | France models capital taxation; Morocco has a stock exchange tax, taxe de séjour and taxe sur les débits de boissons, none modeled | rates, base, exemptions | Candidate: small and self-contained |
| **Public-sector pay** | Tunisia has `fonction_publique` | pay scales, indemnities, CMR | Candidate: assessment only, low priority |

**Customs is not a candidate.** No active OpenFisca country package models it:
`openfisca-douanes` is a 2016 prototype, last pushed in 2016 and still described
as "en développement". Customs is a separate domain (tariff nomenclature,
origin, procedures) and belongs in a trade tool, not a household model.

## Not planned

- **Full care-basket health reimbursement.** Modelling reimbursement needs the
  acts, tariffs and consumption patterns; the bounded AMO calculator above is
  the defensible subset.
- **Individual survey microdata in this package.** No survey data is shipped:
  #146 prototyped the public ENCDM files (mapping only) and #147 refreshed the
  assessment. Redistribution needs written HCP confirmation and a data-partner
  agreement; #151 tracks a separate data repository if calibration targets or
  fixtures ever exist.
- **Informal-sector income.** No assessable base; a proxy would be a guess.

## How work is tracked

| Label | Meaning |
|---|---|
| `release` | Publishing, tags, packaging |
| `engineering` | Tooling, CI, tests, refactors |
| `documentation` | Guides, notebooks, reference pages |
| `legislation` | New rules and parameters from official sources |
| `enhancement` | Explorer and user-facing improvements |
| `security` | Dependencies, supply chain, vulnerabilities |
| `accessibility` | WCAG, keyboard, screen readers, language |
| `governance` | Licensing, community process, citation |
| `stretch` | Worth doing, not committed to a phase |

An issue is done when its acceptance boxes are checked, `make test` passes and
the change is merged. A milestone is done when all of its issues are closed.

## Releasing

See [`docs/releasing.md`](docs/releasing.md) for the trusted-publishing setup,
the dispatch command and the verification steps.
