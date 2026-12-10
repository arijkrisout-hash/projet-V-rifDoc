import pint
ureg = pint.UnitRegistry()
def valeur_dans_unite(valeur, unite_source, unite_cible):
    return (valeur * ureg(unite_source)).m_as(unite_cible)
