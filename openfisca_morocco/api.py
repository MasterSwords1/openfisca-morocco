"""The Morocco Web API, with a ``/stamp`` endpoint added.

``openfisca serve`` builds the app from ``openfisca_web_api.app.create_app``.
This module reuses it unchanged and registers one extra route that identifies
the rules behind a result (see ``openfisca_morocco.reproducibility``), so no
fork of OpenFisca is needed.

Run it with gunicorn (the Explorer deployment does):

    gunicorn --bind 0.0.0.0:5000 --workers 3 "openfisca_morocco.api:create_app()"
"""

from flask import jsonify
from openfisca_web_api.app import create_app as create_openfisca_app

from openfisca_morocco import CountryTaxBenefitSystem
from openfisca_morocco.reproducibility import result_stamp


def create_app(tax_benefit_system=None, **options):
    """The standard Web API plus ``GET /stamp``."""
    tax_benefit_system = tax_benefit_system or CountryTaxBenefitSystem()
    app = create_openfisca_app(tax_benefit_system, **options)
    stamp = result_stamp(tax_benefit_system)

    @app.route("/stamp")
    def get_stamp():
        return jsonify(stamp)

    return app
