# Legislation Explorer

The Explorer is the OpenFisca parameters website, patched for Morocco: it lists
every parameter grouped by directory, every variable grouped by domain, and
shows for each parameter its values, its historical timeline and its
legislative references with links to the official gazette.

No public demo is hosted at the moment; run it locally with the command
below. A permanent public deployment needs a domain, a TLS certificate and
host credentials, as described in the Explorer README.

## Self-host

```sh
docker compose -f explorer/docker-compose.yml up --build -d
```

Then open <http://localhost:2020> for the Explorer and
<http://localhost:5000/spec> for the API. Stop it with:

```sh
docker compose -f explorer/docker-compose.yml down
```

## Split-horizon API URLs

Two URLs are needed because they serve different network contexts:

| Variable | Used by | Value |
|---|---|---|
| `API_URL` / `EXPLORER_API_URL` | the browser bundle, baked at build time | the URL a browser can reach |
| `SERVER_API_URL` | the Explorer's Node server | the internal address, e.g. `http://api:5000` |

## Public hosting

The [`explorer/README.md`](https://github.com/MasterSwords1/openfisca-morocco/blob/main/explorer/README.md)
covers a VPS with Docker Compose and Caddy (TLS), or Fly/Render with the same
two services, and a Tailscale Funnel demo. A permanent deployment needs a
domain, a TLS certificate and host credentials, which this repository does not
provide.

## Reference links

The link policy (official hosts only, annual law first, printed pages) is in
[Reference links](explorer-links.md).
