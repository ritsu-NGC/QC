from qiskit import *

def build_qc(qc_args):
    qr_out = QuantumRegister(len(qc_args["variables"].keys()))
    p_out  = QuantumRegister(4,'p')
    qc_out = QuantumCircuit(qr_out,p_out)
    rev_gates = []
    for gate in qc_args["gates"]:
        if(gate["type"] == "NOT"):
            qc_out.x(qr_out[gate["i_vars_int"][0]])
        if(gate["type"] == "CNOT"):
            qc_out.cx(qr_out[gate["i_vars_int"][0]],qr_out[gate["o_vars_int"][0]])
        elif(gate["type"] == "MCT"):
            c_qubits = []
            for int_var in gate["i_vars_int"]:
                c_qubits.append(qr_out[int_var])
            o_qubits = [qr_out[gate["o_vars_int"][0]]]
            qc_out.mct(c_qubits,o_qubits)

    return qc_out
                     



