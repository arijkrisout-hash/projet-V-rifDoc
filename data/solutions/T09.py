import pint
def degre_par_seconde_est_delta():
    ureg = pint.UnitRegistry()
    return ureg.parse_units('degC/s') == ureg.parse_units('delta_degree_Celsius/second')
