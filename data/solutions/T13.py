import pint
ureg = pint.UnitRegistry()
def comparer_to_ito(valeur_km):
    q = valeur_km * ureg.km
    q_convertie = q.to('m')
    retour = q.ito('m')
    return (q_convertie.magnitude, retour, q.magnitude)
