import sys
from read_real import readRealFile
from gen_qc import build_qc
from circuit_synthesis import synthesize, get_output, get_constants,gen_rev_qc
import calc_cost
import time


def Proposed_Method(filename:str) -> int:
    start = time.time()

    qc_args = readRealFile(filename)
    constants_string = qc_args['constants']
    garbage_string = qc_args['garbage']
    qc = build_qc(qc_args)
    outputs = get_output(qc, garbage_string)
    constants = get_constants(qc, constants_string)
    qc = gen_rev_qc(qc,outputs)
    proposed_qc = synthesize(qc, outputs, [], constants)
    #standard_qc = synthesize(qc, outputs, [], constants,standard=1)
    f = open("proposed_qc.tex",'w')
    print(proposed_qc.draw(output="latex_source"), file=f)
    t = calc_cost.all_toffoli(qc)
    c = calc_cost.conventional_cost(qc, outputs)
    p = calc_cost.toffoli_to_rtof(proposed_qc)
    #s = calc_cost.toffoli_to_rtof(standard_qc)
    end = time.time()

    #return {"All_Toffoli":t, "Conventional_Method":c, "Standard Method":s, "Proposed_Method":p, "Time":(end - start) * 1000}
    return {"All_Toffoli":t, "Conventional_Method":c, "Proposed_Method":p, "Time":(end - start) * 1000}

if __name__ == '__main__':
    filename = sys.argv[1]
    costs = Proposed_Method(filename)
    print(costs)
    print(costs["Proposed_Method"] - costs["Conventional_Method"])
