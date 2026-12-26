"""First year covered by each modelled rule area.

A formula guard such as ``if period.start.year < DEBUT_REVENUS_FONCIERS``
must agree with the parameter that carries the rule. A formula only receives
the parameter values at its period (``ParameterNodeAtInstant``), not the
valuation dates behind them, so the binding is enforced by
``tests/test_debuts_modelisation.py``: it loads the parameter tree and
asserts that every constant listed there equals the earliest instant of its
parameter. Moving the earliest date of a bound parameter therefore fails CI
until the guard is updated. For a constant bound to a whole node, the
earliest instant is a minimum over its children, so a child date move is
caught only when it changes that minimum.

A constant with no parameter is a modelling decision: the rules before it are
not encoded, and the docstring says why.
"""

# --- Impôt sur le revenu ----------------------------------------------------

DEBUT_BAREME_IR = 2007
"""First year of the progressive IR scale (``impot_revenu.bareme``)."""

DEBUT_FRAIS_PROFESSIONNELS = 2007
"""First year of the article 59 forfait
(``impot_revenu.frais_professionnels.taux_2010_2022``)."""

DEBUT_FRAIS_PROFESSIONNELS_TAUX_MULTIPLES = 2023
"""First year of the two article 59 rates by remuneration level
(``impot_revenu.frais_professionnels.taux_basse_remuneration``)."""

DEBUT_RETENUE_MENSUELLE = 2016
"""First year of monthly IR withholding, the first AMO parameters
(``prestations_sociales.cotisations.amo``)."""

DEBUT_REVENUS_FONCIERS = 2026
"""First year of the rental income rules
(``impot_revenu.revenus_categories.revenus_fonciers.abattement``).
``seuil_exoneration_retenue`` and
``impot_revenu.deductions_globales.taux_foncier_liberatoire`` carry 2025
values, but the 2025 rules are not encoded."""

DEBUT_CAPITAUX_MOBILIERS = 2026
"""First year of the capital income rules, gated together
(``impot_revenu.revenus_categories.capitaux_mobiliers.taux_interets``).
``taux_dividendes`` carries a 2025 value, but the 2025 rules are not
encoded."""

DEBUT_REVENUS_ETRANGERS = 2026
"""First year of foreign income in the global income. No parameter carries
this start: the variable only clamps its input, and the 2026 CGI edition is
the first encoded."""

DEBUT_DEDUCTIONS_GLOBALES = 2026
"""First year of the article 28 deductions
(``impot_revenu.deductions_globales.taux_plafond_logement``)."""

DEBUT_PATRIMOINE = 2026
"""First year of the property gains and foreign capital income rules
(``impot_revenu.patrimoine``)."""

DEBUT_IMPOSITION_PENSIONS = 2007
"""First year of pension taxation (``impot_revenu.pensions``): art. 60-I
abatement from 2007, 50 % IR reduction on base schemes in 2025 (LF 60-24
art. 8-IV-8), and art. 57-27° exemption from 2026."""

DEBUT_ABATTEMENT_PENSIONS_SEUIL = 2014
"""First year of the 168 000 DH split threshold in CGI art. 60-I
(``impot_revenu.pensions.seuil_premiere_tranche``); 2007-2013 used a flat
rate across the full taxable pension."""

# --- Régimes professionnels et indépendants ---------------------------------

DEBUT_REGIMES_PROFESSIONNELS = 2022
"""First year of the unified simplified, CPU and auto-entrepreneur regimes
(``impot_revenu.regimes_professionnels.cpu.coefficients``, LF 76-21 pour 2022).
Net simplifié (2007), auto-entrepreneur (2014/2019) and CPU rates/thresholds
(2021) carry earlier BO dates in the parameter tree."""

DEBUT_COTISATIONS_INDEPENDANTS = 2019
"""First year of the independent workers' AMO and pension contributions
(``prestations_sociales.cotisations.independants.amo.taux_forfaitaire``)."""

DEBUT_RETRAITE_DROITS_INDEPENDANTS = 2022
"""First year of the independent workers' pension rights coefficient
(``prestations_sociales.cotisations.independants.retraite.coefficient_droits``)."""

# --- Enregistrement et transmissions ----------------------------------------

DEBUT_ENREGISTREMENT = 2021
"""First year of the registration duties pipeline
(``enregistrement.droits.enregistrement.constitution_societe``, LF 65-20 pour
2021). Earlier acquisition rates (2008/2012/2017) and conservation fees (2016)
carry their BO dates in the parameter tree; the art. 133-III 2 % non-traceable
surcharge starts on 1 July 2026."""

DEBUT_TRANSMISSIONS_GRATUITES = 2026
"""First year of the gift and succession duties
(``enregistrement.transmissions_gratuites``)."""

# --- Code du travail --------------------------------------------------------

DEBUT_CODE_TRAVAIL = (2004, 7)
"""First month of the Code du travail and of the SMIG series
(``code_travail.smig``): the code entered into force in June 2004 (article
589) and July 2004 is the first full month."""

# --- TVA -------------------------------------------------------------------

DEBUT_TAUX_TRANSITOIRES_TVA = 2024
"""First year of the transitional TVA rates (``tva.transitoires``)."""
