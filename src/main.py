import sys
from read_real import readRealFile
from gen_qc import build_qc
from circuit_synthesis import synthesize, get_output, get_constants
import calc_cost
from circuit_to_logic import retrieve_gates


filename = sys.argv[1]
qc_args = readRealFile(filename)
constants_string = qc_args['constants']
garbage_string = qc_args['garbage']
# print(qc_args)
# print("#############################")
qc = build_qc(qc_args)
outputs = get_output(qc, garbage_string)
constants = get_constants(qc, constants_string)
# print(outputs)
# print(retrieve_gates(qc))

print("all toffoli: ", calc_cost.all_toffoli(qc))
print("Conventional_Method: ", calc_cost.Conventional_Method(qc, outputs))
original = calc_cost.all_rtof(qc)
phase_qc = synthesize(qc, outputs, [], constants)
added = calc_cost.all_rtof(phase_qc) *2
print("Proposed_Method: ", original+added, original, added)
