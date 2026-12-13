# Roadmap

**Current release:** 0.18.0 — 160 parameters, 175 variables, IR, IS, TVA,
CNSS/AMO contributions, the Code du travail, registration duties, direct
social assistance, two reforms, per-domain documentation and a self-hosted
Legislation Explorer.

The roadmap is tracked with **GitHub milestones**. Each phase is a milestone;
each unit of work is an issue with acceptance criteria. A phase closes when its
issues are closed, not when a date passes.

## Principles

- **Official sources only.** Every parameter cites an official publisher
  (SGG gazette, ANSS, CNSS, emploi, DGI); no private corpus link reaches the
  public package or the API.
- **Date every value.** A rate without an effective date is not a model.
- **Tests are the contract.** A behaviour without a test is a claim, not a
  feature.
- **Small, reviewable changes.** One behaviour per pull request.

## Milestones

### v0.19 — Release & hardening

Make the package installable and keep it installable.

| Issue | Work |
|---|---|
| #62 | Publish 0.18.0 to PyPI via trusted publishing |
| #63 | Bound `openfisca-core` and test min/max in CI |
| #72 | Document parameters in the YAML (`documentation`/`notes`) |
| #64 | Add a parameter schema test |
| #73 | Add tutorial notebooks for simulation, reforms and the API |
| #65 | Anchor the model on public real-world cases |
| #77 | Complete printed-page provenance for the SGG references |
| #78 | Add a security and supply-chain baseline |

### v0.20 — Benefits & Explorer

Close the two cheapest citizen-facing gaps, finish the Explorer navigation and
the contributor documentation.

| Issue | Work |
|---|---|
| #66 | Model the unemployment benefit (IPE) |
| #67 | Model inheritance and donation duties |
| #68 | Group Explorer variables by domain |
| #69 | Add a French contributor guide and keep the roadmap current |
| #90 | Complete the payroll perimeter: overtime, allowances, benefits in kind |
| #79 | Publish the coverage matrix and gap register |
| #80 | Keep the model current with the finance law |
| #81 | Publish a documentation site |
| #82 | Audit the Explorer for WCAG 2.1 AA and decide on Arabic/RTL |
| #83 | Decide the licence for institutional adoption |

### v0.21 — Pension & local taxes

The two heaviest remaining domains; both need source-backed parameter datasets
before implementation.

| Issue | Work |
|---|---|
| #70 | Model CNSS and RCAR retirement pensions |
| #71 | Model local taxes: national framework and commune rate gap |
| #91 | Model social contributions for the self-employed |
| #92 | Model the taxation of pensions |
| #93 | Model the taxe sur les terrains urbains non bâtis |
| #84 | Add a reproducible-result stamp (package, API, law snapshot) |
| #85 | Define the API versioning and deprecation policy |
| #86 | Benchmark performance and define the hosted-demo envelope |

### v1.0 — Complete & usable

| Issue | Work |
|---|---|
| #74 | Model excise duties and price-compensation rates |
| #75 | Assess survey-based microsimulation (CEQ-style) |
| #94 | Model stamp duties and insurance premium tax |
| #95 | Assess agricultural income and the agricultural exemption |
| #87 | Commission an independent legal validation report |
| #88 | Add the governance pack: code of conduct, templates, cadence, citation |
| #12 | Release v1.0.0: public repo, PyPI, tag |
| #13 | List the package in OpenFisca community channels |

## Definition of done (v1.0)

Feature coverage is only one axis. `v1.0` is done when all four are satisfied.

| Axis | Criteria | Issues |
|---|---|---|
| **Coverage and currency** | Instrument-level matrix published; every major tax/benefit modeled or excluded with a reason; annual LF runbook exercised; staleness check in CI; the main citizen personas (salaried, self-employed, retiree, unemployed) produce a net-income answer or an explicit "not modeled" | #79, #80, #66, #67, #70, #71, #74, #90, #91, #92, #93 |
| **Trust** | Independent legal validation report published and triaged; results reproducible from their stamp; public fixtures | #87, #84, #65 |
| **Engineering and operations** | Documentation site; versioned API with deprecation policy; security baseline and SBOM; AA accessibility; performance envelope | #81, #85, #78, #82, #86 |
| **Governance** | Code of conduct, templates, release cadence, citation with DOI, licence decision | #88, #83 |

Print-page provenance (#77) and the community listing (#13) remain release
quality gates, not optional polish.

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
| **Subsidized products and administered prices** | Tunisia models `energie` and `produits_subventionnes` (bread, flour, sugar, oil, milk) | butane, sugar, flour, fuel; #74 already covers the compensation amounts | Candidate: expand #74 rather than open a new domain |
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
- **Individual survey microdata.** Requires a data-partner agreement and a
  licence; #75 assesses feasibility before any implementation.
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
