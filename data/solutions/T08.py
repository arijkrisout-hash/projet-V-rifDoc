import pint
ureg = pint.UnitRegistry()
@ureg.wraps('m', ('m',), strict=False)
def doubler_distance(distance):
    return 2 * distance
