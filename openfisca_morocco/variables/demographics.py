"""Facts about individuals that the Moroccan legislation needs.

Only purely factual demographics live here: a person's birth date and the age
derived from it. They are not legislation, so they carry no legal reference;
they are the input that Moroccan age-based provisions (family allowances,
majority, retirement) will build on.

See https://openfisca.org/doc/key-concepts/variables.html
"""

from datetime import date

# Import from numpy the operations you need to apply on OpenFisca's population vectors
# Import from openfisca-core the objects used to code the legislation in OpenFisca
from numpy import where
from openfisca_core.periods import ETERNITY, MONTH
from openfisca_core.variables import Variable

# Import the Entities specifically defined for this tax and benefit system
from openfisca_morocco.entities import Person

# Une personne non renseignée est réputée née le 1er janvier de cette année.
ANNEE_NAISSANCE_PAR_DEFAUT = 1970
# Nombre de mois dans une année.
MOIS_PAR_AN = 12
# L'échelle datetime64 de numpy compte les années depuis 1970.
EPOQUE_DATETIME64 = 1970


# This variable is a pure input: it doesn't have a formula
class birth(Variable):
    value_type = date
    # By default, if no value is set for a simulation, we consider the people
    # involved in a simulation to be born on the 1st of Jan 1970.
    default_value = date(ANNEE_NAISSANCE_PAR_DEFAUT, 1, 1)
    entity = Person
    label = "Date de naissance"
    definition_period = ETERNITY  # This variable cannot change over time.


class age(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    label = "Âge de la personne (en années révolues)"

    def formula(person, period, _parameters):
        """Person's age (in years).

        A person's age is computed according to its birth date.
        """
        birth = person("birth", period)
        birth_year = birth.astype("datetime64[Y]").astype(int) + EPOQUE_DATETIME64
        birth_month = birth.astype("datetime64[M]").astype(int) % MOIS_PAR_AN + 1
        birth_day = (birth - birth.astype("datetime64[M]") + 1).astype(int)

        is_birthday_past = (birth_month < period.start.month) + (
            birth_month == period.start.month
        ) * (birth_day <= period.start.day)

        return (period.start.year - birth_year) - where(
            is_birthday_past, 0, 1
        )  # If the birthday is not passed this year, subtract one year
