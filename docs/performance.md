# Performance and the hosted-demo envelope

Measured with `scripts/benchmark.py` on a development machine (Linux, Python
3.14, one core), median of three runs:

| Households | Build | Four calculations | Peak memory |
|---|---|---|---|
| 1 000 | 1.4 s | 0.01 s | 2 MB |
| 10 000 | 19.6 s | 0.01 s | 21 MB |

The synthetic population is one adult per household with a log-normal monthly
salary (median 4 500 DH, clipped to the SMIG), two children at most. The four
calculations are `impot_sur_le_revenu`, `ir_prelevement_source_mensuel`,
`salaire_net_a_payer` and `cotisations_sociales_employeur`.

Reproduce with:

```sh
uv run python scripts/benchmark.py --households 10000 --repeat 3
```

## Reading the numbers

- The cost is dominated by **building the simulation** (parsing the situation
  into vectors), not by evaluating the formulas: 10 000 households take about
  20 s to build and milliseconds to compute. A request handler should
  therefore keep the tax and benefit system warm and only build the
  simulation for the situation it receives.
- Memory is linear and small (about 2 KB per household): 10 000 households
  fit in 21 MB, so the envelope is set by latency, not memory.
- Numbers vary with the machine and the Python version; re-run the script
  before relying on them.

## Hosted-demo envelope

The temporary demo (Tailscale Funnel or a small container host) is meant for
exploration, not for batch work:

| Limit | Value | Why |
|---|---|---|
| Max households per request | 1 000 | about 1.5 s build, under the 30 s client timeout with margin |
| Max JSON body | 5 MB | 1 000 households (two salary series of 12 months plus a headcount) serialize to about 0.6 MB |
| Concurrent requests | 2 per client | one gunicorn worker set is shared |
| Calculation timeout | 30 s | gunicorn default is 1 200 s; the demo proxy should cut at 30 s |
| Retained data | none | the API is stateless and logs no payload |

These limits are enforced by the reverse proxy (Caddy `request_body max_size`,
rate limiting) or the hosting platform, not by the OpenFisca API itself, which
has no built-in quota. Self-hosted deployments for a school or an
administration should size the gunicorn workers from the table above rather
than inherit the demo limits.

## Uptime check

`.github/workflows/uptime.yml` runs every six hours and fails when the
documented demo URL stops answering 200. It reads the URL from the repository
variable `DEMO_EXPLORER_URL` (and optionally `DEMO_API_URL`), so no hostname is
committed, and it stays silent when the variables are unset.
