from qiskit import QuantumCircuit,QuantumRegister
from dd.autoref import CUDD

#from src.circuit_to_logic import *
import logging
import os
import sys
sys.path.append(os.path.join('../src'))
# print(sys.path)

from circuit_to_logic import *

def calculate(qc,output,bdd):
    
    qubit_states = []
    for i in range(len(qc.qubits)):                                      # generating qubit states
        qubit_states.append(bdd.add_expr('q'+i))
    
    qc_gates = retrieve_gates(qc)                                        # generating gates list
    
    total_phase = [bdd.add_expr('True'), bdd.add_expr('False'), bdd.add_expr('False'), bdd.add_expr('False')]                    # initializing total_phase, with total_phase[0] indicating that 0 phase has to be added
    for gate in qc_gates:
        print(gate)
        if gate[0] == 'cx':                                              # applying the individual gates
            qubit_states[gate[1][1]] = (qubit_states[gate[1][0]] & !qubit_states[gate[1][1]]) | (!qubit_states[gate[1][0]] & qubit_states[gate[1][1]])
        elif gate[0] == 'x':
            qubit_states[gate[1][0]] = ~qubit_states[gate[1][0]]
        elif gate[0] == 'ccx':   
            if gate[1][2] == 3:                                          # if the phase change is in the ancilla bit, we need to calculate it 
                add_phase = [bdd.add_expr('True'), bdd.expr('False'), bdd.add_expr('False'), bdd.add_expr('False')]             # initializing add_phase
                                                                       # applying and gates to check which add_phase becomes true
                # add_phase[1] = qubit_states[gate[1][0]] &   qubit_states[gate[1][1]] &   qubit_states[gate[2][2]]
                # add_phase[2] = qubit_states[gate[1][0]] & ! qubit_states[gate[1][1]] &   qubit_states[gate[2][2]]
                # add_phase[3] = qubit_states[gate[1][0]] &   qubit_states[gate[1][1]] & ! qubit_states[gate[2][2]]
                add_phase[1] = qubit_states[gate[1][0]] &   qubit_states[gate[1][1]] & ! qubit_states[gate[2][2]]
                add_phase[2] = qubit_states[gate[1][0]] & ! qubit_states[gate[1][1]] &   qubit_states[gate[2][2]]
                add_phase[3] = qubit_states[gate[1][0]] &   qubit_states[gate[1][1]] &   qubit_states[gate[2][2]]

                add_phase[0] = ~(add_phase[1] | add_phase[2] | add_phase[3])

                for(i in [0,1,2,3]):
                    for(j in [0,1,2,3]):
                        wrap_phase = 0
                        if((j-1) < 0):
                            wrap_phase = 3
                        total_phase[j] = (total_phase[j] ^ (total_phase[i] & add_phase[j]) ) | (total_phase[i] & add_phase[(wrap_phase)])

                qubit_states[gate[1][0]] = ~qubit_states[gate[1][0]]
                for(i in [0,1,2,3]):
                    q              = ['q0','q1','q2']
                    d              = dict(q[gate[1][2] = qubit_states[gate[1][0]] & qubit_states[gate[1][1]] &   qubit_states[gate[2][2]]
                    total_phase[i] = 
                
                
    #DCDEBUG                           
    #             temp_phase = [' ', ' ', ' ', ' ']
    #             for index in range(0, 4):                                 
    #                 string_index = total_phase[index]                                # if add_phase[k] and total_phase[j] is true, it means that current phase is j * pi/2 and k * pi / 2 phase has to be added
    #                                                                      # new_phase = (j + k) * (pi /2) modulo 2*pi  => new_phase = ((j + k) mod 4 ) * pi/2
    #                                                                      # the subsequent loop ensures that the (j + k) % 4 index is set to true when there is any such pair (j, k) such that add_phase[k] and total_phase[j] is true
    #                 for j in range(0, 4):
    #                     for k in range(0, 4):
    #                         if (j + k) % 4 == index:
    #                             string_index = or_string(string_index, and_string(total_phase[j], add_phase[k]))
                    
    #                 temp_phase[index] = string_index
    #             total_phase = temp_phase
    #         qubit_states[gate[1][2]] = toffoli_string(qubit_states[gate[1][0]], qubit_states[gate[1][1]], qubit_states[gate[1][2]])
    # print(total_phase)
    # bdd_exprs = [bdd.add_expr(total_phase[i]) for i in range(0, 4)]
    return bdd_exprs

def synthesize(phase_function,bdd,qr):
    return [QuantumCircuit(qr),QuantumCircuit(qr), QuantumCircuit(qr),QuantumCircuit(qr)]


