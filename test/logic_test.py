import logging
import os
import sys
from dd.autoref import BDD
import graphviz

import pytest
from dd import cudd
from qiskit import QuantumCircuit
from qiskit.circuit import classical_function,  Int1

sys.path.append(os.path.join('../src'))
print(sys.path)


from circuit_to_logic import *

class CircuitToLogicTests(object):

    def dont_test_and(self):
        bdd = cudd.BDD()
        bdd.declare('q0','q1')

        assert and_bdd(bdd.add_expr('True'), bdd.add_expr('True')) == bdd.add_expr('True')
        assert and_bdd(bdd.add_expr('True'), bdd.add_expr('False')) == bdd.add_expr('False')
        assert and_bdd(bdd.add_expr('False'), bdd.add_expr('True')) == bdd.add_expr('False')
        assert and_bdd(bdd.add_expr('False'), bdd.add_expr('False')) == bdd.add_expr('False')
        assert and_bdd(bdd.add_expr('False'), bdd.add_expr('q0')) == bdd.add_expr('False')
        assert and_bdd(bdd.add_expr('q0'), bdd.add_expr('False')) == bdd.add_expr('False')
        assert and_bdd(bdd.add_expr('q0'), bdd.add_expr('q1')) == bdd.add_expr('( q0 /\\ q1 )')

    def dont_test_or(elf):
        bdd = cudd.BDD()
        bdd.declare('q0','q1')

        assert or_bdd(bdd.add_expr('True'), bdd.add_expr('True')) == bdd.add_expr('True')
        assert or_bdd(bdd.add_expr('True'), bdd.add_expr('False')) == bdd.add_expr('True')
        assert or_bdd(bdd.add_expr('False'), bdd.add_expr('True')) == bdd.add_expr('True')
        assert or_bdd(bdd.add_expr('False'), bdd.add_expr('False')) == bdd.add_expr('False')
        assert or_bdd(bdd.add_expr('False'), bdd.add_expr('q0')) == bdd.add_expr('q0')
        assert or_bdd(bdd.add_expr('q0'), bdd.add_expr('False')) == bdd.add_expr('q0')
        assert or_bdd(bdd.add_expr('q0'), bdd.add_expr('q1')) == bdd.add_expr('( q0 \\/ q1 )')


    def dont_test_not(self):
        bdd = cudd.BDD()
        bdd.declare('q0')

        qc = QuantumCircuit(1)
        qc.x(0)

        bdd_exp_list = []
        bdd_exp_list.append(bdd.add_expr(r'~q0'))

        bdd_act_list = get_qc_bdd(qc,bdd)

        for i in range(len(bdd_exp_list)):
            assert bdd_exp_list[i] == bdd_act_list[i], (bdd_exp_list[i],bdd_act_list[i])
        


    def dont_test_cnot(self):
        bdd = cudd.BDD()
        bdd.declare('q0','q1')

        qc = QuantumCircuit(2)
        qc.cx(0,1)

        bdd_exp_list = []
        bdd_exp_list.append(bdd.add_expr(r'q0'))
        bdd_exp_list.append(bdd.add_expr(r"( ( ~q0 ) /\ q1 ) \/ ( q0 /\ ~q1 )"))

        bdd_act_list = get_qc_bdd(qc,bdd)
        for i in range(len(bdd_exp_list)):
            assert bdd_exp_list[i] == bdd_act_list[i], (bdd_exp_list[i], bdd_act_list[i])
        

    def dont_test_mct(self):
        bdd = cudd.BDD()
        bdd.declare('q0','q1','q2')

        qc = QuantumCircuit(3)
        qc.ccx(0,1,2)

        bdd_exp_list = []
        bdd_exp_list.append(bdd.add_expr(r'q0'))
        bdd_exp_list.append(bdd.add_expr(r'q1'))
        bdd_exp_list.append(bdd.add_expr(r"(~q2 /\ (q0 /\ q1) ) \/ ( ( q2 /\ ~(q0 /\ q1 ) ) )"))

        bdd_act_list = get_qc_bdd(qc,bdd)
        for i in range(len(bdd_exp_list)):
            assert bdd_exp_list[i] == bdd_act_list[i], (bdd_exp_list[i], bdd_act_list[i])

    def dont_test_mpmct(self):
        bdd = cudd.BDD()
        bdd.declare('q0','q1','q2','q3')

        @classical_function
        def mpmct(q0: Int1, q1: Int1, q2: Int1) -> Int1:
            return (not q0 and q1 and q2)
        
        qc = mpmct.synth()

        bdd_exp_list = []
        bdd_exp_list.append(bdd.add_expr(r'q0'))
        bdd_exp_list.append(bdd.add_expr(r'q1'))
        bdd_exp_list.append(bdd.add_expr(r'q2'))
        bdd_exp_list.append(bdd.add_expr(r"~q0 & q1 & q2"))

        bdd_act_list = get_qc_bdd(qc,bdd)

        for i in range(len(bdd_exp_list)):
            assert bdd_exp_list[i] == bdd_act_list[i], (bdd_exp_list[i], bdd_act_list[i])

            
    def dont_test_circ(self):
        # example Qiskit Circuit
        bdd = cudd.BDD()
        bdd.declare('q0','q1','q2')

        qc = QuantumCircuit(3)
        qc.x(1)
        qc.cx(0, 1)

        bdd_exp_list = []
        bdd_exp_list.append(bdd.add_expr(r' q0'))
        bdd_exp_list.append(bdd.add_expr(r"( ( q0 ) /\ q1 ) \/ ( ~q0 /\ ~q1 )"))
        bdd_exp_list.append(bdd.add_expr(r'q2'))

        bdd_act_list = get_qc_bdd(qc,bdd)

        for i in range(len(bdd_exp_list)):
            assert bdd_exp_list[i] == bdd_act_list[i], (bdd_exp_list[i], bdd_act_list[i])

        


