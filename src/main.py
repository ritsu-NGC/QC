import sys
from read_real import readRealFile
from gen_qc import build_qc
from circuit_synthesis import synthesize, get_output, get_constants
import calc_cost
from circuit_to_logic import retrieve_gates
import time


filename = sys.argv[1]
qc_args = readRealFile(filename)
constants_string = qc_args['constants']
garbage_string = qc_args['garbage']
qc = build_qc(qc_args)
outputs = get_output(qc, garbage_string)
constants = get_constants(qc, constants_string)

t = calc_cost.all_toffoli(qc)
print("all toffoli:\t\t", t)

c = calc_cost.Conventional_Method(qc, outputs)
print("Conventional_Method:\t", c)

r = calc_cost.all_rtof(qc)
print("all rtof:\t\t", r)
start = time.time()
phase_qc = synthesize(qc, outputs, [], constants)
end = time.time()
added = float('inf')
if phase_qc != False:
    added = min(added, calc_cost.all_rtof(phase_qc) *2)
else:
    print("found!!!")
    added = 0
print("Proposed_Method:\t", r + added)
print("added:\t\t\t", added)
print("decreased:\t\t", (r+added) - c)
print("time (msec) :\t\t", (end - start) * 1000)
# print(retrieve_gates(qc))
# print("Proposed_Method: ", original+added, original, added)
# print(phase_qc)
# print(retrieve_gates(phase_qc))
