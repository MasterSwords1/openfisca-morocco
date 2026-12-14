"""The result stamp identifies the rules, and changes only when they change."""

from importlib.metadata import version

from openfisca_morocco import CountryTaxBenefitSystem
from openfisca_morocco.reforms import ReformeTVA
from openfisca_morocco.reproducibility import law_snapshot, result_stamp

BASE = CountryTaxBenefitSystem()


def test_stamp_names_all_three_parts():
    stamp = result_stamp(BASE)
    assert stamp["package_version"] == version("openfisca-morocco")
    assert stamp["openfisca_core_version"] == version("openfisca-core")
    assert len(stamp["law_snapshot"]) == 64


def test_snapshot_is_stable():
    first = law_snapshot(BASE)
    second = law_snapshot(CountryTaxBenefitSystem())
    assert first == second


def test_snapshot_changes_when_a_parameter_changes():
    reformed = ReformeTVA(BASE)
    assert law_snapshot(reformed) != law_snapshot(BASE)


def test_stamp_endpoint_serves_the_same_stamp():
    from openfisca_morocco.api import create_app

    client = create_app(BASE).test_client()
    response = client.get("/stamp")
    assert response.status_code == 200
    assert response.get_json() == result_stamp(BASE)
    # The standard routes are still there.
    assert client.get("/parameters").status_code == 200
    assert client.get("/spec").status_code == 200
