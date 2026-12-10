import pint
ureg = pint.UnitRegistry()
def somme_longueurs_en_m(longueurs):
    total = 0 * ureg.m
    for valeur, unite in longueurs:
        total += valeur * ureg(unite)
    return total.to('m').magnitude
