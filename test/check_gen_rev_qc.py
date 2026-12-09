"""Check with mqt.qcec whether gen_rev_qc() keeps the outputs of a benchmark (default: sym9_317).

Usage (from test/): python -W ignore check_gen_rev_qc.py [../real_bdd/<circuit>.real]
"""
import sys

sys.path.append('../src')

from qiskit import AncillaRegister, ClassicalRegister, QuantumCircuit, QuantumRegister
from mqt.qcec import verify

from circuit_synthesis import gen_rev_qc, get_constants, get_output
from gen_qc import build_qc
from read_real import readRealFile


def gate_list(qc):
    # [(name, [line index, ...]), ...] with the target last; barriers dropped
    return [(inst.name, [qc.find_bit(q).index for q in qargs])
            for inst, qargs, _ in qc.data if inst.name != 'barrier']


def to_qiskit(gates, n_lines, constants, measured):
    anc_lines = sorted(constants)
    in_lines = [i for i in range(n_lines) if i not in constants]
    x = QuantumRegister(len(in_lines), 'x')
    anc = AncillaRegister(len(anc_lines), 'anc')     # must be the last register for qcec
    m = ClassicalRegister(len(measured), 'm')
    qc = QuantumCircuit(x, anc, m)
    qubit = {line: x[k] for k, line in enumerate(in_lines)}
    qubit.update({line: anc[k] for k, line in enumerate(anc_lines)})

    for line, value in constants.items():
        if value == 1:
            qc.x(qubit[line])
    for _, lines in gates:
        qs = [qubit[l] for l in lines]
        if len(qs) == 1:
            qc.x(qs[0])
        else:
            qc.mcx(qs[:-1], qs[-1])

    # only the output lines are measured; qcec treats unmeasured qubits as garbage (don't care)
    for k, line in enumerate(measured):
        qc.measure(qubit[line], m[k])

    return qc


def main(path):
    args = readRealFile(path)
    qc = build_qc(args)
    n = len(args['variables'])                       # build_qc adds a 4-qubit p register after these
    names = [q.register.name + str(q.index) for q in qc.qubits]
    outputs = get_output(qc, args['garbage'])
    out_lines = [names.index(o) for o in outputs]
    constants = {names.index(k): int(v) for k, v in get_constants(qc, args['constants']).items()}

    orig = gate_list(qc)
    rev = gate_list(gen_rev_qc(qc, outputs))         # same gen_rev_qc() as main.py uses
    print('%s: outputs %s, gates: original %d, after gen_rev_qc %d (+%d appended)' % (
        path, outputs, len(orig), len(rev), len(rev) - len(orig)))

    result = verify(to_qiskit(orig, n, constants, out_lines), to_qiskit(rev, n, constants, out_lines))
    print('original vs gen_rev_qc(original), output qubits only (others are garbage): %s'
          % result.equivalence)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '../real_bdd/sym9_317.real')
