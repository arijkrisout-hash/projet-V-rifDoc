import pint
ureg = pint.UnitRegistry()
def energie_en_joules(valeur, unite):
    try:
        return (valeur * ureg(unite)).to('J').magnitude
    except pint.DimensionalityError:
        return None
