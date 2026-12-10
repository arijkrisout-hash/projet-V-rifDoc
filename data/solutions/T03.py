import pint
ureg = pint.UnitRegistry()
def kwh_vers_mj(energie):
    return (energie * ureg.kWh).to('MJ').magnitude
