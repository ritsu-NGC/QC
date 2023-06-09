import logging
import os
import sys
from dd.autoref import BDD
from dd import cudd
import graphviz
import qiskit.quantum_info as qi #DCDEBUG
import numpy

import pytest
# from mqt.qcec import Configuration, Strategy, verify,Equivalence
from mqt.qcec import Configuration, verify


from qiskit import *
#from qiskit.circuit.classicalfunction import classical_function, Int1



sys.path.append(os.path.join('../src'))
print(sys.path)

from circuit_to_logic  import convert_rtof
from circuit_synthesis import synthesize,calculate, get_output, get_constants,gen_rev_qc
from read_real         import readRealFile
from gen_qc            import build_qc
from circuit_to_logic  import retrieve_gates
from sample_qc         import *
import calc_cost
import time

class SynthesisTests(object):
    def test_calc_ccx(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','f0','scratch0','scratch1')

        qr = QuantumRegister(3,'x')
        qf = QuantumRegister(1,'f')
        qc = QuantumCircuit(qr,qf)

        qc.ccx(qr[0],qr[1],qf[0])

        #print(qc)

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('x1'),
                          bdd.add_expr('x2'),
                          bdd.add_expr('~(x0 & x1)')]

        exp_phase_func = [bdd.add_expr('~(x0 & ~x1)'),
                          bdd.add_expr('False'),
                          bdd.add_expr('x0 & ~x1'),
                          bdd.add_expr('False')]
        outputs = get_output(qc, '111-')
        constants = get_constants(qc, '---1')
        act_func       = calculate(qc,bdd,outputs, constants)

        assert exp_logic_func[0] == act_func[0]['x0']
        assert exp_logic_func[1] == act_func[0]['x1']
        assert exp_logic_func[2] == act_func[0]['x2']
        assert exp_logic_func[3] == act_func[0]['f0']

        assert exp_phase_func[0] == act_func[1][0]
        assert exp_phase_func[1] == act_func[1][1]
        assert exp_phase_func[2] == act_func[1][2]
        assert exp_phase_func[3] == act_func[1][3]

    def test_calc_mcx(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','f0')

        qr = QuantumRegister(3,'x')
        qf = QuantumRegister(1,'f')
        qc = QuantumCircuit(qr,qf)

        qc.mcx([qr[0],qr[1],qr[2]],[qf[0]])

        print(qc)

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('x1'),
                          bdd.add_expr('x2'),
                          bdd.add_expr('f0 ^ (x0 & x1 & x2)')]

        exp_phase_func = [bdd.add_expr('False'),
                          bdd.add_expr('False'),
                          bdd.add_expr('f0 & (x0 & x1 & ~x2)'),
                          bdd.add_expr('False')]
        exp_phase_func[0] = ~exp_phase_func[2]
        outputs = get_output(qc, '111-')
        constants = get_constants(qc, '----')
        act_func       = calculate(qc,bdd,outputs, constants)

#        act_func       = calculate(qc,bdd,["f0"],{"f0":0})

        assert exp_logic_func[0] == act_func[0]['x0']
        assert exp_logic_func[1] == act_func[0]['x1']
        assert exp_logic_func[2] == act_func[0]['x2']
        assert exp_logic_func[3] == act_func[0]['f0']

        assert exp_phase_func[0] == act_func[1][0]
        assert exp_phase_func[1] == act_func[1][1]
        assert exp_phase_func[2] == act_func[1][2]
        assert exp_phase_func[3] == act_func[1][3]

    def test_rev_ccx(self):
        x  = QuantumRegister(3,'x')
        qc = QuantumCircuit(x)
        
        qc.cx(x[0],x[1])
        qc.cx(x[1],x[2])
        act_qc = gen_rev_qc(qc,["x1"])
        print("DCDEBUG")
        print(act_qc.draw())
        raise Error

    def test_calc_mcx_decompose(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','f0', 'z0')

        qr = QuantumRegister(3,'x')
        qf = QuantumRegister(1,'f')
        ancilla = QuantumRegister(1,'z')
        qc = QuantumCircuit(qr,qf,ancilla)

        qc.mcx([qr[0],qr[1],qr[2]],[qf[0]])

        print(qc)

        outputs = get_output(qc, '111-1')
        constants = get_constants(qc, '----0')
        act_func       = calculate(qc,bdd,outputs, constants)

        qr2 = QuantumRegister(3,'x')
        qf2 = QuantumRegister(1,'f')
        ancilla2 = QuantumRegister(1,'z')
        qc2 = QuantumCircuit(qr2,qf2,ancilla2)
        qc2.ccx(qr[0], qr[1], ancilla[0])
        qc2.ccx(ancilla[0], qr[2], qf[0])
        qc2.ccx(qr[0], qr[1], ancilla[0])
        print(qc2)
        cmp_func       = calculate(qc2,bdd,outputs, constants)

        assert cmp_func[0]['x0'] == act_func[0]['x0']
        assert cmp_func[0]['x1']  == act_func[0]['x1']
        assert cmp_func[0]['x2']  == act_func[0]['x2']
        assert cmp_func[0]['f0']  == act_func[0]['f0']

        assert cmp_func[1][0] == act_func[1][0]
        assert cmp_func[1][1] == act_func[1][1]
        assert cmp_func[1][2] == act_func[1][2]
        assert cmp_func[1][3] == act_func[1][3]

    def test_calc_simple(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','f0', 'scratch0','scratch1')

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
                          bdd.add_expr('~(~x0 & x1 & x2 | x0 & x1 & x2)')]
        exp_phase_func = [bdd.add_expr('~((~x0 & x1 & ~x2) | (x0 & ~x1 & x2))'),
                          bdd.add_expr('False'),
                          bdd.add_expr('(~x0 & x1 & ~x2) | (x0 & ~x1 & x2)'),
                          bdd.add_expr('False')]
        outputs = get_output(qc, '111-')
        constants = get_constants(qc, '---1')
        act_func       = calculate(qc,bdd, outputs, constants)
        #act_func       = calculate(qc,bdd,{'f0':0})

        assert exp_logic_func[0] == act_func[0]['x0']
        assert exp_logic_func[1] == act_func[0]['x1']
        assert exp_logic_func[2] == act_func[0]['x2']
        assert exp_logic_func[3] == act_func[0]['f0']

        assert exp_phase_func[0] == act_func[1][0]
        assert exp_phase_func[1] == act_func[1][1]
        assert exp_phase_func[2] == act_func[1][2]
        assert exp_phase_func[3] == act_func[1][3]

    def test_replace_paper_example(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','f0', 'scratch0','scratch1')

        qr = QuantumRegister(3,'x')
        fr = QuantumRegister(1,'f')

        qc = QuantumCircuit(qr,fr)

        qc = paper_example_qc(qc,qr,fr)

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('x1'),
                          bdd.add_expr('x2'),
                          bdd.add_expr('~x0 & ~x1 & x2 | ~x0 & x1 & ~x2 | x0 & ~x1 & ~x2 | x0 & x1 & x2')]

        exp_phase_func = [bdd.add_expr('~((~x0 & x1 & ~x2) | (x0 & ~x1 & ~x2) | (x0 & x1 & x2))'),
                          bdd.add_expr('False'),
                          bdd.add_expr('(~x0 & x1 & ~x2) | (x0 & ~x1 & ~x2) | (x0 & x1 & x2)'),
                          bdd.add_expr('False')]

        outputs = get_output(qc, '111-')
        constants = get_constants(qc, '---0')
        act_func = calculate(qc,bdd,outputs, constants)
        act_qc   = convert_rtof(qc)

        result = compare_qc(qc,act_qc)
        print(act_qc.draw())
        assert str(result.equivalence) != "equivalent"

    def test_paper_example(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','f0','scratch0','scratch1')

        qr = QuantumRegister(3,'x')
        fr = QuantumRegister(1,'f')

        qc = QuantumCircuit(qr,fr)

        qc = paper_example_qc(qc,qr,fr)

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('x1'),
                          bdd.add_expr('x2'),
                          bdd.add_expr('~x0 & ~x1 & x2 | ~x0 & x1 & ~x2 | x0 & ~x1 & ~x2 | x0 & x1 & x2')]

        exp_phase_func = [bdd.add_expr('~(x1 & ~x0)'),
                          bdd.add_expr('False'),
                          bdd.add_expr('x1 & ~x0'),
                          bdd.add_expr('False')]


        outputs = get_output(qc, '111-')
        constants = get_constants(qc, '---0')
        act_func = calculate(qc,bdd,outputs, constants)

        assert exp_logic_func[0] == act_func[0]['x0']
        assert exp_logic_func[1] == act_func[0]['x1']
        assert exp_logic_func[2] == act_func[0]['x2']
        assert exp_logic_func[3] == act_func[0]['f0']
        print("DCDEBUG Exp")
        print(list(bdd.pick_iter(exp_phase_func[0])))
        print("DCDEBUG Act")
        print(list(bdd.pick_iter(act_func[1][0])))
        print("DCDEBUG Act2")
        print(list(bdd.pick_iter(act_func[1][2])))
        assert exp_phase_func[0] == act_func[1][0]
        assert exp_phase_func[1] == act_func[1][1]
        assert exp_phase_func[2] == act_func[1][2]
        assert exp_phase_func[3] == act_func[1][3]

    def test_no_alt_paper_example(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','f0','scratch0','scratch1')

        qr = QuantumRegister(3,'x')
        fr = QuantumRegister(1,'f')

        qc = QuantumCircuit(qr,fr)

        qc = paper_example_qc(qc,qr,fr)

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('x1'),
                          bdd.add_expr('x2'),
                          bdd.add_expr('~x0 & ~x1 & x2 | ~x0 & x1 & ~x2 | x0 & ~x1 & ~x2 | x0 & x1 & x2')]

        exp_phase_func = [bdd.add_expr('~((~x0 & x1 & ~x2) | (x0 & ~x1 & ~x2) | (x0 & x1 & x2))'),
                          bdd.add_expr('False'),
                          bdd.add_expr('(~x0 & x1 & ~x2) | (x0 & ~x1 & ~x2) | (x0 & x1 & x2)'),
                          bdd.add_expr('False')]


        outputs = get_output(qc, '111-')
        constants = get_constants(qc, '---0')
        act_func = calculate(qc,bdd,outputs, constants,alt_rtof=0)

        assert exp_logic_func[0] == act_func[0]['x0']
        assert exp_logic_func[1] == act_func[0]['x1']
        assert exp_logic_func[2] == act_func[0]['x2']
        assert exp_logic_func[3] == act_func[0]['f0']
        # print("DCDEBUG Exp")
        # print(list(bdd.pick_iter(exp_phase_func[0])))
        # print("DCDEBUG Act")
        # print(list(bdd.pick_iter(act_func[1][0])))
        # print("DCDEBUG Act2")
        print(list(bdd.pick_iter(act_func[1][2])))
        assert exp_phase_func[0] == act_func[1][0]
        assert exp_phase_func[1] == act_func[1][1]
        assert exp_phase_func[2] == act_func[1][2]
        assert exp_phase_func[3] == act_func[1][3]

    def test_standard_paper_example(self):
        bdd = cudd.BDD()
        bdd.declare('x0','x1','x2','f0','scratch0','scratch1')

        qr = QuantumRegister(3,'x')
        fr = QuantumRegister(1,'f')

        qc = QuantumCircuit(qr,fr)

        qc = paper_example_qc(qc,qr,fr)

        exp_logic_func = [bdd.add_expr('x0'),
                          bdd.add_expr('x1'),
                          bdd.add_expr('x2'),
                          bdd.add_expr('~x0 & ~x1 & x2 | ~x0 & x1 & ~x2 | x0 & ~x1 & ~x2 | x0 & x1 & x2')]

        exp_phase_func = [bdd.add_expr('~((x0 & ~x1 & ~x2) | (~x0 & x1 & ~x2) | (~x0 & ~x1 & x2) | (x0 & x1 & x2))'),
                          bdd.add_expr('~x0 & ~x1 & x2'),
                          bdd.add_expr('False'),
                          bdd.add_expr('(~x0 & x1 & ~x2) | (x0 & ~x1 & ~x2) | (x0 & x1 & x2)')]


        outputs = get_output(qc, '111-')
        constants = get_constants(qc, '---0')
        act_func = calculate(qc,bdd,outputs, constants,standard=1)

        assert exp_logic_func[0] == act_func[0]['x0']
        assert exp_logic_func[1] == act_func[0]['x1']
        assert exp_logic_func[2] == act_func[0]['x2']
        assert exp_logic_func[3] == act_func[0]['f0']

        assert exp_phase_func[0] == act_func[1][0]
        assert exp_phase_func[1] == act_func[1][1]
        assert exp_phase_func[2] == act_func[1][2]
        assert exp_phase_func[3] == act_func[1][3]

    '''
    def test_read_paper_example(self): ### not exist paper example ###
        qc_args = readRealFile('paper_example.real')
        qc      = build_qc(qc_args)

        qr = QuantumRegister(3,'x')
        fr = QuantumRegister(1,'f')

        exp_qc = QuantumCircuit(qr,fr)

        exp_qc = paper_example_qc(qc,qr,fr)
        compare_qc(qc,exp_qc)

        assert result.equivalence != Equivalence.equivalent
    '''
    def test_gen_paper_example(self):   ### future work ###
        qr = QuantumRegister(3, 'x')
        qf = QuantumRegister(1, 'f')
        qp = QuantumRegister(4, 'p')
        qc_exp   = QuantumCircuit(qr,qf,qp)
        #qc_exp   = QuantumCircuit(qr,qf)
        qc_exp   = paper_example_qc(qc_exp,qr,qf)
        # qc_exp.x(qr[1])
        # qc_exp.ccx(qr[0],qr[1],qr[2])
        # qc_exp.ccx(qr[2],qr[3],qf[0])
        # qc_inv   = qc_exp.inverse()
        # qc_exp.s(qf[0])
        # qc_exp.s(qf[0])
        # qc_exp   = qc_exp.compose(qc_inv)

#        qc_act_arr      = synthesize(qc_exp,["f0"],[qr,qf])

#        qc_act          = qc_act_arr[2] #DCDEBUG for now only debug the pi case
        outputs = get_output(qc_exp, '111-1111')
        constants = get_constants(qc_exp, '---00000')
        qc_act          = synthesize(qc_exp,outputs,[qr,qf],constants)[0]
#        qc_act          = synthesize(qc_exp,["f0"],[qr,qf],{"f0":0})

        config          = Configuration()
        # config.strategy = Strategy.compilationflow
        # print(type(qi.Operator(qc_act).data)        )
        # numpy.set_printoptions(threshold=sys.maxsize)
        # print(qi.Operator(qc_act).data)
        result          = verify(qc_exp,qc_act,config)

        # ggp             = qc_act.compose(qc_exp.inverse())
        # matid           = qc_exp.copy().clear()
        # print(matid)
        # result_ggp      = verify(ggp,matid,config)
        #result_ggp      = verify(ggp,matid)

        # print(result)
        # print(str(result.equivalence))
        print('qc_act')
        print(qc_act.draw())
        # print('qc_exp')
        # print(qc_exp.draw())

        # print("DCDEBUG ggp")
        # print(ggp.draw())

        # assert str(result_ggp.equivalence) == "Equivalence.equivalent", (result_ggp)
        assert str(result.equivalence) == "equivalent", (result)

    def test_gen_standard_paper_example(self):   ### future work ###
        qr = QuantumRegister(3, 'x')
        qf = QuantumRegister(1, 'f')
        qp = QuantumRegister(4, 'p')
        qc_exp   = QuantumCircuit(qr,qf,qp)
        #qc_exp   = QuantumCircuit(qr,qf)
        qc_exp   = paper_example_qc(qc_exp,qr,qf)
        # qc_exp.x(qr[1])
        # qc_exp.ccx(qr[0],qr[1],qr[2])
        # qc_exp.ccx(qr[2],qr[3],qf[0])
        # qc_inv   = qc_exp.inverse()
        # qc_exp.s(qf[0])
        # qc_exp.s(qf[0])
        # qc_exp   = qc_exp.compose(qc_inv)

#        qc_act_arr      = synthesize(qc_exp,["f0"],[qr,qf])

#        qc_act          = qc_act_arr[2] #DCDEBUG for now only debug the pi case
        outputs = get_output(qc_exp, '111-1111')
        constants = get_constants(qc_exp, '---00000')
        qc_act          = synthesize(qc_exp,outputs,[qr,qf],constants,standard=1)[0]
#        qc_act          = synthesize(qc_exp,["f0"],[qr,qf],{"f0":0})

        config          = Configuration()
        # config.strategy = Strategy.compilationflow
        # print(type(qi.Operator(qc_act).data)        )
        # numpy.set_printoptions(threshold=sys.maxsize)
        # print(qi.Operator(qc_act).data)
        result          = verify(qc_exp,qc_act,config)

        # ggp             = qc_act.compose(qc_exp.inverse())
        # matid           = qc_exp.copy().clear()
        # print(matid)
        # result_ggp      = verify(ggp,matid,config)
        #result_ggp      = verify(ggp,matid)

        # print(result)
        # print(str(result.equivalence))
        print('qc_act')
        print(qc_act.draw())
        # print('qc_exp')
        # print(qc_exp.draw())

        # print("DCDEBUG ggp")
        # print(ggp.draw())

        # assert str(result_ggp.equivalence) == "Equivalence.equivalent", (result_ggp)
        assert str(result.equivalence) == "equivalent", (result)

    def test_gen_existing_paper_example(self):   ### future work ###
        qr = QuantumRegister(3, 'x')
        qf = QuantumRegister(1, 'f')
        qp = QuantumRegister(4, 'p')
        qc_exp   = QuantumCircuit(qr,qf,qp)
        #qc_exp   = QuantumCircuit(qr,qf)
        qc_exp   = paper_example_qc(qc_exp,qr,qf)
        # qc_exp.x(qr[1])
        # qc_exp.ccx(qr[0],qr[1],qr[2])
        # qc_exp.ccx(qr[2],qr[3],qf[0])
        # qc_inv   = qc_exp.inverse()
        # qc_exp.s(qf[0])
        # qc_exp.s(qf[0])
        # qc_exp   = qc_exp.compose(qc_inv)

#        qc_act_arr      = synthesize(qc_exp,["f0"],[qr,qf])

#        qc_act          = qc_act_arr[2] #DCDEBUG for now only debug the pi case
        outputs = get_output(qc_exp, '111-1111')
        constants = get_constants(qc_exp, '---00000')
        qc_act          = synthesize(qc_exp,outputs,[qr,qf],constants,standard=0,alt_rtof=0)[0]
#        qc_act          = synthesize(qc_exp,["f0"],[qr,qf],{"f0":0})

        config          = Configuration()
        # config.strategy = Strategy.compilationflow
        # print(type(qi.Operator(qc_act).data)        )
        # numpy.set_printoptions(threshold=sys.maxsize)
        # print(qi.Operator(qc_act).data)
        result          = verify(qc_exp,qc_act,config)

        # ggp             = qc_act.compose(qc_exp.inverse())
        # matid           = qc_exp.copy().clear()
        # print(matid)
        # result_ggp      = verify(ggp,matid,config)
        #result_ggp      = verify(ggp,matid)

        # print(result)
        # print(str(result.equivalence))
        print('qc_act')
        print(qc_act.draw())
        # print('qc_exp')
        # print(qc_exp.draw())

        # print("DCDEBUG ggp")
        # print(ggp.draw())

        # assert str(result_ggp.equivalence) == "Equivalence.equivalent", (result_ggp)
        assert str(result.equivalence) == "equivalent", (result)

    def test_gen_two_bit_add(self): ### future work ###
        x  = QuantumRegister(2, 'x')
        y  = QuantumRegister(2, 'y')
        s  = QuantumRegister(3, 's')
        qp = QuantumRegister(4, 'p')
        qc_exp   = two_bit_add_qc(x,y,s)
        outputs = get_output(qc_exp, '1111---')
        constants = get_constants(qc_exp, '----000')
        qc_act          = synthesize(qc_exp,outputs,[], constants)[0]

        config          = Configuration()
        # config.strategy = Strategy.compilationflow

        result          = verify(qc_exp,qc_act,config)
        #result          = verify(qc_exp,qc_act)
        ggp             = qc_act.compose(qc_exp.inverse())
        # print("DCDEBUG ggp")
        # print(ggp.draw())
        # matid           = qc_exp.copy().clear()
        # result_ggp      = verify(ggp,matid,config)
        # print(result)
        # print(str(result.equivalence))
        # print('qc_act')
        # print(qc_act.draw())
        # #assert(qc_act == False)
        # print('qc_exp')
        # print(qc_exp.draw())
        # assert str(result_ggp.equivalence) == "Equivalence.equivalent", (result_ggp)
        assert str(result.equivalence) == "equivalent", (result)


    def test_two_bit_add_calc(self):
        x  = QuantumRegister(2, 'x')
        y  = QuantumRegister(2, 'y')
        s  = QuantumRegister(3, 's')
        fr = QuantumRegister(3, 'f')
        qc = two_bit_add_qc (x,y,fr)

        #Declare BDDs
        bdd = BDD()
        bdd.declare('x0','x1','y0','y1','f0','f1','f2')

        exp_logic_func = {}
        exp_logic_func['x0'] = bdd.add_expr('x0')
        exp_logic_func['x1'] = bdd.add_expr('x1')
        exp_logic_func['y0'] = bdd.add_expr('y0')
        exp_logic_func['y1'] = bdd.add_expr('y1')
        exp_logic_func['f0'] = bdd.add_expr('x0 ^ y0')
        exp_logic_func['f1'] = bdd.add_expr('x1 ^ y1 ^ (x0 & y0)')
        exp_logic_func['f2'] = bdd.add_expr('(x1 & y1) | (x1 & x0 & y0) | (y1 & x0 & y0)')

        outputs = get_output(qc, '1111---')
        constants = get_constants(qc, '----000')
        act_func = calculate(qc,bdd,outputs, constants)
        assert exp_logic_func['x0'] == act_func[0]['x0']
        assert exp_logic_func['x1'] == act_func[0]['x1']
        assert exp_logic_func['y0'] == act_func[0]['y0']
        assert exp_logic_func['y1'] == act_func[0]['y1']
        assert exp_logic_func['f0'] == act_func[0]['f0']
        assert exp_logic_func['f1'] == act_func[0]['f1']
        assert exp_logic_func['f2'] == act_func[0]['f2']

    def test_alu3_200(self):
        filename         = "../real/alu3_200.real"
        qc_args          = readRealFile(filename)
        constants_string = qc_args['constants']
        garbage_string   = qc_args['garbage']
        qc               = build_qc(qc_args)
        outputs          = get_output(qc, garbage_string)
        constants        = get_constants(qc, constants_string)

        t = calc_cost.all_toffoli(qc)

        c = calc_cost.conventional_cost(qc, outputs)

        r = calc_cost.toffoli_to_rtof(qc)
        start = time.time()
        phase_qc = synthesize(qc, outputs, [], constants)[0]
        end = time.time()
        added = float('inf')
        if phase_qc != False:
            added = min(added, calc_cost.toffoli_to_rtof(phase_qc) *2)
        else:
            added = 0




