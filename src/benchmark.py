from main import Proposed_Method
import glob
from multiprocessing import Pool, cpu_count
import csv
import time

def write_csv(CSV_FILE, data):
    with open(CSV_FILE, 'w', encoding='utf-8', newline='') as f:
        header = ["Circuit_Name", "All_Toffoli", "Conventional_Method", "Proposed_Method", "Decreased", "Decreased%", "Time"]
        #header = ["Circuit_Name", "All_Toffoli", "Conventional_Method", "Proposed_Method", "Decreased%", "Time"]
        writer = csv.DictWriter(f, header)
        writer.writeheader()
        writer.writerows(data)


def benchmark(CSV_FILE):
    benchmark_circuits = glob.glob("../real/*.real")
    # benchmark_circuits = glob.glob("../real/NCT/*.real")
    print(benchmark_circuits)
    results = []

    # benchmark each circuit
    for circuit in benchmark_circuits:
        start = time.time()
        circuit_name = circuit.split('/')[-1].split('.')[0]
        print(circuit_name)
        # process_count = cpu_count()-2
        process_count = 8
        # parallel execute
        p = Pool(process_count)
        arg = [circuit for _ in range(process_count)]    # same argument for each process
        result_tmp = p.map(Proposed_Method, arg)         # returned each process result [result, result, ...]
        result_tmp = min(result_tmp, key=lambda x:x["Proposed_Method"]) # select best result
        result_tmp["Circuit_Name"] = circuit_name
        # result_tmp["Time"] = int(result_tmp["Time"])     # round(time)
        end = time.time()
        result_tmp["Time"] = int((end - start)*1000)    # round(time)
        result_tmp["Decreased"] = result_tmp["Conventional_Method"] - result_tmp["Proposed_Method"]
        result_tmp["Decreased%"] = round(100 * result_tmp["Decreased"] / result_tmp["Conventional_Method"],2)
        print(result_tmp)
        results.append(result_tmp)

    results.sort(key=lambda x:x["Circuit_Name"])    # abc order
    write_csv(CSV_FILE, results)


if __name__ == '__main__':
    now = time.localtime()
    time_str = time.strftime('%Y-%m-%d_%H-%M', now)
    CSV_FILE = "result_" + time_str + ".csv"

    start = time.time()
    benchmark(CSV_FILE)
    end = time.time()
    print(end - start)
