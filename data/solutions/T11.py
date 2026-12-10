import pint
def smoot_vers_m(valeur):
    ureg = pint.UnitRegistry()
    ureg.define('smoot = 1.7018 * meter')
    return (valeur * ureg.smoot).m_as('m')
