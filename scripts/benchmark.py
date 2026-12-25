#!/usr/bin/env python3
"""Measure the cost of a simulation on a synthetic population.

Builds ``--households`` households (one adult each) with a log-normal salary
distribution centred on the Moroccan SMIG-to-median range, then times the
simulation build and three representative calculations, and records the peak
memory. The numbers feed ``docs/guides/performance.md`` and the hosted-demo envelope.

Run with the project environment:

    uv run python scripts/benchmark.py --households 10000 --repeat 3
"""

from __future__ import annotations

import argparse
import statistics
import time
import tracemalloc

import numpy as np
from openfisca_core.simulations import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

CALCULATIONS = (
    ("impot_sur_le_revenu", "2025"),
    ("ir_prelevement_source_mensuel", "2025-01"),
    ("salaire_net_a_payer", "2025-01"),
    ("cotisations_sociales_employeur", "2025-01"),
)


def build_situation(households, seed=42):
    rng = np.random.default_rng(seed)
    # Log-normal monthly pay, median 4 500 DH (SMIG 3 422 DH in 2026).
    pay = np.clip(
        rng.lognormal(mean=np.log(4500), sigma=0.55, size=households), 3423, 60_000
    )
    pay = np.round(pay, 2)
    persons = {
        f"p{index}": {
            "salaire_brut_global": {
                f"2025-{month:02d}": value for month in range(1, 13)
            },
            "salaire_brut": {f"2025-{month:02d}": value for month in range(1, 13)},
            "nombre_personnes_a_charge": {"2025": index % 4},
        }
        for index, value in enumerate(pay)
    }
    return {
        "persons": persons,
        "households": {
            f"h{index}": {"adults": [f"p{index}"]} for index in range(households)
        },
    }


def measure(tax_benefit_system, households):
    situation = build_situation(households)

    tracemalloc.start()
    start = time.perf_counter()
    simulation = SimulationBuilder().build_from_dict(tax_benefit_system, situation)
    build = time.perf_counter() - start

    start = time.perf_counter()
    results = {
        name: simulation.calculate(name, period) for name, period in CALCULATIONS
    }
    calculate = time.perf_counter() - start

    _current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    mean_ir = float(np.mean(results["impot_sur_le_revenu"]))
    return build, calculate, peak / 1e6, mean_ir


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--households", type=int, default=10_000)
    parser.add_argument("--repeat", type=int, default=3)
    args = parser.parse_args()
    if args.households < 1 or args.repeat < 1:
        parser.error("--households and --repeat must be positive")

    tax_benefit_system = CountryTaxBenefitSystem()
    runs = [measure(tax_benefit_system, args.households) for _ in range(args.repeat)]

    build = statistics.median(run[0] for run in runs)
    calculate = statistics.median(run[1] for run in runs)
    peak = max(run[2] for run in runs)
    mean_ir = runs[0][3]

    print(f"households:            {args.households}")
    print(f"build (median):        {build:.2f} s")
    print(
        f"calculations (median): {calculate:.2f} s   ({', '.join(name for name, _ in CALCULATIONS)})"
    )
    print(f"peak memory (max):     {peak:.0f} MB")
    print(f"mean annual IR:        {mean_ir:,.2f} DH")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
