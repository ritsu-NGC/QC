from circuit_to_logic import retrieve_gates

def count_t(qc):
    GCount = 0
    qc_gates = retrieve_gates(qc)
    for type, qubit_list in qc_gates:
        if len(qubit_list) >= 3:
            GCount += 1
    return GCount

def all_toffoli(qc):
    Tcount = 0
    qc_gates = retrieve_gates(qc)
    for type, qubit_list in qc_gates:
        # [Question] Is the barrier meant to be counted here?
        # gen_rev_qc() inserts qc.barrier() over *all* qubits (variables + the 4-qubit p register).
        # The branches below only look at len(qubit_list), so the barrier gets costed as an MCT with len(qubit_list)-1 controls.
        #
        # Example: sym9_317 contains only x / cx / ccx gates and no MCT at all. After gen_rev_qc() it has:
        #     ('ccx', 3) x 42, ('cx', 2) x 25, ('x', 1) x 4, ('barrier', 31) x 1
        # The 31-qubit barrier (27 variables + p0..p3) is costed as a 30-control MCT:
        #               all_toffoli T-count  : 42*7 + (31-3)*2*7 + 7 =  693  # 693 is the value in Table 6
        #     *correct* all_toffoli T-count  : 42*7 = 294

        if len(qubit_list) == 3:
            Tcount += 7
        elif len(qubit_list) > 3:
            # Uncommenting this assert makes `python main.py ../real_bdd/sym9_317.real` fail here:
            # assert type != 'barrier', 'barrier costed as a %d-control MCT' % (len(qubit_list) - 1)
            Tcount += (len(qubit_list)-3) * 2 * 7
            Tcount += 7
    return Tcount


def conventional_cost(qc, output):
    Tcount = 0
    qc_gates = retrieve_gates(qc)
    for type, qubit_list in qc_gates:
        if len(qubit_list) == 3:
            if qubit_list[-1] in output:
                Tcount += 7
            else:
                Tcount += 4
        elif len(qubit_list) > 3:
            Tcount += (len(qubit_list)-3) * 2 * 4
            if qubit_list[-1] in output:
                Tcount += 7
            else:
                Tcount += 4
    return Tcount


def toffoli_to_rtof(qc):
    Tcount = 0
    qc_gates = retrieve_gates(qc)
    for type, qubit_list in qc_gates:
        # print(type, qubit_list)
        if len(qubit_list) == 3:
            Tcount += 4
        elif len(qubit_list) > 3:
            Tcount += (len(qubit_list)-3) * 2 * 4
            Tcount += 4
    return Tcount
