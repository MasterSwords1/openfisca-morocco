# Licence

The package is distributed under
[AGPL-3.0-or-later](https://github.com/MasterSwords1/openfisca-morocco/blob/main/LICENSE),
the same licence as OpenFisca Core, the engine it runs on.

## What it means in practice

You can use, modify and redistribute it freely. If you run a modified version
as a network service, the AGPL requires you to offer the corresponding source
to the users of that service. Using the unmodified package, privately or as a
service, carries no such obligation beyond keeping the licence notices.

## Why this licence

The engine (`openfisca-core` 46.x) is `AGPL-3.0-or-later`, so any deployment
that runs the model through the engine or the Web API already inherits the
network-copyleft obligation. Relicensing this package alone would not remove
it.

## Decision record (2026-12-14, issue #83)

**Decision: keep AGPL-3.0-or-later.** No relicensing is done now.

Alternatives assessed:

| Option | Effect for adopters | Verdict |
|---|---|---|
| Keep AGPL-3.0-or-later | Same obligation as the engine; institutions that accept OpenFisca accept it | Kept |
| Dual licence (AGPL + commercial) | Could give institutions a non-copyleft grant on the rules and parameters, but the engine stays AGPL unless they also have an engine licence | Open; owner decision |
| Relicense to MIT/Apache-2.0 | Would free the parameters, rules and docs for reuse outside the engine, but API deployments stay bound by the engine's AGPL | Not now |

Why not relicense now:

- It would not lift the network obligation for API deployments, because the
  engine is AGPL.
- It needs the consent of every contributor (currently `MasterSwords1` and
  `ayoakouh`), and there is no consent record yet.
- The commercial dual-licence option is a decision for the copyright holder,
  not a technical one.

Adopter profiles (analysis, not a real consultation):

- **Administration, internal deployment**: can use it unmodified under AGPL.
  If it modifies and exposes the service, it must publish the source; some
  procurement policies refuse that. A commercial grant would unblock them.
- **Consultancy**: usually can comply (the client accepts the source offer).
- **NGO**: same as consultancy; the source offer is rarely a problem.

The real consultation of an adopter has not been done; it is the remaining
step before dual licensing could be decided.

## If the decision changes

Relicensing requires, in order: written consent from every contributor, a new
`LICENSE` file and `pyproject.toml` field, and an entry in the CHANGELOG. A
dual licence adds a `COMMERCIAL-LICENSE` note pointing to the copyright
holder, without touching the AGPL grant.
