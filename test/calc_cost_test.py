import sys
import os


sys.path.append(os.path.join('../src'))
print(sys.path)

from calc_cost   import all_toffoli, conventional_cost, toffoli_to_rtof
from sample_qc   import *

class CalcCostTests(object):
    def test_calc_cost(self):
        qc = paper_example_qc
        qr = QuantumRegister(3,'x')
        fr = QuantumRegister(1,'f')

        qc = QuantumCircuit(qr,fr)

        qc = paper_example_qc(qc,qr,fr)

        print("success")
