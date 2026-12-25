"""Prototype: inventory the public ENCDM microdata and map it to model inputs.

The ENCDM 2013/2014 files are distributed by HCP as SPSS SAV files. They are
anonymised broad-diffusion microdata: do not commit them. This script reads
them from a local directory, records their SHA-256, inventories their
variables and emits the mapping table between survey variables and the
model's inputs.

Run the full prototype (the SAV files are in ``--data-dir``)::

    uv run --with pyreadstat --with pandas python scripts/encdm_prototype.py \\
        --data-dir /path/to/encdm --mapping-out /tmp/encdm-mapping.tsv

Run the self-check (no data, no optional dependency)::

    python scripts/encdm_prototype.py --self-check

Sources (retrieved 2026-12-16):

- household file: https://www.hcp.ma/file/231078/
- individual file: https://www.hcp.ma/file/231079/
- metadata note: https://www.hcp.ma/file/231076/
- data dictionary: https://catalog.ihsn.org/catalog/8571

See ``docs/project/encdm-prototype.md`` for the survey year, the inventory and the
documented gaps.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

# Recorded on the files downloaded 2026-12-16. A different hash means a
# different distribution, so the inventory and the mapping must be re-checked.
SOURCES = {
    "menage.sav": {
        "url": "https://www.hcp.ma/file/231078/",
        "sha256": "6a3d6bbbde529254baa09a8a6171ea32c05aed1ca7e9568a3056eb69b8987dca",
        "size": 33_254_643,
        "label": "Ménage ENCDM 2014 en format SAV",
    },
    "individus.sav": {
        "url": "https://www.hcp.ma/file/231079/",
        "sha256": "b0706767fafd2c077382258f9173653f88e8d8124f64925f654120c5894a64f3",
        "size": 2_400_522,
        "label": "Individus ENCDM 2014 en format SAV",
    },
    "encdm_metadata.xlsx": {
        "url": "https://www.hcp.ma/file/231076/",
        "sha256": "765caa42a29e840be57d541a1aafafa676d3fa7049392af919694789b3243650",
        "size": 147_148,
        "label": "Note technique (métadonnées) sur l'ENCDM 2014",
    },
}

# Inputs of the current model (openfisca_morocco/variables/), by entity.
MODEL_INPUTS = {
    "birth": ("Person", "ETERNITY"),
    "salaire_brut_global": ("Person", "MONTH"),
    "elements_exoneres": ("Person", "MONTH"),
    "cotisations_sociales_obligatoires": ("Person", "YEAR"),
    "nombre_personnes_a_charge": ("Person", "YEAR"),
    "revenus_fonciers_bruts": ("Person", "YEAR"),
    "chiffre_affaires_taux_normal": ("Company", "MONTH"),
    "chiffre_affaires_taux_reduit_10": ("Company", "MONTH"),
    "chiffre_affaires_taux_reduit_14": ("Company", "MONTH"),
    "chiffre_affaires_taux_reduit_7": ("Company", "MONTH"),
}

MAPPINGS = ("direct", "derived", "proxy", "not available")

# One row per model input. ``survey_file``/``variable_number``/``variable_name``
# are empty when the inventory has no matching variable; ``question`` quotes the
# distributed metadata description. ``variable_number`` is the IHSN
# data-dictionary identifier (V1-V808 across both files), not the SAV column
# position: the dictionary order differs from the file order (e.g.
# Taille_agregée is V23 but the 7th SAV column).
MAPPING = [
    {
        "id": "M1",
        "model_input": "birth",
        "survey_file": "individus.sav",
        "variable_number": "V7",
        "variable_name": "Age",
        "variable_label": "Age",
        "question": "Âge révolu (ou âge au dernier anniversaire) de la personne.",
        "mapping": "derived",
        "notes": "No birth date is distributed: only age at interview. "
        "Fieldwork ran 2013-07-01 to 2014-06-30 (IHSN DDI), so "
        "year of birth = 2014 - age is off by up to two years "
        "(interview date plus birthday rounding).",
    },
    {
        "id": "M2",
        "model_input": "nombre_personnes_a_charge",
        "survey_file": "menage.sav",
        "variable_number": "V23",
        "variable_name": "Taille_agregée",
        "variable_label": "Taille du ménage",
        "question": "Taille agrégée du ménage.",
        "mapping": "derived",
        "notes": "Household size is not the fiscal count of dependents "
        "(spouse and children under CGI article 74). A derivation needs "
        "individus.sav V9 Liendeparenté, V7 Age, V11 Niveau_scolaire_agreg "
        "and V13 Type_activité_dominante; the age limits and student status "
        "are only partly observable.",
    },
    {
        "id": "M3",
        "model_input": "salaire_brut_global",
        "survey_file": "",
        "variable_number": "",
        "variable_name": "",
        "variable_label": "",
        "question": "",
        "mapping": "not available",
        "notes": "No earnings variable: individus.sav V1-V16 are "
        "demographics, education, activity, profession, sector and "
        "professional status only; menage.sav has no income variable. "
        "The activity variables (V13-V16) carry no amount.",
    },
    {
        "id": "M4",
        "model_input": "cotisations_sociales_obligatoires",
        "survey_file": "",
        "variable_number": "",
        "variable_name": "",
        "variable_label": "",
        "question": "",
        "mapping": "not available",
        "notes": "No CNSS/AMO/retirement contribution variable. "
        "DAM_G871 (health insurance) and DAM_G923 (union, party or NGO "
        "dues) are household expenditures, not social contributions.",
    },
    {
        "id": "M5",
        "model_input": "revenus_fonciers_bruts",
        "survey_file": "",
        "variable_number": "",
        "variable_name": "",
        "variable_label": "",
        "question": "",
        "mapping": "not available",
        "notes": "DAM_G311 is rent paid by the household for its main "
        "residence, not rent received. No landlord income variable.",
    },
    {
        "id": "M6",
        "model_input": "elements_exoneres",
        "survey_file": "",
        "variable_number": "",
        "variable_name": "",
        "variable_label": "",
        "question": "",
        "mapping": "not available",
        "notes": "No itemised exempt remuneration: without gross earnings "
        "there is nothing to split into exempt and taxable elements.",
    },
    {
        "id": "M7",
        "model_input": "chiffre_affaires_taux_normal",
        "survey_file": "menage.sav",
        "variable_number": "V43",
        "variable_name": "DAM",
        "variable_label": "Dépense annuelle par ménage (en DH)",
        "question": "Dépense annuelle consacrée par le ménage à "
        "l'acquisition de biens et services de la nomenclature ENCDM.",
        "mapping": "not available",
        "notes": "No VAT rate per item: the 375 DAM_G* sub-groups follow "
        "the NABS 2014 nomenclature, not the CGI articles 91, 92 and 99. "
        "The model's TVA variables are Company declaration inputs; a "
        "household-incidence use needs a separate NABS -> rate crosswalk "
        "and is outside the current TVA model.",
    },
    {
        "id": "M8",
        "model_input": "chiffre_affaires_taux_reduit_10",
        "survey_file": "menage.sav",
        "variable_number": "V43",
        "variable_name": "DAM",
        "variable_label": "Dépense annuelle par ménage (en DH)",
        "question": "Dépense annuelle consacrée par le ménage à "
        "l'acquisition de biens et services de la nomenclature ENCDM.",
        "mapping": "not available",
        "notes": "Same gap as M7: no rate category is distributed.",
    },
    {
        "id": "M9",
        "model_input": "chiffre_affaires_taux_reduit_14",
        "survey_file": "menage.sav",
        "variable_number": "V43",
        "variable_name": "DAM",
        "variable_label": "Dépense annuelle par ménage (en DH)",
        "question": "Dépense annuelle consacrée par le ménage à "
        "l'acquisition de biens et services de la nomenclature ENCDM.",
        "mapping": "not available",
        "notes": "Same gap as M7: no rate category is distributed.",
    },
    {
        "id": "M10",
        "model_input": "chiffre_affaires_taux_reduit_7",
        "survey_file": "menage.sav",
        "variable_number": "V43",
        "variable_name": "DAM",
        "variable_label": "Dépense annuelle par ménage (en DH)",
        "question": "Dépense annuelle consacrée par le ménage à "
        "l'acquisition de biens et services de la nomenclature ENCDM.",
        "mapping": "not available",
        "notes": "Same gap as M7: no rate category is distributed.",
    },
]

MAPPING_FIELDS = (
    "id",
    "model_input",
    "survey_file",
    "variable_number",
    "variable_name",
    "variable_label",
    "question",
    "mapping",
    "notes",
)


def validate_mapping(inventory=None):
    """Check the mapping table; raise ValueError on the first defect.

    ``inventory`` maps a survey file name to its variable names; when given,
    every cited variable must exist in that file.
    """
    seen = set()
    for row in MAPPING:
        for field in MAPPING_FIELDS:
            if field not in row:
                raise ValueError(f"{row.get('id')}: missing field {field}")
        if row["id"] in seen:
            raise ValueError(f"duplicate mapping id {row['id']}")
        seen.add(row["id"])
        if row["model_input"] not in MODEL_INPUTS:
            raise ValueError(f"{row['id']}: unknown model input {row['model_input']}")
        if row["mapping"] not in MAPPINGS:
            raise ValueError(f"{row['id']}: unknown mapping kind {row['mapping']}")
        cited = [row["survey_file"], row["variable_number"], row["variable_name"]]
        if row["mapping"] == "not available" and not any(cited):
            continue
        if not all(cited):
            raise ValueError(
                f"{row['id']}: cite file, number and name, or none of them"
            )
        if inventory is not None and row["variable_name"] not in inventory.get(
            row["survey_file"], ()
        ):
            raise ValueError(
                f"{row['id']}: {row['variable_name']} not in {row['survey_file']}"
            )
    if len({row["model_input"] for row in MAPPING}) != len(MAPPING):
        raise ValueError("each model input must have exactly one mapping row")
    return True


def self_check():
    """Run the validation on a synthetic inventory, and on a broken one."""
    inventory = {}
    for row in MAPPING:
        if row["survey_file"]:
            inventory.setdefault(row["survey_file"], set()).add(row["variable_name"])
    validate_mapping(inventory)
    try:
        validate_mapping({"menage.sav": set()})
    except ValueError:
        pass
    else:
        raise AssertionError("validation accepted a missing variable")
    print("self-check OK")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def check_sources(data_dir):
    for name, source in SOURCES.items():
        path = data_dir / name
        if not path.exists():
            print(f"missing {name} (expected from {source['url']})")
            continue
        digest = sha256(path)
        status = "OK" if digest == source["sha256"] else "MISMATCH"
        print(f"{status} {name} sha256={digest}")


def read_metadata(data_dir):
    """Return ({file: variable names}, {file: metadata}) with pyreadstat."""
    import pyreadstat

    inventory, metadata = {}, {}
    for name in ("menage.sav", "individus.sav"):
        path = data_dir / name
        if not path.exists():
            raise SystemExit(
                f"{path} not found: download it from {SOURCES[name]['url']}"
            )
        _, meta = pyreadstat.read_sav(str(path), metadataonly=True)
        inventory[name] = list(meta.column_names)
        metadata[name] = meta
    return inventory, metadata


def summarize(data_dir, inventory):
    """Weighted counts and consumption totals from the SAV files."""
    import numpy
    import pyreadstat

    household_columns = [
        "coef_ménage",
        "coef_indiv",
        "Taille_agregée",
        "DAM",
        "DAP",
    ] + [
        f"DAM_G{group}"
        for group in range(1, 10)
        if f"DAM_G{group}" in inventory["menage.sav"]
    ]
    menage, _ = pyreadstat.read_sav(
        str(data_dir / "menage.sav"), usecols=household_columns
    )
    individus, _ = pyreadstat.read_sav(
        str(data_dir / "individus.sav"), usecols=["Coef_individu", "Age"]
    )
    households = menage["coef_ménage"].sum()
    persons = individus["Coef_individu"].sum()
    print(f"households: {len(menage)} rows, weighted {households:,.0f}")
    print(f"persons: {len(individus)} rows, weighted {persons:,.0f}")
    weighted_size = (
        menage["Taille_agregée"] * menage["coef_ménage"]
    ).sum() / households
    print(f"mean household size: {weighted_size:.2f}")
    aged_15 = numpy.average(individus["Age"] >= 15, weights=individus["Coef_individu"])
    print(f"share of persons aged 15+: {aged_15:.1%}")
    # Household amounts use the household weight and per-person amounts the
    # individual weight. This pairing reproduces the HCP published 2014
    # averages (76 317 DH per household and 15 876 DH per person) exactly;
    # see docs/project/encdm-prototype.md for the metadata note's different wording.
    dam_mean = numpy.average(menage["DAM"], weights=menage["coef_ménage"])
    dap_mean = numpy.average(menage["DAP"], weights=menage["coef_indiv"])
    print(f"DAM mean (coef_ménage): {dam_mean:,.0f} DH")
    print(f"DAP mean (coef_indiv): {dap_mean:,.0f} DH")
    total = numpy.sum(menage["DAM"].to_numpy() * menage["coef_ménage"].to_numpy())
    print(f"annual consumption expenditure: {total / 1e9:,.1f} billion DH")
    groups = [column for column in household_columns if column.startswith("DAM_G")]
    weighted = {
        column: numpy.sum(menage[column].to_numpy() * menage["coef_ménage"].to_numpy())
        for column in groups
    }
    group_total = sum(weighted.values()) or 1
    for column in groups:
        print(f"  {column}: {weighted[column] / group_total:5.1%}")


def write_mapping(path):
    lines = ["\t".join(MAPPING_FIELDS)]
    for row in MAPPING:
        values = [
            str(row[field]).replace("\t", " ").replace("\n", " ")
            for field in MAPPING_FIELDS
        ]
        lines.append("\t".join(values))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {path}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data-dir", type=Path, help="directory holding the SAV files")
    parser.add_argument(
        "--mapping-out", type=Path, help="write the mapping table as TSV"
    )
    parser.add_argument(
        "--self-check", action="store_true", help="validate the mapping table"
    )
    args = parser.parse_args(argv)

    if args.self_check:
        self_check()
        return 0
    if not args.data_dir:
        parser.error("--data-dir is required (or use --self-check)")

    check_sources(args.data_dir)
    inventory, metadata = read_metadata(args.data_dir)
    for name, variables in inventory.items():
        print(f"{name}: {metadata[name].number_rows} rows, {len(variables)} variables")
    validate_mapping(inventory)
    print("mapping: every cited survey variable exists in the inventory")
    summarize(args.data_dir, inventory)
    if args.mapping_out:
        write_mapping(args.mapping_out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
