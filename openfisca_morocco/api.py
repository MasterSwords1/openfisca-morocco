"""The Morocco Web API, with ``/stamp`` and ``/docs`` endpoints added.

``openfisca serve`` builds the app from ``openfisca_web_api.app.create_app``.
This module reuses it unchanged and registers two extra routes: one that
identifies the rules behind a result (see ``openfisca_morocco.reproducibility``)
and one that serves an interactive documentation page over the existing
``/spec``, so no fork of OpenFisca is needed.

Run it with gunicorn (the Explorer deployment does):

    gunicorn --bind 0.0.0.0:5000 --workers 3 "openfisca_morocco.api:create_app()"
"""

from flask import jsonify
from openfisca_web_api.app import create_app as create_openfisca_app

from openfisca_morocco import CountryTaxBenefitSystem
from openfisca_morocco.reproducibility import result_stamp

# Swagger UI is loaded from a CDN at a pinned version: the page is static, the
# API keeps serving the same /spec, and the Python package gains no dependency.
SWAGGER_UI_VERSION = "5.36.0"
SWAGGER_UI_PAGE = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>OpenFisca Morocco API</title>
  <link rel="stylesheet"
        href="https://unpkg.com/swagger-ui-dist@{SWAGGER_UI_VERSION}/swagger-ui.css">
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@{SWAGGER_UI_VERSION}/swagger-ui-bundle.js"></script>
  <script>
    SwaggerUIBundle({{url: "/spec", dom_id: "#swagger-ui"}});
  </script>
</body>
</html>
"""


def create_app(tax_benefit_system=None, **options):
    """The standard Web API plus ``GET /stamp`` and ``GET /docs``."""
    tax_benefit_system = tax_benefit_system or CountryTaxBenefitSystem()
    app = create_openfisca_app(tax_benefit_system, **options)
    stamp = result_stamp(tax_benefit_system)

    @app.route("/stamp")
    def get_stamp():
        return jsonify(stamp)

    @app.route("/docs")
    def get_docs():
        return SWAGGER_UI_PAGE

    return app
