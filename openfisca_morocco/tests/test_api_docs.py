"""The interactive API documentation is served over the OpenAPI spec."""

from openfisca_morocco import CountryTaxBenefitSystem
from openfisca_morocco.api import create_app


def test_docs_route_serves_swagger_ui_over_the_spec():
    client = create_app(CountryTaxBenefitSystem()).test_client()

    response = client.get("/docs")

    assert response.status_code == 200
    assert response.mimetype == "text/html"
    page = response.get_data(as_text=True)
    assert "swagger-ui" in page
    # The UI must point at the instance's own specification.
    assert 'url: "/spec"' in page
