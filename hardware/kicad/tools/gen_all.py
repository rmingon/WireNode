"""Génère les schémas WireNode v1 (carte basse / carte haute) et la librairie
de symboles du projet. Génération initiale uniquement : une fois les schémas
édités dans KiCad, ne pas relancer ce script (il écraserait les modifications).

    python3 hardware/kicad/tools/gen_all.py
"""
import os
import schlib, gen_lower, gen_upper

HERE = os.path.dirname(os.path.abspath(__file__))
KICAD = os.path.dirname(HERE)

SYM_TABLE = '''(sym_lib_table
  (version 7)
  (lib (name "WireNode")(type "KiCad")(uri "${KIPRJMOD}/../lib/WireNode.kicad_sym")(options "")(descr "Symboles WireNode (projet autonome)"))
)
'''
FP_TABLE = '''(fp_lib_table
  (version 7)
  (lib (name "WireNode")(type "KiCad")(uri "${KIPRJMOD}/../lib/WireNode.pretty")(options "")(descr "Empreintes WireNode"))
)
'''

if __name__ == "__main__":
    for board, mod in (("lower", gen_lower), ("upper", gen_upper)):
        d = os.path.join(KICAD, board)
        mod.build(os.path.join(d, "wirenode-%s.kicad_sch" % board))
        open(os.path.join(d, "sym-lib-table"), "w").write(SYM_TABLE)
        open(os.path.join(d, "fp-lib-table"), "w").write(FP_TABLE)
    schlib.write_custom_lib(os.path.join(KICAD, "lib", "WireNode.kicad_sym"))
    print("ok")
