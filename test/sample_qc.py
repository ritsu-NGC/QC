from qiskit import *
from mqt.qcec import Configuration, verify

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
    qc.barrier()
    qc.ccx(qr[0],qr[2],qr[1])
    qc.cx(qr[2],qr[0])
    qc.cx(qr[1],qr[2])
    qc.ccx(qr[2],qr[1],qr[0])
    qc.ccx(qr[0],qr[2],qr[1])
    qc.ccx(qr[0],qr[1],qr[2])
    qc.cx(qr[0],qr[1])
    return qc

def compare_qc(qc2,qc):
    # config          = Configuration()
    # config.strategy = Strategy.compilationflow

    # result          = verify(qc2,qc,config)
    result          = verify(qc2,qc)
    return result

def two_bit_add_qc(x,y,fr):
    qc_out = QuantumCircuit(x,y,fr)

    qc_out.ccx(x[0],y[0],fr[1])
    qc_out.cx (x[0],y[0])
    qc_out.ccx(y[0],fr[0],fr[1])
    qc_out.cx (y[0],fr[0])

    qc_out.ccx(x[1],y[1],fr[2])
    qc_out.cx (x[1],y[1])
    qc_out.ccx(y[1],fr[1],fr[2])
    qc_out.cx (y[1],fr[1])

    #reverse
    qc_out.barrier()
    qc_out.cx (x[1],y[1])
    qc_out.cx (x[0],y[0])

    return qc_out

def eight_bit_add_qc(x,y,cout,fr):
    qc_out = QuantumCircuit(x,y,cout,fr)

    qc.ccx(x[0],y[0],fr[1])
    qc.cx (x[0],y[0])
    qc.ccx(y[0],fr[0],fr[1])
    qc.cx (y[0],fr[0])

    qc.ccx(x[1],y[1],fr[2])
    qc.cx (x[1],y[1])
    qc.ccx(y[1],fr[1],fr[2])
    qc.cx (y[1],fr[1])

    qc.ccx(x[2],y[2],fr[3])
    qc.cx (x[2],y[2])
    qc.ccx(y[2],fr[2],fr[3])
    qc.cx (y[2],fr[2])

    qc.ccx(x[3],y[3],fr[4])
    qc.cx (x[3],y[3])
    qc.ccx(y[3],fr[3],fr[4])
    qc.cx (y[3],fr[3])

    qc.ccx(x[4],y[4],fr[5])
    qc.cx (x[4],y[4])
    qc.ccx(y[4],fr[4],fr[5])
    qc.cx (y[4],fr[4])

    qc.ccx(x[5],y[5],fr[6])
    qc.cx (x[5],y[5])
    qc.ccx(y[5],fr[5],fr[6])
    qc.cx (y[5],fr[5])

    qc.ccx(x[6],y[6],fr[7])
    qc.cx (x[6],y[6])
    qc.ccx(y[6],fr[6],fr[7])
    qc.cx (y[6],fr[6])

    qc.ccx(x[7],y[7],fr[8])
    qc.cx (x[7],y[7])
    qc.ccx(y[7],fr[7],fr[8])
    qc.cx (y[7],fr[7])
