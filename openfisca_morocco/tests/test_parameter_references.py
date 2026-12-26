import re
from pathlib import Path
from urllib.parse import urlparse

import yaml

from openfisca_morocco import CountryTaxBenefitSystem

PARAMETERS = Path(__file__).parents[1] / "parameters"
ALLOWED_PARAMETER_HOSTS = {
    "www.sgg.gov.ma",
    "sgg.gov.ma",
    "www.courdescomptes.ma",
    "www.anss.gov.ma",
    "www.cnss.ma",
    "www.rcar.ma",
    "www.emploi.gov.ma",
    "data.gov.ma",
    "web.archive.org",
}
# Variables may cite the competent public authority when no gazette URL is
# encoded, but never a private corpus or a code host.
ALLOWED_VARIABLE_HOSTS = ALLOWED_PARAMETER_HOSTS | {
    "www.tax.gov.ma",
    "www.acaps.ma",
}
PRIVATE_MARKERS = ("github.com", "/corpus/")
LEGIMAROC_HOST = "sgg.gov.ma"
LEGIMAROC_PATH_PREFIX = "/legimaroc/"
PAGE_FRAGMENT = re.compile(r"#page=", re.IGNORECASE)
ANNUAL_LAW = re.compile(r"\b(?:Loi de finances|Décrets?)\b")


def _reference_lists(node):
    """Yield reference lists, including a single object or URL reference.

    A date-keyed reference (``{<date>: [...]}``) yields one list per date.
    """
    if isinstance(node, dict):
        metadata = node.get("metadata")
        if isinstance(metadata, dict) and "reference" in metadata:
            reference = metadata["reference"]
            if isinstance(reference, list):
                yield reference
            elif isinstance(reference, dict) and not (
                "title" in reference or "href" in reference
            ):
                for dated in reference.values():
                    yield dated if isinstance(dated, list) else [dated]
            elif isinstance(reference, (dict, str)):
                yield [reference]
        for value in node.values():
            yield from _reference_lists(value)
    elif isinstance(node, list):
        for value in node:
            yield from _reference_lists(value)


def _hrefs(references):
    return [
        reference.get("href", "") if isinstance(reference, dict) else str(reference)
        for reference in references
    ]


def _is_private(href):
    return any(marker in href.lower() for marker in PRIVATE_MARKERS)


def _is_allowed_href(href, allowed_hosts):
    parsed = urlparse(href)
    if parsed.hostname not in allowed_hosts:
        return False
    if parsed.hostname == LEGIMAROC_HOST:
        return parsed.path.startswith(LEGIMAROC_PATH_PREFIX)
    return True


def test_parameter_reference_policy():
    checked = 0
    for path in PARAMETERS.rglob("*.yaml"):
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        for references in _reference_lists(document):
            assert references, path
            hrefs = _hrefs(references)
            assert all(hrefs), path
            hosts = [urlparse(href).hostname for href in hrefs]
            assert all(
                _is_allowed_href(href, ALLOWED_PARAMETER_HOSTS) for href in hrefs
            ), (path, hosts)
            assert not any(_is_private(href) for href in hrefs), path
            if "www.sgg.gov.ma" in hosts:
                assert hosts[0] == "www.sgg.gov.ma", path
            titles = [
                reference.get("title", "") if isinstance(reference, dict) else ""
                for reference in references
            ]
            has_cgi = any("Code Général des Impôts" in title for title in titles)
            has_annual_law = any(ANNUAL_LAW.search(title) for title in titles)
            if has_cgi and has_annual_law:
                assert ANNUAL_LAW.search(titles[0]), (path, titles)
            for href in hrefs:
                if PAGE_FRAGMENT.search(href):
                    assert href.lower().count("#page=") == 1, (path, href)
                    fragment = re.split(
                        r"#page=", href, maxsplit=1, flags=re.IGNORECASE
                    )[1]
                    assert fragment.isdigit() and int(fragment) > 0, (path, href)
            checked += len(hrefs)
    assert checked > 0


def test_variable_references_are_public():
    checked = 0
    for name, variable in CountryTaxBenefitSystem().variables.items():
        reference = getattr(variable, "reference", None)
        if not reference:
            continue
        hrefs = [reference] if isinstance(reference, str) else list(reference)
        for href in hrefs:
            assert _is_allowed_href(str(href), ALLOWED_VARIABLE_HOSTS), (name, href)
            assert not _is_private(str(href)), (name, href)
            checked += 1
    assert checked > 0


# Files whose bare SGG BO PDF URLs are pinned in parallel open PRs
# (#211, #219, #220). Remove each entry as those PRs merge so the entire
# parameter tree enforces #page=N deep-links.
PENDING_PAGE_ANCHOR_FILES = {
    "code_travail/indemnite_licenciement.yaml",
    "code_travail/prime_anciennete.yaml",
    "code_travail/smig.yaml",
    "enregistrement/droits.yaml",
    "enregistrement/transmissions_gratuites.yaml",
    "impot_revenu/bareme.yaml",
    "impot_revenu/bareme_mensuel.yaml",
    "impot_revenu/deduction_charges_famille.yaml",
    "impot_revenu/deductions_globales.yaml",
    "impot_revenu/frais_professionnels.yaml",
    "impot_revenu/patrimoine.yaml",
    "impot_revenu/regimes_professionnels.yaml",
    "impot_revenu/revenus_categories.yaml",
    "impot_societes/cotisation_minimale.yaml",
    "impot_societes/taux.yaml",
    "prestations_sociales/cotisations/cnss.yaml",
    "prestations_sociales/indemnite_perte_emploi.yaml",
    "prestations_sociales/prestations_court_terme.yaml",
    "prestations_sociales/retraites/cnss.yaml",
    "prestations_sociales/retraites/rcar.yaml",
    "tva/taux.yaml",
    "tva/transitoires.yaml",
}


def test_sgg_bo_pdfs_have_page_anchors():
    bare = []
    for path in sorted(PARAMETERS.rglob("*.yaml")):
        rel = str(path.relative_to(PARAMETERS))
        if rel in PENDING_PAGE_ANCHOR_FILES:
            continue
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        for references in _reference_lists(document):
            for href in _hrefs(references):
                parsed = urlparse(href)
                if (
                    parsed.hostname == "www.sgg.gov.ma"
                    and parsed.path.lower().endswith(".pdf")
                    and not PAGE_FRAGMENT.search(href)
                ):
                    bare.append((rel, href))
    assert not bare, f"Bare SGG BO PDF URLs missing #page=N: {bare}"


def test_legimaroc_host_is_limited_to_legimaroc_paths():
    assert _is_allowed_href("https://sgg.gov.ma/legimaroc/", ALLOWED_PARAMETER_HOSTS)
    assert _is_allowed_href(
        "https://sgg.gov.ma/legimaroc/#/plein-texte?q=loi%20de%20finances",
        ALLOWED_PARAMETER_HOSTS,
    )
    assert not _is_allowed_href(
        "https://sgg.gov.ma/BO/FR/2873/2024/BO_7362_fr.pdf",
        ALLOWED_PARAMETER_HOSTS,
    )
    assert not _is_allowed_href(
        "https://sgg.gov.ma/BulletinOfficiel.aspx",
        ALLOWED_PARAMETER_HOSTS,
    )
