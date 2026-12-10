import pint
ureg = pint.UnitRegistry()
def conversion_ou_none(valeur, unite_source, unite_cible):
    try:
        return (valeur * ureg(unite_source)).to(unite_cible).magnitude
    except pint.DimensionalityError:
        return None
