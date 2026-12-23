"""Références LCSC des composants génériques (R, C, ferrite, LED), partagées par
les générateurs de schémas et par fab.py. Valeur, tolérance et boîtier relus sur
jlcpcb.com / lcsc.com le 23/12/2026."""
import re

# (valeur, boîtier) -> LCSC
PASSIFS = {
    ("100n", "0402"): "C1525", ("1u", "0402"): "C52923", ("30p", "0402"): "C1570",
    ("10k", "0402"): "C25744", ("1k", "0402"): "C11702", ("4k7", "0402"): "C25900", ("5k1", "0402"): "C25905",
    ("10u", "0805"): "C15850", ("10u 10V", "0805"): "C15850", ("22u 10V", "0805"): "C45783",
    ("4u7", "0603"): "C19666", ("100n 16V", "0603"): "C14663", ("100n 50V", "0603"): "C14663",
    ("120R", "0603"): "C22787", ("560R", "0603"): "C23204", ("100R", "0603"): "C22775",
    ("100k", "0603"): "C25803", ("22k", "0603"): "C31850", ("4k7 1206", "1206"): "C17936",
    ("115k 1%", "0603"): "C912162", ("22k1 1%", "0603"): "C2960862",
    ("600R@100MHz", "0603"): "C1002",
}
LED = "C12624"   # KT-0603G, verte 0603, Vf 2,5-3 V : toutes les LEDs (couleurs à revoir si besoin)

def generic(value, footprint):
    """Code LCSC d'un composant générique, "" si inconnu. footprint : avec ou sans nom de librairie."""
    name = footprint.split(":")[-1]
    if name.startswith("LED_"):
        return LED
    m = re.search(r"_(0402|0603|0805|1206|1812)_", name)
    return PASSIFS.get((value, m.group(1)), "") if m else ""
