# Web API

`openfisca serve` exposes the model over HTTP. Start it with:

```sh
uv run openfisca serve --country-package openfisca_morocco --bind 0.0.0.0:5000
```

The OpenAPI specification is served at `/spec`, and an interactive Swagger UI
over it at `/docs` (served by `openfisca_morocco.api`, the Explorer
deployment). The endpoints used by the Explorer and by client applications:

| Endpoint | Purpose |
|---|---|
| `GET /spec` | OpenAPI specification. |
| `GET /docs` | Swagger UI, loaded from a pinned CDN build over `/spec`. |
| `GET /parameters` | Every parameter, with its description and href. |
| `GET /parameter/{id}` | One parameter: description, metadata, values or brackets. |
| `GET /variables` | Every variable, with its description and href. |
| `GET /variable/{name}` | One variable: type, entity, formulas, references. |
| `POST /calculate` | Run a simulation from a situation and return the requested variables. |
| `GET /stamp` | The rules behind a result: package version, engine version and law snapshot (see below). |

`POST /calculate` takes a situation: persons and entities, with the variables
you know and `null` for the ones you want back.

```json
{
  "persons": {
    "Salarie": {
      "salaire_brut_global": {"2025": 120000},
      "salaire_brut": {"2025": 120000},
      "impot_sur_le_revenu": {"2025": null}
    }
  },
  "households": {"Menage": {"adults": ["Salarie"]}}
}
```

The response returns `{"persons": {"Salarie": {"impot_sur_le_revenu": {"2025": 7218.7197}}}}` (7218.72 rounded to the centime).

## Reproducing a result

`GET /stamp` identifies the rules behind any result:

```json
{
  "package_version": "0.18.14",
  "openfisca_core_version": "46.1.0",
  "law_snapshot": "945b4132..."
}
```

`law_snapshot` is a SHA-256 over the whole parameter tree (every path, dated
value and scale bracket): any change to a rate, an amount or a date changes it.
Record the stamp with a result, and replay it by installing the same package
version and comparing the snapshot. The endpoint is served by
`openfisca_morocco.api` (the Explorer deployment); `openfisca serve` serves the
standard API without it, and the same stamp can be printed with
`uv run python -m openfisca_morocco.reproducibility`.

The API version is the package version, reported in `GET /spec` as
`info.version`. What counts as a breaking change, and how names are
deprecated, is described in [Versioning](api-versioning.md).

The API is read-only over public legislation and stores no personal data. See
the [performance envelope](../guides/performance.md) before exposing it publicly.
