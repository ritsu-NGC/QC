import logging
import os
import sys
from dd.autoref import BDD
from dd import cudd
import graphviz

import pytest
from mqt.qcec import Configuration, Strategy, verify

from qiskit import *
from qiskit.circuit import classical_function, Int1



sys.path.append(os.path.join('../src'))
print(sys.path)


from circuit_synthesis import synthesize,calculate
from read_real         import readRealFile
from gen_qc            import build_qc


class SynthesisTests(object):
    def test_calc_ccx(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','f','scratch0','scratch1')

        qr = QuantumRegister(3,'x')
        qf = QuantumRegister(1,'f')
        qc = QuantumCircuit(qr,qf)
    
        qc.ccx(qr[0],qr[1],qf[0])

        #print(qc)

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('x1'),
                          bdd.add_expr('x2'),
                          bdd.add_expr('x0 & x1')]

        exp_phase_func = [bdd.add_expr('~(x0 & x1)'),
                          bdd.add_expr('x0 & x1'),
                          bdd.add_expr('False'),
                          bdd.add_expr('False')]

        act_func       = calculate(qc,bdd,'f0')
        
        assert exp_logic_func[0] == act_func[0]['x0']
        assert exp_logic_func[1] == act_func[0]['x1']
        assert exp_logic_func[2] == act_func[0]['x2']
        assert exp_logic_func[3] == act_func[0]['f0']

        assert exp_phase_func[0] == act_func[1][0]
        assert exp_phase_func[1] == act_func[1][1]
        assert exp_phase_func[2] == act_func[1][2]
        assert exp_phase_func[3] == act_func[1][3]


    def dont_test_calc_simple(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','x3','x4','scratch0','scratch1')

        qr = QuantumRegister(5,'x')
        qc = QuantumCircuit(qr)

        #qr = QuantumRegister(3,'x')
        #fr = QuantumRegister(1,'f')

        #qc = QuantumCircuit(qr,fr)
        qc.cx(qr[0],qr[1])

        qc.ccx(qr[0],qr[1],qr[2])
        qc.ccx(qr[0],qr[2],qr[1])
        qc.ccx(qr[1],qr[2],qr[3])

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('~x0 & x1 & ~x2 | ~x0 & x1 & x2 | x0 & x1 & x2 | x0 & ~x1 & x2'),
                          bdd.add_expr('~x0 & ~x1 & x2 | ~x0 & x1 & x2 | x0 & ~x1 & ~x2 | x0 & x1 & x2'),
                          bdd.add_expr('~x0 & x1 & x2 | x0 & x1 & x2')]
        
        act_func       = calculate(qc,bdd)
        assert exp_logic_func[0] == act_func[0][0]

        assert exp_logic_func[1] == act_func[0][1]

        assert exp_logic_func[2] == act_func[0][2]

        assert exp_logic_func[3] == act_func[0][3]

    def test_calc_simple(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','scratch0','scratch1')

        qr = QuantumRegister(3,'x')
        fr = QuantumRegister(1,'f')

        qc = QuantumCircuit(qr,fr)
        qc.cx(qr[0],qr[1])

        qc.ccx(qr[0],qr[1],qr[2])
        qc.ccx(qr[0],qr[2],qr[1])
        qc.ccx(qr[1],qr[2],fr[0])

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('~x0 & x1 & ~x2 | ~x0 & x1 & x2 | x0 & x1 & x2 | x0 & ~x1 & x2'),
                          bdd.add_expr('~x0 & ~x1 & x2 | ~x0 & x1 & x2 | x0 & ~x1 & ~x2 | x0 & x1 & x2'),
                          bdd.add_expr('~x0 & x1 & x2 | x0 & x1 & x2')]
        exp_phase_func = [bdd.add_expr('~(~x0 & x1 & x2 | x0 & x1 & x2)'),
                          bdd.add_expr('(~x0 & x1 & x2 | x0 & x1 & x2)'),
                          bdd.add_expr('False'),
                          bdd.add_expr('False')]
        
        act_func       = calculate(qc,bdd,'f0')
        assert exp_logic_func[0] == act_func[0]['x0']
        assert exp_logic_func[1] == act_func[0]['x1']
        assert exp_logic_func[2] == act_func[0]['x2']
        assert exp_logic_func[3] == act_func[0]['f0']

        assert exp_phase_func[0] == act_func[1][0]
        assert exp_phase_func[1] == act_func[1][1]
        assert exp_phase_func[2] == act_func[1][2]
        assert exp_phase_func[3] == act_func[1][3]
        
    def test_paper_example(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','scratch0','scratch1')

        qr = QuantumRegister(3,'x')
        fr = QuantumRegister(1,'f')

        qc = QuantumCircuit(qr,fr)

        qc = paper_example_qc(qc,qr,fr)
        exp_phase_function = []

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('x1'),
                          bdd.add_expr('x2'),
                          bdd.add_expr('~x0 & ~x1 & x2 | ~x0 & x1 & ~x2 | x0 & ~x1 & ~x2 | x0 & x1 & x2')]

        exp_phase_func = [bdd.add_expr('False'),
                          bdd.add_expr('~x0 & ~x1 & x2'),
                          bdd.add_expr('False'),
                          bdd.add_expr('~x0 & x1 & ~x2| x0 & ~x1 & ~x2 | x0 & x1 & x2')]
        exp_phase_func[0] = ~(exp_phase_func[1] | exp_phase_func[2] | exp_phase_func[3])

        act_func = calculate(qc,bdd,'f0')

        assert exp_logic_func[0] == act_func[0]['x0']
        assert exp_logic_func[1] == act_func[0]['x1']
        assert exp_logic_func[2] == act_func[0]['x2']
        assert exp_logic_func[3] == act_func[0]['f0']
        
        assert exp_phase_func[0] == act_func[1][0]
        assert exp_phase_func[1] == act_func[1][1]
        assert exp_phase_func[2] == act_func[1][2]
        assert exp_phase_func[3] == act_func[1][3]

    def test_read_paper_example(self):
        qc_args = readRealFile('paper_example.real')
        qc      = build_qc(qc_args)

        qr = QuantumRegister(3,'x')
        fr = QuantumRegister(1,'f')

        exp_qc = QuantumCircuit(qr,fr)

        exp_qc = paper_example_qc(qc,qr,fr)
        compare_qc(qc,exp_qc)
        
        assert result.equivalence != Equivalence.equivalent

    def dont_test_paper_example(self):
        qr = QuantumRegister(5, 'x')

        #Declare BDDs
        bdd = BDD()
        bdd.declare('x1','x2','x3','f','aux1')
        phase_function = []
        phase_function.append(bdd.add_expr('False'))
        phase_function.append(bdd.add_expr('False'))
        phase_function.append(bdd.add_expr(r'x1 & x2 & !x3'))
        phase_function.append(bdd.add_expr('False')) #DCDEBUG Come back to this later

        
        qc_exp   = QuantumCircuit(qr)
        qc_exp.x(qr[1])
        qc_exp.ccx(qr[0],qr[1],qr[3])
        qc_exp.ccx(qr[2],qr[3],qr[4])
        qc_inv   = qc_exp.inverse()
        qc_exp.s(qr[4])
        qc_exp.s(qr[4])
        qc_exp   = qc_exp.compose(qc_inv)

        qc_act_arr      = synthesize(phase_function,bdd,qr)

        qc_act          = qc_act_arr[2] #DCDEBUG for now only debug the pi case

        config          = Configuration()
        config.strategy = Strategy.compilationflow

        result          = verify(qc_exp,qc_act,config)

        print(result)
        print(str(result.equivalence))
        
        assert str(result.equivalence) == "Equivalence.equivalent", (result)

def paper_example_qc(qc,qr,fr):
        #Sousai paper Fig 4
        qc.cx(qr[0],qr[1])

        qc.ccx(qr[0],qr[1],qr[2]) #g1
        qc.ccx(qr[0],qr[2],qr[1]) #g2
        qc.ccx(qr[1],qr[2],fr[0]) #g3
        qc.ccx(qr[2],qr[1],qr[0]) #g4
        qc.ccx(qr[0],qr[2],fr[0]) #g5
        qc.ccx(qr[0],qr[1],fr[0]) #g6

        qc.cx(qr[1],qr[2])        #g7
        qc.cx(qr[2],qr[0])        #g8

        qc.ccx(qr[0],qr[2],qr[1])
        qc.ccx(qr[1],qr[2],fr[0])
        qc.ccx(qr[0],qr[2],fr[0])
        qc.ccx(qr[0],qr[1],fr[0])

        #reverse input
        qc.ccx(qr[0],qr[2],qr[1])        
        qc.cx(qr[2],qr[0])        
        qc.cx(qr[1],qr[2])
        qc.ccx(qr[2],qr[1],qr[0])
        qc.ccx(qr[0],qr[2],qr[1])
        qc.ccx(qr[0],qr[1],qr[2])
        qc.cx(qr[0],qr[1])
        return qc

def compare_qc(qc2,qc):
    config          = Configuration()
    config.strategy = Strategy.compilationflow
    
    result          = verify(qc2,qc,config)
    return result
