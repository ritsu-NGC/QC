from circuit_to_logic import retrieve_gates
def all_toffoli(qc):
    Tcount = 0
    qc_gates = retrieve_gates(qc)
    for type, qubit_list in qc_gates:
        if type == 'ccx':
            Tcount += 7
        elif type == 'mcx':
            Tcount += (len(qubit_list)-2) * 2 * 7
            Tcount += 7
    return Tcount

def Conventional_Method(qc, output):
    Tcount = 0
    qc_gates = retrieve_gates(qc)
    for type, qubit_list in qc_gates:
        if type == 'ccx':
            if qubit_list[-1] in output:
                Tcount += 7
            else:
                Tcount += 4
        elif type == 'mcx':
            Tcount += (len(qubit_list)-2) * 2 * 4
            if qubit_list[-1] in output:
                Tcount += 7
            else:
                Tcount += 4
    return Tcount


def all_rtof(qc):
    Tcount = 0
    qc_gates = retrieve_gates(qc)
    for type, qubit_list in qc_gates:
        if type == 'ccx':
            Tcount += 4
        elif type == 'mcx':
            Tcount += (len(qubit_list)-2) * 2 * 4
            Tcount += 4
    return Tcount
