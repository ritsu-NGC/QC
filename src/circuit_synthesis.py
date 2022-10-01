from qiskit import QuantumCircuit,QuantumRegister
from dd import cudd

#from src.circuit_to_logic import *
import logging
import os
import sys
sys.path.append(os.path.join('../src'))
# print(sys.path)

from circuit_to_logic import *

def calculate(qc,bdd):
    
    qubit_states = []
    for i in range(len(qc.qubits)-1):                                      # generating qubit states
        qubit_states.append(bdd.add_expr('x'+str(i)))
    qubit_states.append(bdd.add_expr('False'))
    qc_gates = retrieve_gates(qc)                                        # generating gates list
    
    total_phase = [bdd.add_expr('True'), bdd.add_expr('False'), bdd.add_expr('False'), bdd.add_expr('False')]                    # initializing total_phase, with total_phase[0] indicating that 0 phase has to be added
    for gate in qc_gates:
        print(gate)
        if gate[0] == 'cx':                                              # applying the individual gates
            qubit_states[gate[1][1]] = (qubit_states[gate[1][0]] & ~qubit_states[gate[1][1]]) | (~qubit_states[gate[1][0]] & qubit_states[gate[1][1]])
        elif gate[0] == 'x':
            qubit_states[gate[1][0]] = ~qubit_states[gate[1][0]]
        elif gate[0] == 'ccx':   
            if gate[1][2] == 3:                                          # if the phase change is in the ancilla bit, we need to calculate it 
                print("Target bit found DCDEBUG")
                add_phase = [bdd.add_expr('True'), bdd.add_expr('False'), bdd.add_expr('False'), bdd.add_expr('False')]             # initializing add_phase
                                                                       # applying and gates to check which add_phase becomes true
                add_phase[1] = qubit_states[gate[1][0]] &   qubit_states[gate[1][1]] & ~ qubit_states[gate[1][2]]
                add_phase[2] = qubit_states[gate[1][0]] & ~ qubit_states[gate[1][1]] &   qubit_states[gate[1][2]]
                add_phase[3] = qubit_states[gate[1][0]] &   qubit_states[gate[1][1]] &   qubit_states[gate[1][2]]

                add_phase[0] = ~(add_phase[1] | add_phase[2] | add_phase[3])

                p = [0,1,2,3]
                for i in [0,1,2,3]:
                    for j in [0,1,2,3]:
                        wrap_phase = 0
                        if((j-1) < 0):
                            wrap_phase = 3
                        total_phase[j] = xor_node(total_phase[j],(total_phase[i] & add_phase[j]),bdd) | (total_phase[i] & add_phase[(wrap_phase)])
                qubit_states[gate[1][2]] = (qubit_states[gate[1][0]] & qubit_states[gate[1][1]] &  ~qubit_states[gate[1][2]])  | (~(qubit_states[gate[1][0]] & qubit_states[gate[1][1]]) &  qubit_states[gate[1][2]])

    return [qubit_states, total_phase]

def synthesize(phase_function,bdd,qr):
    return [QuantumCircuit(qr),QuantumCircuit(qr), QuantumCircuit(qr),QuantumCircuit(qr)]


def xor_node(node0,node1,bdd):
    xor_node = bdd.add_expr('scratch0 ^ scratch1')
    d        = dict(scratch0=node0,scratch1=node1)
    return bdd.let(d,xor_node)
                        

