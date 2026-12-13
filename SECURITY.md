# Security policy

## Supported versions

| Version | Supported |
|---|---|
| `main` (latest release) | yes |
| older releases | best effort |

The package is pre-1.0: fixes land on `main` and in the next release.

## Reporting a vulnerability

Please do **not** open a public issue for a security problem.

Use GitHub's private reporting: [Security → Report a vulnerability](https://github.com/MasterSwords1/openfisca-morocco/security/advisories/new)
(or the "Report abuse" form if the advisory channel is unavailable). Include:

- what is affected (the model rules, the Web API, the Explorer, the Docker images);
- the steps to reproduce, with the version or commit;
- the impact you see, and any suggested fix.

You can expect an acknowledgement within a few days and a best-effort
assessment. There is no paid bounty. Once a fix ships, the advisory is
published and you are credited unless you ask otherwise.

## Scope

In scope:

- wrong calculations that a caller could be misled by, especially in
  `openfisca_morocco/` and the Explorer patch;
- injection, XSS, SSRF or path traversal in the Explorer or its server;
- leaked secrets or private corpus content in the repository, the package or
  the API;
- vulnerable dependencies in the shipped runtime.

Out of scope:

- the generality of the law model (a missing rule is a feature request, not a
  vulnerability);
- denial of service on the temporary public demo;
- anything requiring access to the server itself.

## Practices

- Dependencies are audited with `pip-audit` in CI, and Dependabot watches the
  uv lockfile, the GitHub Actions and the Docker base images.
- Releases are published with PyPI trusted publishing and carry attestations;
  the release workflow also produces an SBOM.
- The API and the Explorer are read-only over public legislation. No personal
  data is stored; the demo has no authentication and no private data.
