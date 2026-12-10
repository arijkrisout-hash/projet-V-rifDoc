import pint
ureg = pint.UnitRegistry()
def debit_m3h_vers_ls(debit):
    return (debit * ureg('m^3/hour')).m_as('liter/second')
