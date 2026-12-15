"""Payroll perimeter: overtime, paid leave, allowances and benefits in kind.

Code du travail arts. 196-202 (overtime), 231-238 (paid leave); décret
n° 2-04-570 (annual overtime cap); CGI arts. 56-59 (salary, benefits in kind,
exempt allowances, forfait base); dahir 1-72-184 art. 19 (CNSS base).
"""

import pytest
from openfisca_core.simulations import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

TBS = CountryTaxBenefitSystem()


def simulate(person):
    return SimulationBuilder().build_from_dict(TBS, {"persons": {"worker": person}})


def test_overtime_majorations_by_band():
    simulation = simulate(
        {
            "assiette_heures_supplementaires": {"2026-01": 4775},
            "heures_supplementaires_jour": {"2026-01": 8},
            "heures_supplementaires_nuit": {"2026-01": 4},
            "heures_supplementaires_repos_jour": {"2026-01": 2},
            "heures_supplementaires_repos_nuit": {"2026-01": 1},
        }
    )

    # 4 775 DH over 191 monthly hours (art. 238) = 25 DH per hour.
    assert simulation.calculate("taux_horaire_heures_supplementaires", "2026-01")[
        0
    ] == pytest.approx(25, abs=0.001)
    # Majorations (art. 201): 8 × 25 % + 4 × 50 % + 2 × 50 % + 1 × 100 %
    # = 6 hours, i.e. 150 DH.
    assert simulation.calculate("majoration_heures_supplementaires", "2026-01")[
        0
    ] == pytest.approx(150, abs=0.001)
    # 15 overtime hours paid at the normal rate, plus the majoration.
    assert simulation.calculate("remuneration_heures_supplementaires", "2026-01")[
        0
    ] == pytest.approx(15 * 25 + 150, abs=0.001)


def test_overtime_annual_cap_and_delegate_agreement():
    def conforms(hours, agreement):
        simulation = simulate(
            {
                "heures_supplementaires_jour": {
                    "2026-01": hours,
                    "2026-02": hours,
                },
                "accord_delegues_heures_supplementaires": {"2026": agreement},
            }
        )
        return simulation.calculate("heures_supplementaires_conformes", "2026")[0]

    # Décret n° 2-04-570, art. 2: 80 hours a year, 100 with the delegates.
    assert conforms(40, False)
    assert not conforms(41, False)
    assert conforms(50, True)
    assert not conforms(51, True)


@pytest.mark.parametrize(
    ("anciennete", "birth", "jours"),
    [
        (0, "1990-01-01", 0),  # less than six months of service
        (0.4, "1990-01-01", 0),
        (0.5, "1990-01-01", 18),  # 12 × 1.5
        (1, "1990-01-01", 18),
        (6, "1990-01-01", 19.5),  # one five-year period: +1.5
        (20, "1990-01-01", 24),  # four periods: 18 + 6
        (40, "1990-01-01", 30),  # eight periods: 18 + 12 = 30
        (45, "1990-01-01", 30),  # capped at thirty days (art. 232)
        (1, "2010-01-01", 24),  # under eighteen: 12 × 2 (art. 231)
    ],
)
def test_paid_leave_accrual(anciennete, birth, jours):
    simulation = simulate(
        {
            "anciennete_annees": {"2026-01": anciennete},
            "birth": {"ETERNITY": birth},
        }
    )

    assert simulation.calculate("conges_jours_acquis", "2026")[0] == pytest.approx(
        jours, abs=0.001
    )


def test_worked_payslip():
    """A month with overtime, a benefit in kind and an expense allowance.

    Base salary 4 775 DH = 25 DH × 191 h, 8 day hours and 4 night hours of
    overtime, a 600 DH benefit in kind and a 500 DH justified expense
    allowance. The CNSS base is the full gross (dahir 1-72-184, art. 19).
    """
    simulation = simulate(
        {
            "salaire_de_base": {"2026-01": 4775},
            "assiette_heures_supplementaires": {"2026-01": 4775},
            "heures_supplementaires_jour": {"2026-01": 8},
            "heures_supplementaires_nuit": {"2026-01": 4},
            "avantages_en_nature": {"2026-01": 600},
            "indemnite_frais_professionnels": {"2026-01": 500},
            "salaire_brut": {"2026-01": 6275},
            "nombre_personnes_a_charge": {"2026": 0},
        }
    )

    def value(name, period="2026-01"):
        return simulation.calculate(name, period)[0]

    # Overtime: 12 h × 25 DH + 100 DH of majoration (8 × 25 % + 4 × 50 %).
    assert value("remuneration_heures_supplementaires") == pytest.approx(400)
    # Gross (CGI art. 56): salary + overtime + benefit in kind + allowance.
    assert value("salaire_brut_global") == pytest.approx(6275)
    # The justified allowance is exempt (CGI art. 57-1°).
    assert value("salaire_brut_imposable_mensuel") == pytest.approx(5775)
    # Forfait base (art. 59-I): 5 775 − 600 of benefit in kind = 5 175;
    # 35 % = 1 811.25, below the 35 000/12 monthly ceiling.
    assert value("frais_professionnels_mensuel") == pytest.approx(1811.25)
    # Social contributions: CNSS 6 000 × 4.48 % = 268.80 (the base is capped
    # at 6 000) and AMO 6 275 × 2.26 % = 141.815.
    assert value("cotisation_cnss_salarie") == pytest.approx(268.8)
    assert value("cotisation_amo_salarie") == pytest.approx(141.815)
    assert value("cotisations_sociales_salarie") == pytest.approx(410.615)
    # Taxable net: 5 775 − 1 811.25 − 410.615 = 3 553.135.
    assert value("salaire_net_imposable_mensuel") == pytest.approx(3553.135, abs=0.001)
    # Monthly scale 2025+: 10 % of (3 553.135 − 3 333.33) = 21.98.
    assert value("ir_prelevement_source_mensuel") == pytest.approx(21.98, abs=0.01)


def test_benefit_in_kind_is_outside_the_forfait_base():
    common = {"salaire_de_base": {"2026-01": 4775}}
    without = simulate(common)
    with_benefit = simulate({**common, "avantages_en_nature": {"2026-01": 600}})

    assert without.calculate("frais_professionnels_mensuel", "2026-01")[
        0
    ] == pytest.approx(4775 * 0.35, abs=0.001)
    # The 600 DH enters the gross but not the 35 % base.
    assert with_benefit.calculate("salaire_brut_global", "2026-01")[0] == pytest.approx(
        5375, abs=0.001
    )
    assert with_benefit.calculate("frais_professionnels_mensuel", "2026-01")[
        0
    ] == pytest.approx(4775 * 0.35, abs=0.001)
