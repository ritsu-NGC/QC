
from dd import autoref as _bdd

from qiskit import QuantumRegister, ClassicalRegister, QuantumCircuit
from qiskit.tools.visualization import circuit_drawer
import math
def retrieve_gates(qc):

    # Takes a QuantumCircuit object as input, and returns a list of gates in the circuit, in the order they act in the circuit.
    # Each gate is of the format (list) [(string) gateName, (list) QubitIndices]
    # The QubitIndices follow the same format as the Qiskit QuantumCircuit
    # Gates
    # 入力としてQuantumCircuitを受け取り、回路内のゲートのリストを、回路内で作用する順番に返します。
    # 各ゲートは (list) [(string) gateName, (list) QubitIndices] というフォーマットで表される。
    # QubitIndicesはQiskit QuantumCircuitと同じフォーマットに従います。
    # ゲート
    gates_list = []
    for gate in qc.data:
        temp_list = []
        temp_list.append(gate[0].name)
        qubit_list = []
        for i in range(len(gate[1])):
            qubit_list.append(gate[1][i].index)
        temp_list.append(qubit_list)
        gates_list.append(temp_list)
    return gates_list


def not_bdd(qubit):
    # Takes a qubit as input, and returns the string representation of the NOT gate on that qubit
    # Brackets are added to prevent ambiguity in the string representation of
    # the circuit
    # 入力として量子ビットを受け取り、その量子ビットのNOTゲートを文字列で表現して返す
    # 回路の文字列表現が曖昧にならないように、括弧が追加されています。
    if (qubit == 'True'):
        return 'False'
    if (qubit == 'False'):
        return 'True'
    qubit = '( ~ ' + qubit + ' )'
    return qubit


def and_bdd(qubit_one, qubit_two):
    # 入力として量子ビットを受け取り、その量子ビットのANDゲートを文字列で表現して返す
    # 回路の文字列表現が曖昧にならないように、括弧が追加されています。
    return qubit_one & qubit_two;

    # if (qubit_one == 'False') or (qubit_two == 'False'):
    #     return 'False'

    # if (qubit_one == 'True'):
    #     return qubit_two
    # if (qubit_two == 'True'):
    #     return qubit_one
    # qubit = '( ' + qubit_one + ' /\\ ' + qubit_two + ' )'

    # return qubit


def or_bdd(qubit_one, qubit_two):
    # 入力として量子ビットを受け取り、その量子ビットの OR ゲートを文字列で表現して返す
    # 回路の文字列表現が曖昧にならないように、括弧が追加されています。
    if (qubit_one == 'True') or (qubit_two == 'True'):
        return 'True'

    if (qubit_one == 'False'):
        return qubit_two
    if (qubit_two == 'False'):
        return qubit_one

    qubit = '( ' + qubit_one + ' \\/ ' + qubit_two + ' )'

    return qubit_one | qubit_two


def cnot_bdd(qubit_control, qubit_target):
    # 入力として量子ビットを受け取り、最初の量子ビットを コントロールビット、2番目の量子ビットをターゲットビットとするcnotゲートの文字列表現を返す。
    # 回路の文字列表現が曖昧にならないように括弧が追加されています。
    qubit_target = ' ( ( ~ ' + qubit_target + ' ) /\\ ' + qubit_control + \
                   ' ) \\/ ( ' + qubit_target + ' /\\ ( ~ ' + qubit_control + ' ) )'
    return qubit_target


def toffoli_bdd(qubit_control_one, qubit_control_two, qubit_target):
    # Takes a qubit as input, and returns the string representation of the Toffoli gate with first two arguments as control bits and the third as target bits
    # Brackets are added to prevent ambiguity in the string representation of
    # the circuit
    # 入力として量子ビットを受け取り、最初の2つの量子ビットを コントロールビット、3番目の量子ビットをターゲットビットとするToffoliゲートの文字列表現を返す。
    # 回路の文字列表現が曖昧にならないように括弧が追加されています。
    qubit_target = ' ( ( ~ ' + qubit_target + ' )' + ' /\\ ( ' + qubit_control_one + ' /\\ ' + qubit_control_two + ' ) ) ' + \
                   '\\/ ( ' + qubit_target + ' /\\' + ' ( ~ ( ' + qubit_control_one + ' /\\ ' + qubit_control_two + ' ) ) )'
    return qubit_target



def get_qc_bdd(qc,bdd):
    # 量子回路をbddに変換
    qubit = []
    #bdd = _bdd.BDD()

    for i in range(qc.num_qubits):
        name = "q"+str(i)
        bdd.declare(name)
        qubit.append(bdd.add_expr(name))
        # 変数としての量子ビット、変数宣言
    gate_list = retrieve_gates(qc)  # すべてのゲート情報を取得
    # ゲートに従って量子ビットの論理関係を構築する
    for gate in gate_list:
        if gate[0] == "x":
            qubit[gate[1][0]] = ~qubit[gate[1][0]]
        elif gate[0] == 'cx':
            qubit[gate[1][1]] = (~qubit[gate[1][0]] & qubit[gate[1][1]]) | (qubit[gate[1][0]] & ~qubit[gate[1][1]])
        if gate[0] == 'ccx':
            qubit[gate[1][2]] = (qubit[gate[1][0]] & qubit[gate[1][1]] &  ~qubit[gate[1][2]]) | qubit[gate[1][2]]
    # ゲートに従って量子ビットの論理関係を構築する

    #bdd_list = []
    #for formula in qubit:
       #bdd_list.append(bdd.add_expr(formula))
       # bdd ノードの作成

    return qubit
