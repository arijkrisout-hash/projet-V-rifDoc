import pint
ureg = pint.UnitRegistry()
def fahrenheit_vers_celsius(t_f):
    return ureg.Quantity(t_f, "degF").m_as("degC")