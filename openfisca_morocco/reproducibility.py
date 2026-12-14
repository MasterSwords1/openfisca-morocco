"""Identify the exact rules behind a result.

A number computed today and the same number computed next year may differ
because the package, the engine or the law changed. ``result_stamp`` names the
three:

- ``package_version``: the openfisca-morocco version;
- ``openfisca_core_version``: the engine version;
- ``law_snapshot``: a SHA-256 over the whole parameter tree (every parameter
  path, every dated value, every scale bracket), so any change to a rate, an
  amount or a date changes it.

The stamp is served by the Web API at ``/stamp`` when the app is run through
``openfisca_morocco.api`` (see ``explorer/docker-compose.yml``), and can be
printed with::

    uv run python -m openfisca_morocco.reproducibility

To replay a result: install the recorded package version, read the snapshot
from this module, and compare with the one you get.
"""

import hashlib
import json
from importlib.metadata import version

from openfisca_core.parameters import ParameterNode, ParameterScale

from openfisca_morocco import CountryTaxBenefitSystem


def _dated_values(values_list):
    return {item.instant_str: item.value for item in values_list}


def _parameter_record(parameter):
    if isinstance(parameter, ParameterScale):
        return {
            "kind": "scale",
            "brackets": [
                {
                    "amount": _dated_values(bracket.amount.values_list)
                    if "amount" in bracket.children
                    else {},
                    "rate": _dated_values(bracket.rate.values_list)
                    if "rate" in bracket.children
                    else {},
                    "threshold": _dated_values(bracket.threshold.values_list),
                }
                for bracket in parameter.brackets
            ],
        }
    return {"kind": "parameter", "values": _dated_values(parameter.values_list)}


def law_snapshot(tax_benefit_system=None):
    """Canonical digest of the parameter tree of the installed package."""
    tax_benefit_system = tax_benefit_system or CountryTaxBenefitSystem()
    tree = tax_benefit_system.parameters
    records = {}
    for parameter in tree.get_descendants():
        if isinstance(parameter, (ParameterNode,)):
            continue
        records[parameter.name] = _parameter_record(parameter)
    canonical = json.dumps(
        records, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def result_stamp(tax_benefit_system=None):
    return {
        "package_version": version("openfisca-morocco"),
        "openfisca_core_version": version("openfisca-core"),
        "law_snapshot": law_snapshot(tax_benefit_system),
    }


if __name__ == "__main__":
    print(json.dumps(result_stamp(), indent=2, ensure_ascii=False))
