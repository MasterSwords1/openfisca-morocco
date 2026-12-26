"""Tests for IR professional cotisation minimale (CGI art. 144-I-A to E)."""

import numpy as np
import pytest
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

SYSTEM = CountryTaxBenefitSystem()


def _sim(year=2026, **person_inputs):
    situation = {
        "persons": {"contribuable": {k: {year: v} for k, v in person_inputs.items()}},
        "households": {"menage": {"adults": ["contribuable"]}},
    }
    return SimulationBuilder().build_from_dict(SYSTEM, situation)


@pytest.mark.parametrize(
    ("year", "normal", "reduced", "liberal", "minimum"),
    [
        ("2007-01-01", 0.005, 0.0025, 0.06, 0.0),
        ("2014-01-01", 0.005, 0.0025, 0.06, 1500.0),
        ("2019-01-01", 0.0075, 0.0025, 0.06, 1500.0),
        ("2020-01-01", 0.005, 0.0025, 0.06, 1500.0),
        ("2023-01-01", 0.0025, 0.0015, 0.04, 1500.0),
        ("2026-01-01", 0.0025, 0.0015, 0.04, 1500.0),
    ],
)
def test_ir_cm_parameter_history(year, normal, reduced, liberal, minimum):
    params = SYSTEM.parameters(year).impot_revenu.cotisation_minimale
    assert params.taux_normal == pytest.approx(normal)
    assert params.taux_produits_reduits == pytest.approx(reduced)
    assert params.taux_professions_liberales == pytest.approx(liberal)
    assert params.minimum_ir == pytest.approx(minimum)
    assert params.duree_exoneration_debut_activite == 3


def test_rnr_normal_rate_and_1500_floor():
    # Low turnover (200k * 0.25% = 500 DH) -> floored at 1,500 DH; deficit -> IR = 1,500 DH.
    low = _sim(
        revenu_professionnel_net=-20_000,
        chiffre_affaires_professionnel=200_000,
    )
    assert low.calculate("cotisation_minimale_ir", "2026")[0] == pytest.approx(1500.0)
    assert low.calculate("complement_cotisation_minimale_ir", "2026")[
        0
    ] == pytest.approx(1500.0)
    assert low.calculate("impot_sur_le_revenu", "2026")[0] == pytest.approx(1500.0)

    # Zero turnover active RNR taxpayer -> 1,500 DH floor via explicit flag.
    zero_ca = _sim(soumis_cotisation_minimale_ir_sans_ca=True)
    assert zero_ca.calculate("cotisation_minimale_ir", "2026")[0] == pytest.approx(
        1500.0
    )
    assert zero_ca.calculate("impot_sur_le_revenu", "2026")[0] == pytest.approx(1500.0)

    # High turnover (2M * 0.25% = 5,000 DH) with low profit (50k -> IR = 1,000 DH):
    # complement = 4,000 DH -> total IR = 5,000 DH.
    high_ca = _sim(
        revenu_professionnel_net=50_000,
        chiffre_affaires_professionnel=2_000_000,
    )
    assert high_ca.calculate("cotisation_minimale_ir", "2026")[0] == pytest.approx(
        5000.0
    )
    assert high_ca.calculate("complement_cotisation_minimale_ir", "2026")[
        0
    ] == pytest.approx(4000.0)
    assert high_ca.calculate("impot_sur_le_revenu", "2026")[0] == pytest.approx(5000.0)


def test_liberal_profession_4_percent_and_pre_2023_6_percent():
    # 2026: 500k CA at 4% = 20,000 DH vs IR on 100k net = 12,000 DH -> complement 8,000 -> total 20,000.
    sim_2026 = _sim(
        year=2026,
        revenu_professionnel_net=100_000,
        chiffre_affaires_professionnel=500_000,
        profession_liberale_cotisation_minimale=True,
    )
    assert sim_2026.calculate("cotisation_minimale_ir", "2026")[0] == pytest.approx(
        20_000.0
    )
    assert sim_2026.calculate("impot_sur_le_revenu", "2026")[0] == pytest.approx(
        20_000.0
    )

    # 2022: 6% liberal profession rate -> 500k * 6% = 30,000 DH.
    sim_2022 = _sim(
        year=2022,
        revenu_professionnel_net=100_000,
        chiffre_affaires_professionnel=500_000,
        profession_liberale_cotisation_minimale=True,
    )
    assert sim_2022.calculate("cotisation_minimale_ir", "2022")[0] == pytest.approx(
        30_000.0
    )


def test_reduced_rate_products_and_clipping():
    # 1M total CA (400k reduced at 0.15% + 600k normal at 0.25%) + 200k produits at 0.25%
    # = 600 + 1,500 + 500 = 2,600 DH.
    sim = _sim(
        chiffre_affaires_professionnel=1_000_000,
        chiffre_affaires_professionnel_taux_reduit=400_000,
        produits_accessoires_financiers_professionnels=200_000,
    )
    assert sim.calculate("base_cotisation_minimale_ir", "2026")[0] == pytest.approx(
        1_200_000.0
    )
    assert sim.calculate("cotisation_minimale_ir", "2026")[0] == pytest.approx(2600.0)

    # Reduced turnover clipped to CA (not to CA + produits): 1M * 0.15% + 500k * 0.25% = 2,750 DH.
    clipped = _sim(
        chiffre_affaires_professionnel=1_000_000,
        chiffre_affaires_professionnel_taux_reduit=1_500_000,
        produits_accessoires_financiers_professionnels=500_000,
    )
    assert clipped.calculate("cotisation_minimale_ir", "2026")[0] == pytest.approx(
        2750.0
    )


def test_art_144_I_E_proportional_share_on_mixed_income():
    # Mixed taxpayer: salary net imposable + professional net = 200k total (100k each).
    # Supply 100k professional net + 100k foreign income (exact 100k each in global base -> 200k).
    # 2026 IR on 200k = 46,600 DH -> professional share (50%) = 23,300 DH.
    # Liberal profession with 800k CA -> CM = 4% * 800k = 32,000 DH.
    # Excess CM acquired by Treasury = 32,000 - 23,300 = 8,700 DH -> total IR = 55,300 DH.
    mixed = _sim(
        revenu_professionnel_net=100_000,
        revenus_etrangers_bruts=100_000,
        chiffre_affaires_professionnel=800_000,
        profession_liberale_cotisation_minimale=True,
    )
    assert mixed.calculate("ir_brut", "2026")[0] == pytest.approx(46_600.0)
    assert mixed.calculate("cotisation_minimale_ir", "2026")[0] == pytest.approx(
        32_000.0
    )
    assert mixed.calculate("complement_cotisation_minimale_ir", "2026")[
        0
    ] == pytest.approx(8_700.0)
    assert mixed.calculate("impot_sur_le_revenu", "2026")[0] == pytest.approx(55_300.0)

    # Deficit professional (0 imposable) + 100k other income (IR = 12,000 DH):
    # Professional share of IR is 0 -> full 1,500 DH CM adds on top -> total IR = 13,500 DH.
    deficit_mixed = _sim(
        revenu_professionnel_net=-30_000,
        revenus_etrangers_bruts=100_000,
        chiffre_affaires_professionnel=100_000,
    )
    assert deficit_mixed.calculate("complement_cotisation_minimale_ir", "2026")[
        0
    ] == pytest.approx(1500.0)
    assert deficit_mixed.calculate("impot_sur_le_revenu", "2026")[0] == pytest.approx(
        13_500.0
    )


def test_exclusions_cpu_auto_entrepreneur_and_startup_exemption():
    # CPU and auto-entrepreneur are excluded from CM by art. 144-I-A.
    for regime in ("cpu", "auto_entrepreneur"):
        sim = _sim(
            regime_professionnel=regime,
            chiffre_affaires_professionnel=200_000,
            soumis_cotisation_minimale_ir_sans_ca=True,
        )
        assert sim.calculate("base_cotisation_minimale_ir", "2026")[0] == 0.0
        assert sim.calculate("cotisation_minimale_ir", "2026")[0] == 0.0

    # First 3 accounting years startup exemption (art. 144-I-C-2°).
    startup = _sim(
        regime_professionnel="net_simplifie",
        chiffre_affaires_professionnel=2_000_000,
        exonere_cotisation_minimale_ir=True,
    )
    assert startup.calculate("cotisation_minimale_ir", "2026")[0] == 0.0
    assert startup.calculate("impot_sur_le_revenu", "2026")[0] == 0.0

    # Pure inactive / salaried person with zero CA is NOT charged 1,500 DH.
    inactive = _sim()
    assert inactive.calculate("cotisation_minimale_ir", "2026")[0] == 0.0
    assert inactive.calculate("impot_sur_le_revenu", "2026")[0] == 0.0


def test_negative_inputs_and_pre_2014_no_minimum():
    neg = _sim(
        chiffre_affaires_professionnel=-500_000,
        produits_accessoires_financiers_professionnels=-100_000,
        chiffre_affaires_professionnel_taux_reduit=-50_000,
    )
    assert neg.calculate("base_cotisation_minimale_ir", "2026")[0] == 0.0
    assert neg.calculate("cotisation_minimale_ir", "2026")[0] == 0.0

    # 2013: before LF 2014, IR had no 1,500 DH floor (200k * 0.50% = 1,000 DH).
    sim_2013 = _sim(year=2013, chiffre_affaires_professionnel=200_000)
    assert sim_2013.calculate("cotisation_minimale_ir", "2013")[0] == pytest.approx(
        1000.0
    )


def test_vectorized_1000_persons_no_nan():
    n = 1000
    sb = SimulationBuilder()
    sb.create_entities(SYSTEM)
    sb.declare_person_entity("person", np.arange(n, dtype=np.int32))
    hh = sb.declare_entity("household", np.arange(n, dtype=np.int32))
    sb.join_with_persons(hh, np.arange(n, dtype=np.int32), roles=np.full(n, "adult"))
    sim = sb.build(SYSTEM)

    idx = np.arange(n)
    sim.set_input(
        "chiffre_affaires_professionnel", "2026", np.where(idx % 2 == 0, 500_000.0, 0.0)
    )
    sim.set_input(
        "revenu_professionnel_net", "2026", np.where(idx % 4 == 0, 100_000.0, 0.0)
    )
    sim.set_input("profession_liberale_cotisation_minimale", "2026", (idx % 3 == 0))
    sim.set_input("exonere_cotisation_minimale_ir", "2026", (idx % 10 == 0))

    cm = sim.calculate("cotisation_minimale_ir", "2026")
    ir = sim.calculate("impot_sur_le_revenu", "2026")
    assert cm.shape == (n,)
    assert np.isfinite(cm).all() and (cm >= 0).all()
    assert np.isfinite(ir).all() and (ir >= 0).all()
