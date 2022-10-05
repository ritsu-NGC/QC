from qiskit import QuantumCircuit,QuantumRegister
from dd import cudd

#from src.circuit_to_logic import *
import logging
import os
import sys
sys.path.append(os.path.join('../src'))
# print(sys.path)

from circuit_to_logic import *

def calculate(qc,bdd,output):
    
    qubit_states = {}
    for i in range(len(qc.qubits)-1):                                      # generating qubit states
        qubit_states[qc.qubits[i].register.name + str(qc.qubits[i].index)] = bdd.add_expr(qc.qubits[i].register.name + str(qc.qubits[i].index))
    qubit_states[output] = (bdd.add_expr('False')) #出力ビットを０に初期化

    #DCDEBUG for i in range(len(qc.qubits)-1):                                      # generating qubit states
    #     qubit_states.append(bdd.add_expr('x'+str(i)))
    # qubit_states.append(bdd.add_expr('False'))

    qc_gates = retrieve_gates(qc)                                        # generating gates list
    
    total_phase = [bdd.add_expr('True'), bdd.add_expr('False'), bdd.add_expr('False'), bdd.add_expr('False')]                    # initializing total_phase, with total_phase[0] indicating that 0 phase has to be added
    for gate in qc_gates:
        print(gate)
        if gate[0] == 'cx':                                              # applying the individual gates
            qubit_states[gate[1][1]] = (qubit_states[gate[1][0]] & ~qubit_states[gate[1][1]]) | (~qubit_states[gate[1][0]] & qubit_states[gate[1][1]])
            # print('DCDEBUG qubit_states[ ' + str(gate[1][1]) + '] = ' + bdd.to_expr(qubit_states[gate[1][1]]))
        elif gate[0] == 'x':
            qubit_states[gate[1][0]] = ~qubit_states[gate[1][0]]
            #print('DCDEBUG qubit_states[ ' + str(gate[1][0]) + '] = ' + bdd.to_expr(qubit_states[gate[1][0]]))
        elif gate[0] == 'ccx':   
            if gate[1][2] == output:                                          # if the phase change is in the ancilla bit, we need to calculate it 

                add_phase = [bdd.add_expr('True'), bdd.add_expr('False'), bdd.add_expr('False'), bdd.add_expr('False')]             # initializing add_phase
                                                                       # applying and gates to check which add_phase becomes true
                add_phase[1] = qubit_states[gate[1][0]] &   qubit_states[gate[1][1]] & ~ qubit_states[gate[1][2]]
                add_phase[2] = qubit_states[gate[1][0]] & ~ qubit_states[gate[1][1]] &   qubit_states[gate[1][2]]
                add_phase[3] = qubit_states[gate[1][0]] &   qubit_states[gate[1][1]] &   qubit_states[gate[1][2]]

                add_phase[0] = ~(add_phase[1] | add_phase[2] | add_phase[3])

                tmp = total_phase[3]
                total_phase[3] = xor_node(total_phase[3],(total_phase[3] & add_phase[1]),bdd) | (add_phase[1] & total_phase[(2)])
                total_phase[2] = xor_node(total_phase[2],(total_phase[2] & add_phase[1]),bdd) | (add_phase[1] & total_phase[(1)])
                total_phase[1] = xor_node(total_phase[1],(total_phase[1] & add_phase[1]),bdd) | (add_phase[1] & total_phase[(0)])
                total_phase[0] = xor_node(total_phase[0],(total_phase[0] & add_phase[1]),bdd) | (add_phase[1] & tmp)

                tmp = total_phase[0]
                total_phase[0] = xor_node(total_phase[0],(total_phase[0] & add_phase[2]),bdd) | (add_phase[2] & total_phase[(2)])
                total_phase[2] = xor_node(total_phase[2],(total_phase[2] & add_phase[2]),bdd) | (add_phase[2] & tmp)

                tmp = total_phase[1]
                total_phase[1] = xor_node(total_phase[1],(total_phase[1] & add_phase[2]),bdd) | (add_phase[2] & total_phase[(3)])
                total_phase[3] = xor_node(total_phase[3],(total_phase[3] & add_phase[2]),bdd) | (add_phase[2] & tmp)

                tmp = total_phase[0]
                total_phase[0] = xor_node(total_phase[0],(total_phase[0] & add_phase[3]),bdd) | (add_phase[3] & total_phase[(1)])
                total_phase[1] = xor_node(total_phase[1],(total_phase[1] & add_phase[3]),bdd) | (add_phase[3] & total_phase[(2)])
                total_phase[2] = xor_node(total_phase[2],(total_phase[2] & add_phase[3]),bdd) | (add_phase[3] & total_phase[(3)])
                total_phase[3] = xor_node(total_phase[3],(total_phase[3] & add_phase[3]),bdd) | (add_phase[3] & tmp)
                    
            #qubit_states[gate[1][2]] = (qubit_states[gate[1][0]] & qubit_states[gate[1][1]] &  ~qubit_states[gate[1][2]])  | ((~qubit_states[gate[1][0]] | ~qubit_states[gate[1][1]]) &  qubit_states[gate[1][2]])
            # print('DCDEBUG qubit_states[ ' + str(gate[1][0]) + '] = ' + bdd.to_expr(qubit_states[gate[1][0]]))
            # print('DCDEBUG qubit_states[ ' + str(gate[1][1]) + '] = ' + bdd.to_expr(qubit_states[gate[1][1]]))
            qubit_states[gate[1][2]] = xor_node(qubit_states[gate[1][2]], qubit_states[gate[1][0]] & qubit_states[gate[1][1]],bdd)
            # print('DCDEBUG qubit_states[ ' + str(gate[1][2]) + '] = ' + bdd.to_expr(qubit_states[gate[1][2]]))
    return [qubit_states, total_phase]

def synthesize(phase_function,bdd,qr):
    return [QuantumCircuit(qr),QuantumCircuit(qr), QuantumCircuit(qr),QuantumCircuit(qr)]


def xor_node(node0,node1,bdd):
    # print('DCDEBUG xor node0 ' + bdd.to_expr(node0))
    # print('DCDEBUG xor node1 ' + bdd.to_expr(node1))    
    return ~node0 & node1 | node0 & ~node1
    #xor_node = bdd.add_expr('scratch0 ^ scratch1')
    #d        = dict(scratch0=node0,scratch1=node1)
    #return bdd.let(d,xor_node)
                        

# for i in [0,1,2,3]:
#     for j in [0,1,2,3]:
#         if(j % i == 0):
#             wrap_phase = j-i
#             if(wrap_phase < 0):
#                 wrap_phase = 
#                 #if(j != i):
#                 #total_phase[j] = xor_node(total_phase[j],(total_phase[i] & add_phase[j]),bdd) | (total_phase[i] & add_phase[(wrap_phase)])
#                 total_phase[j] = xor_node(total_phase[j],(total_phase[j] & add_phase[i]),bdd) | (add_phase[i] & total_phase[(wrap_phase)])
#                 print('j[' + str(i) + '] i[' + str(j) + '] ' + bdd.to_expr(total_phase[j]))
