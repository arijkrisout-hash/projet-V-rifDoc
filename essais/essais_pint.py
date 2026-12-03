"""Essais de la bibliothèque pint pour le livrable 1 (projet VérifDoc)
"""

import pint

print(f"pint version {pint.__version__}\n")

ureg = pint.UnitRegistry()



# Essai 1 : pint.UnitRegistry et Quantity.to()

print("1. UnitRegistry et Quantity.to()")

distance = ureg.Quantity(3, "km")
print("3 km en mètres          :", distance.to("m"))
print("3 km en unités de base  :", distance.to_base_units())

# Deux registres différents ne se mélangent pas
autre_registre = pint.UnitRegistry()
try:
    ureg.Quantity(1, "m") + autre_registre.Quantity(1, "m")
except ValueError as e:
    print("Surprise (2 registres)  :", type(e).__name__, "-", e)
print()


# Essai 2 : Quantity.to_compact()

print("2. Quantity.to_compact()")

print("0,005 m compacté        :", ureg.Quantity(0.005, "m").to_compact())
print("12 000 000 Hz compacté  :", ureg.Quantity(12_000_000, "Hz").to_compact())

#  N x m n'est pas converti automatiquement en joules
travail = 5 * ureg.N * 2 * ureg.m
print("(5 N x 2 m)    :", travail.to_compact())
print("   ... converti à la main en J :", travail.to("J"))
print()


# Essai 3 : pint.DimensionalityError

print("3. pint.DimensionalityError")

try:
    (3 * ureg.m).to("s")
except pint.DimensionalityError as e:
    print("Mètres -> secondes      :", type(e).__name__, "-", e)

# les températures (unités à décalage) sont piégeuses
try:
    ureg.Quantity(10, "degC") * 2
except pint.errors.OffsetUnitCalculusError as e:
    print("Surprise (10 °C x 2)    :", type(e).__name__)
print("Surprise (10 °C en °F)  :", ureg.Quantity(10, "degC").to("degF"))
print()


# Questions « inexistant » : ces symboles plausibles n'existent PAS dans pint

print("Symboles inexistants (questions 'inexistant')")

faux_symboles = {
    "Quantity.to_si": (distance, "to_si"),          # astropy a .si ; vrai : to_base_units
    "pint.UnitMismatchError": (pint, "UnitMismatchError"),  # vrai : DimensionalityError
}
for nom, (objet, attribut) in faux_symboles.items():
    existe = hasattr(objet, attribut)
    print(f"{nom:<25} existe ? {existe}")
    assert not existe, f"{nom} existe en fait : revoir la question !"

vrais_symboles = {
    "Quantity.to_base_units": (distance, "to_base_units"),
    "pint.DimensionalityError": (pint, "DimensionalityError"),
}
for nom, (objet, attribut) in vrais_symboles.items():
    print(f"{nom:<25} existe ? {hasattr(objet, attribut)}")

