# Morocco Legislation Explorer

This deployment runs the OpenFisca Morocco Web API and the OpenFisca
Legislation Explorer as two Docker Compose services. The Explorer server loads
entities, parameters, variables and the API specification at startup, then
serves server-rendered pages. The browser also calls the API directly.

## Split-horizon API URLs

`EXPLORER_API_URL` is baked into the client bundle at image build time. Browsers
must be able to reach it; locally it defaults to `http://localhost:5000`, and
public hosting should set it to the public API URL. `SERVER_API_URL` is read by
the Explorer's Node server at runtime for its startup fetches and should use
the Compose service address, normally `http://api:5000`. These URLs serve
different network contexts and must both be set correctly.

## Self-host

Copy `.env.example` to `.env` and adjust the values if needed, then run from the
repository root:

```sh
docker compose -f explorer/docker-compose.yml up --build -d
```

Open <http://localhost:2020> for the Explorer and
<http://localhost:5000/spec> for the API specification
(<http://localhost:5000/docs> for the interactive Swagger UI). To stop the services:

```sh
docker compose -f explorer/docker-compose.yml down
```

The API container installs the package from this checkout. The Explorer image
clones upstream commit `8a93870bd055e3bec2a7dbbe826730b43ec96a4a`, applies
[`patches/legislation-explorer.patch`](patches/legislation-explorer.patch),
and builds with Node 14.

## Public hosting

Use a VPS with Docker Compose and Caddy, or a platform such as Fly or Render
that can run the same two services. Set `EXPLORER_API_URL` to the public API
origin (for example `https://api.example.com`) and keep `SERVER_API_URL` set to
the internal service address (for example `http://api:5000`). Build the
Explorer after changing its build argument. For a VPS, adapt
[`Caddyfile.example`](Caddyfile.example) and direct the two hostnames to ports
2020 and 5000; Caddy can provision TLS once DNS points to that VPS.

The parameter corpus is not copied into this deployment: the API serves the
package's parameter tree. Link curation must prefer the annual SGG gazette,
keep printed Bulletin Officiel pages in titles where known, use a PDF
`#page=N` fragment only for a real PDF page index, use the maintained
[`official-source-allowlist.txt`](official-source-allowlist.txt), and validate
every URL returns HTTP 200 before publication. The full policy is in
[`docs/explorer/explorer-links.md`](../docs/explorer/explorer-links.md).

Verification checklist:

- The homepage lists parameter and variable trees, and browser requests to the
  public API succeed without CORS errors.
- Parameter pages show descriptions, dated values or bracket tables, and a
  historical timeline.
- Parameters with metadata references show the “Références législatives”
  heading and working SGG links.
- Check both scalar and scale parameters, including
  `impot_revenu.bareme`.
- The `/simulate` page preloads a situation example, and calculating it returns
  a result (for `salarie`, `impot_sur_le_revenu` for 2025).
- The API serves `/docs` (Swagger UI) and it loads the specification from
  `/spec`.

### Tailscale Funnel demo

If the host is already on Tailscale, Funnel can publish a temporary HTTPS demo
without a separate domain:

```sh
export EXPLORER_API_URL=https://<host>.<tailnet>.ts.net:10000
docker compose -f explorer/docker-compose.yml build explorer
docker compose -f explorer/docker-compose.yml up -d
tailscale funnel --bg --https 8443 2020
tailscale funnel --bg --https 10000 5000
```

The Explorer is then at `https://<host>.<tailnet>.ts.net:8443` and the API at
`https://<host>.<tailnet>.ts.net:10000/spec`. TLS is provided by Tailscale.
Stop the public demo with:

```sh
tailscale funnel --https=8443 off
tailscale funnel --https=10000 off
docker compose -f explorer/docker-compose.yml down
```

This is a demo on the operator's machine, not a durable production host.
Public DNS records, TLS hostnames and host credentials are still required for
a permanent deployment; this repository does not create or configure those
external resources.

## Container posture

- Both services run as **root inside the container** by default. The API's
  gunicorn control socket is created in the user's runtime directory, and the
  Explorer's `npm start` expects a writable home; switching to a non-root user
  needs a gunicorn `--control-socket` setting and an explicit `HOME`.
- Base images are pinned by tag (`node:14-bullseye`, `node:14-bullseye-slim`,
  `python:3.13-slim`), not by digest. Dependabot watches `/explorer` for base
  image updates.
- No secret is baked into either image. The API is published on
  `0.0.0.0:5000` and the Explorer on `0.0.0.0:2020`; put them behind the Caddy
  reverse proxy (or another TLS terminator) and a firewall on a real host.
- The API serves public legislation only and keeps no personal data.
- The Explorer runs the upstream Node 14 app, which is end-of-life. That is a
  property of the pinned upstream commit, not of this deployment; isolate it
  behind the proxy and do not expose it to untrusted write access.
