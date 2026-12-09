#!/usr/bin/env bash
# Reproduce every number of Table 6 (IEICE 2023) with fixed PYTHONHASHSEED values.


PY=${PY:-python}
pass=0; fail=0

check() {  # check <.real file> <seed> "<Key=value ...>"
    local out
    out=$(PYTHONHASHSEED=$2 "$PY" -W ignore main.py "$1" | grep '^{')
    if "$PY" -c '
import ast, sys
got = ast.literal_eval(sys.argv[1]) if sys.argv[1] else {}
exp = dict(kv.split("=") for kv in sys.argv[2].split())
bad = {k: (int(v), got.get(k)) for k, v in exp.items() if got.get(k) != int(v)}
print(("OK       " if not bad else "MISMATCH ") + sys.argv[3] + ("" if not bad else "  (expected, got): " + str(bad)))
sys.exit(1 if bad else 0)' "$out" "$3" "$1 seed $2"; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1))
    fi
}

# cycle10_2_110: whole row of Table 6
check ../real_bdd/cycle10_2_110.real 3 "All_Toffoli=1561 TGates=29 Standard_Method=948 No_Alt_Method=892 Conventional_Method=976 Proposed_Method=892"

# decod24-enable_126: whole row of Table 6
check ../real_bdd/decod24-enable_126.real 0 "All_Toffoli=357 TGates=25 Standard_Method=212 No_Alt_Method=204 Conventional_Method=276 Proposed_Method=204"

# hwb6_56: whole row of Table 6
check ../real_bdd/hwb6_56.real 47 "All_Toffoli=4039 TGates=215 Standard_Method=2748 No_Alt_Method=2308 Conventional_Method=2950 Proposed_Method=2692"

# hwb8_115: Table 6 cells: Naive, JustRTOF_S
check ../real_bdd/hwb8_115.real 15 "All_Toffoli=30191 TGates=919 Standard_Method=20444 No_Alt_Method=17252 Conventional_Method=20006 Proposed_Method=20196"

# hwb8_115: Table 6 cells: JustRTOF_S, Proposed
check ../real_bdd/hwb8_115.real 62 "All_Toffoli=30191 TGates=919 Standard_Method=20420 No_Alt_Method=17252 Conventional_Method=20006 Proposed_Method=20292"

# rd53_130: Table 6 cells: JustRTOF_S
check ../real_bdd/rd53_130.real 6 "All_Toffoli=665 TGates=25 Standard_Method=988 No_Alt_Method=564 Conventional_Method=446 Proposed_Method=572"

# rd53_130: Table 6 cells: Proposed
check ../real_bdd/rd53_130.real 35 "All_Toffoli=665 TGates=25 Standard_Method=988 No_Alt_Method=572 Conventional_Method=446 Proposed_Method=556"

# rd53_130: Table 6 cells: Naive
check ../real_bdd/rd53_130.real 39 "All_Toffoli=665 TGates=25 Standard_Method=964 No_Alt_Method=580 Conventional_Method=446 Proposed_Method=564"

# mod5adder_127: whole row of Table 6
check ../real_bdd/mod5adder_127.real 59 "All_Toffoli=413 TGates=21 Standard_Method=396 No_Alt_Method=236 Conventional_Method=296 Proposed_Method=404"

# sym9_317: whole row of Table 6
check ../real_bdd/sym9_317.real 6 "All_Toffoli=693 TGates=43 Standard_Method=588 No_Alt_Method=484 Conventional_Method=432 Proposed_Method=396"

# rd73_312: whole row of Table 6
check ../real_bdd/rd73_312.real 55 "All_Toffoli=679 TGates=45 Standard_Method=1388 No_Alt_Method=732 Conventional_Method=436 Proposed_Method=420"

# mlp4_245: Table 6 cells: JustRTOF_S
check ../real/mlp4_245.real 63 "All_Toffoli=9695 TGates=191 Standard_Method=10028 No_Alt_Method=8556 Conventional_Method=6110 Proposed_Method=8644"

# mlp4_245: Table 6 cells: Naive, Proposed
check ../real/mlp4_245.real 879 "All_Toffoli=9695 TGates=191 Standard_Method=10140 No_Alt_Method=8604 Conventional_Method=6110 Proposed_Method=8692"

# rd73_252: Table 6 cells: JustRTOF_S
check ../real/rd73_252.real 20 "All_Toffoli=2835 TGates=111 Standard_Method=5604 No_Alt_Method=3044 Conventional_Method=1950 Proposed_Method=2868"

# rd73_252: Table 6 cells: Proposed
check ../real/rd73_252.real 61 "All_Toffoli=2835 TGates=111 Standard_Method=5612 No_Alt_Method=2980 Conventional_Method=1950 Proposed_Method=2940"

# rd73_252: Table 6 cells: Naive
check ../real/rd73_252.real 107 "All_Toffoli=2835 TGates=111 Standard_Method=5860 No_Alt_Method=2980 Conventional_Method=1950 Proposed_Method=3020"

# sao2_257: whole row of Table 6
check ../real/sao2_257.real 24 "All_Toffoli=3759 TGates=43 Standard_Method=2652 No_Alt_Method=2148 Conventional_Method=2274 Proposed_Method=2148"

# sqn_258: Table 6 cells: JustRTOF_S, Proposed
check ../real/sqn_258.real 73 "All_Toffoli=4347 TGates=91 Standard_Method=3572 No_Alt_Method=3676 Conventional_Method=2754 Proposed_Method=3708"

# sqn_258: Table 6 cells: Naive
check ../real/sqn_258.real 116 "All_Toffoli=4347 TGates=91 Standard_Method=3540 No_Alt_Method=3476 Conventional_Method=2754 Proposed_Method=3684"

# sym9_148: whole row of Table 6
check ../real/sym9_148.real 0 "All_Toffoli=12509 TGates=421 Standard_Method=7148 No_Alt_Method=7148 Conventional_Method=8408 Proposed_Method=7148"

echo
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
