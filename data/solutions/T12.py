import pint
ureg = pint.UnitRegistry()
def longueur_onde_vers_thz(longueur_nm):
    with ureg.context('sp'):
        return (longueur_nm * ureg.nm).to('THz').magnitude
