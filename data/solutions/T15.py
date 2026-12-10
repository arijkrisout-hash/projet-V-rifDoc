import pint
ureg = pint.UnitRegistry()
def est_longueur(valeur, unite):
    @ureg.check('[length]')
    def identite(q):
        return q
    try:
        identite(valeur * ureg(unite))
        return True
    except pint.DimensionalityError:
        return False
