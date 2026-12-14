# Web API

`openfisca serve` exposes the model over HTTP. Start it with:

```sh
uv run openfisca serve --country-package openfisca_morocco --bind 0.0.0.0:5000
```

The OpenAPI specification is served at `/spec` (also
[online](https://masterswords.tail7630b6.ts.net:10000/spec)). The endpoints used by the
Explorer and by client applications:

| Endpoint | Purpose |
|---|---|
| `GET /spec` | OpenAPI specification. |
| `GET /parameters` | Every parameter, with its description and href. |
| `GET /parameter/{id}` | One parameter: description, metadata, values or brackets. |
| `GET /variables` | Every variable, with its description and href. |
| `GET /variable/{name}` | One variable: type, entity, formulas, references. |
| `POST /calculate` | Run a simulation from a situation and return the requested variables. |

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

The API version is the package version, reported in `GET /spec` as
`info.version`. What counts as a breaking change, and how names are
deprecated, is described in [Versioning](api-versioning.md).

The API is read-only over public legislation and stores no personal data. See
the [performance envelope](performance.md) before exposing it publicly.
