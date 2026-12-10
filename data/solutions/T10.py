import pint
def expression_km_sur_m(auto_reduce):
    ureg = pint.UnitRegistry(auto_reduce_dimensions=auto_reduce)
    return str(1 * ureg.km / ureg.m)
