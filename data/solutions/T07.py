import pint
ureg = pint.UnitRegistry()
def formater_acceleration(valeur):
    return format(valeur * ureg('m/s^2'), '~P')
